"""
Photo-to-Playable-Game Flask Backend
=====================================
This Flask application processes uploaded photos through an AI pipeline:
1. User uploads a photo
2. Gemini 2.5 Flash generates a T-pose version
3. Hyper3D Rodin creates a 3D model (.glb)
4. User can play a game with their 3D character

Windows-compatible with proper path handling.
"""

import os
import sys
import uuid
import base64
import time
import threading
import traceback
from datetime import datetime, timedelta
from pathlib import Path

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import requests
from PIL import Image
import io

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__, static_folder='static')
CORS(app)  # Enable CORS for all routes
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'hackathon-demo-secret-key')
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max upload

# Directory setup - Windows compatible
BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / 'uploads'
GENERATED_DIR = BASE_DIR / 'generated'
STATIC_DIR = BASE_DIR / 'static'

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
GENERATED_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

# API keys from environment
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
HYPER3D_API_KEY = os.getenv('HYPER3D_API_KEY')

# In-memory job status storage (simple dict for hackathon demo)
# Format: {job_id: {"stage": str, "progress": int, "error": str|None, "created_at": datetime}}
job_status = {}

# Lock for thread-safe status updates
status_lock = threading.Lock()


def log(message):
    """Print timestamped log message"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")


def update_status(job_id, stage=None, progress=None, error=None):
    """Thread-safe status update"""
    with status_lock:
        if job_id not in job_status:
            job_status[job_id] = {"created_at": datetime.now()}

        if stage is not None:
            job_status[job_id]["stage"] = stage
            log(f"Job {job_id}: Stage updated to '{stage}'")

        if progress is not None:
            job_status[job_id]["progress"] = progress

        if error is not None:
            job_status[job_id]["error"] = error
            log(f"Job {job_id}: Error - {error}")


def get_status(job_id):
    """Thread-safe status retrieval"""
    with status_lock:
        return job_status.get(job_id, {}).copy()


def generate_tpose_image(job_id, photo_path):
    """
    STAGE 1: Generate T-pose image using Gemini 2.5 Flash Image

    Args:
        job_id: Unique job identifier
        photo_path: Path to uploaded photo

    Returns:
        Path to generated T-pose image or None on failure
    """
    try:
        update_status(job_id, stage="generating_image", progress=20)

        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in environment variables")

        # Read and encode image to base64
        log(f"Job {job_id}: Reading uploaded image from {photo_path}")
        with open(photo_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')

        # Prepare Gemini API request
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent"

        headers = {
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json"
        }

        prompt = (
            "Use the provided photo as reference. Center the full figure (head-to-toe) "
            "against a clean white background with soft, even studio lighting. "
            "Produce a *full-figure framing* version showing the subject in a *classic T-pose* "
            "(arms extended horizontally, relaxed hands), preserving body proportions, lighting, "
            "and textures—no cropping or distortion. Front view. Style outputs as though they're "
            "a **3D-printed architectural model**: use realistic, physically-based lighting and "
            "shadows; clearly define materials like reflective glass, metallic surfaces, and concrete; "
            "and preserve massing and key textures with a subtle 'game-ready' stylization for "
            "high-quality rendering."
        )

        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": image_data
                        }
                    }
                ]
            }],
            "generationConfig": {
                "response_modalities": ["IMAGE"]
            }
        }

        log(f"Job {job_id}: Calling Gemini API for T-pose generation...")
        update_status(job_id, progress=30)

        response = requests.post(url, json=payload, headers=headers, timeout=120)

        if response.status_code != 200:
            error_msg = f"Gemini API error: {response.status_code} - {response.text}"
            log(f"Job {job_id}: {error_msg}")
            update_status(job_id, error=error_msg)
            return None

        result = response.json()
        log(f"Job {job_id}: Gemini response received")

        # Extract base64 image from response
        # Navigate through the response structure to find the image data
        try:
            parts = result['candidates'][0]['content']['parts']
            image_part = None

            for part in parts:
                # Try both camelCase and snake_case (API might use either)
                if 'inlineData' in part:
                    image_part = part
                    image_data_key = 'inlineData'
                    break
                elif 'inline_data' in part:
                    image_part = part
                    image_data_key = 'inline_data'
                    break

            if not image_part:
                raise KeyError("No image data found in response")

            generated_image_b64 = image_part[image_data_key]['data']

            # Decode and save image
            image_bytes = base64.b64decode(generated_image_b64)
            output_path = GENERATED_DIR / f"{job_id}_tpose.png"

            log(f"Job {job_id}: Saving T-pose image to {output_path}")
            with open(output_path, 'wb') as f:
                f.write(image_bytes)

            update_status(job_id, progress=50)
            log(f"Job {job_id}: T-pose image generated successfully")
            return output_path

        except (KeyError, IndexError) as e:
            error_msg = f"Failed to parse Gemini response: {str(e)}"
            log(f"Job {job_id}: {error_msg}")
            log(f"Response structure: {result}")
            update_status(job_id, error=error_msg)
            return None

    except Exception as e:
        error_msg = f"T-pose generation failed: {str(e)}"
        log(f"Job {job_id}: {error_msg}")
        log(traceback.format_exc())
        update_status(job_id, error=error_msg)
        return None


def create_3d_model(job_id, tpose_image_path):
    """
    STAGE 2: Create 3D model using Hyper3D Rodin API

    Args:
        job_id: Unique job identifier
        tpose_image_path: Path to T-pose image

    Returns:
        Path to generated .glb model or None on failure
    """
    try:
        update_status(job_id, stage="creating_3d", progress=55)

        if not HYPER3D_API_KEY:
            raise ValueError("HYPER3D_API_KEY not found in environment variables")

        # Step 1: Submit image to Rodin API
        log(f"Job {job_id}: Submitting T-pose image to Hyper3D Rodin...")

        url = "https://api.hyper3d.com/api/v2/rodin"
        headers = {
            "Authorization": f"Bearer {HYPER3D_API_KEY}"
        }

        with open(tpose_image_path, 'rb') as f:
            files = {'images': f}
            data = {'tier': 'Regular'}

            response = requests.post(url, headers=headers, files=files, data=data, timeout=60)

        if response.status_code not in [200, 201]:
            error_msg = f"Hyper3D submission error: {response.status_code} - {response.text}"
            log(f"Job {job_id}: {error_msg}")
            update_status(job_id, error=error_msg)
            return None

        result = response.json()
        
        # Get BOTH subscription_key (for status checks) and task_uuid (for download)
        # Response structure: {"uuid": "...", "jobs": {"uuids": [...], "subscription_key": "..."}}
        subscription_key = None
        task_uuid = None
        
        if 'jobs' in result and 'subscription_key' in result['jobs']:
            subscription_key = result['jobs']['subscription_key']
        
        task_uuid = result.get('uuid')

        if not subscription_key or not task_uuid:
            error_msg = f"Missing subscription_key or task_uuid from Hyper3D (sub_key={subscription_key}, uuid={task_uuid})"
            log(f"Job {job_id}: {error_msg}")
            log(f"Response structure: {result}")
            update_status(job_id, error=error_msg)
            return None

        log(f"Job {job_id}: Hyper3D task created (UUID: {task_uuid})")
        update_status(job_id, progress=60)

        # Step 2: Poll for completion (every 15 seconds)
        status_url = "https://api.hyper3d.com/api/v2/status"
        max_attempts = 40  # 10 minutes maximum (40 * 15 seconds)
        attempt = 0

        while attempt < max_attempts:
            attempt += 1
            time.sleep(15)  # Wait 15 seconds between polls

            log(f"Job {job_id}: Checking Hyper3D status (attempt {attempt}/{max_attempts})...")

            status_response = requests.post(
                status_url,
                headers={**headers, "Content-Type": "application/json"},
                json={"subscription_key": subscription_key},
                timeout=30
            )

            if status_response.status_code not in [200, 201]:
                log(f"Job {job_id}: Status check failed: {status_response.status_code}")
                continue

            status_data = status_response.json()
            log(f"Job {job_id}: Status response: {status_data}")
            
            # Response format: {"jobs": [{"uuid": "...", "status": "..."}]}
            # Check if ALL jobs are done
            jobs = status_data.get('jobs', [])
            
            if not jobs:
                hyper_status = None
                done_count = 0
            else:
                # Count status types
                done_count = sum(1 for j in jobs if j.get('status') == 'Done')
                failed_count = sum(1 for j in jobs if j.get('status') == 'Failed')
                total_jobs = len(jobs)
                
                # Determine overall status
                if failed_count > 0:
                    hyper_status = "Failed"
                elif done_count == total_jobs:
                    hyper_status = "Done"
                else:
                    hyper_status = "Generating"

            log(f"Job {job_id}: Hyper3D status: {hyper_status} ({done_count}/{len(jobs)} jobs done)")

            # Update progress based on status
            if hyper_status in ["Generating", "Waiting"]:
                progress = min(95, 60 + (attempt * 0.8))
                update_status(job_id, progress=int(progress))

            if hyper_status == "Done":
                log(f"Job {job_id}: 3D model generation succeeded!")
                break

            if hyper_status == "Failed":
                error_msg = "Hyper3D model generation failed"
                log(f"Job {job_id}: {error_msg}")
                update_status(job_id, error=error_msg)
                return None

        if attempt >= max_attempts:
            error_msg = "Hyper3D processing timeout (10 minutes)"
            log(f"Job {job_id}: {error_msg}")
            update_status(job_id, error=error_msg)
            return None

        # Step 3: Download the model
        log(f"Job {job_id}: Downloading 3D model...")
        update_status(job_id, progress=96)

        download_url = "https://api.hyper3d.com/api/v2/download"
        download_response = requests.post(
            download_url,
            headers={**headers, "Content-Type": "application/json"},
            json={"task_uuid": task_uuid},
            timeout=60
        )

        if download_response.status_code not in [200, 201]:
            error_msg = f"Model download failed: {download_response.status_code}"
            log(f"Job {job_id}: {error_msg}")
            update_status(job_id, error=error_msg)
            return None

        download_data = download_response.json()

        # Find the .glb file URL
        # API returns: {"list": [{"url": "...", "name": "filename"}]}
        glb_url = None
        
        # Try the documented 'list' field first
        if 'list' in download_data and len(download_data['list']) > 0:
            for file_info in download_data['list']:
                file_url = file_info.get('url')
                file_name = file_info.get('name', '')
                if file_url and ('.glb' in file_name.lower() or file_url.endswith('.glb')):
                    glb_url = file_url
                    break
            # If not found by extension, just take the first URL
            if not glb_url and download_data['list']:
                glb_url = download_data['list'][0].get('url')
        
        # Try alternative structure (result field)
        if not glb_url and 'result' in download_data:
            for file_info in download_data['result']:
                if file_info.get('file_extension') == '.glb':
                    glb_url = file_info.get('url')
                    break

        # Try direct URL fields
        if not glb_url:
            glb_url = download_data.get('model_url') or download_data.get('glb_url')

        if not glb_url:
            error_msg = "No .glb file URL found in download response"
            log(f"Job {job_id}: {error_msg}")
            log(f"Download response: {download_data}")
            update_status(job_id, error=error_msg)
            return None

        # Download the actual .glb file
        log(f"Job {job_id}: Downloading .glb file from {glb_url}")
        glb_response = requests.get(glb_url, timeout=120)

        if glb_response.status_code != 200:
            error_msg = f"GLB file download failed: {glb_response.status_code}"
            log(f"Job {job_id}: {error_msg}")
            update_status(job_id, error=error_msg)
            return None

        # Save the .glb file
        model_path = GENERATED_DIR / f"{job_id}_model.glb"
        with open(model_path, 'wb') as f:
            f.write(glb_response.content)

        log(f"Job {job_id}: 3D model saved to {model_path}")
        update_status(job_id, progress=100)
        return model_path

    except Exception as e:
        error_msg = f"3D model creation failed: {str(e)}"
        log(f"Job {job_id}: {error_msg}")
        log(traceback.format_exc())
        update_status(job_id, error=error_msg)
        return None


def process_job(job_id, photo_path):
    """
    Background processing pipeline
    Runs in separate thread to not block Flask
    """
    log(f"Job {job_id}: Starting processing pipeline")

    try:
        # Stage 1: Generate T-pose image
        tpose_path = generate_tpose_image(job_id, photo_path)

        if not tpose_path:
            log(f"Job {job_id}: Pipeline stopped - T-pose generation failed")
            return

        # Stage 2: Create 3D model
        model_path = create_3d_model(job_id, tpose_path)

        if not model_path:
            log(f"Job {job_id}: Pipeline stopped - 3D model creation failed")
            return

        # Mark as ready
        update_status(job_id, stage="ready", progress=100)
        log(f"Job {job_id}: Processing complete!")

    except Exception as e:
        error_msg = f"Pipeline failed: {str(e)}"
        log(f"Job {job_id}: {error_msg}")
        log(traceback.format_exc())
        update_status(job_id, error=error_msg)


# ===========================
# API ENDPOINTS
# ===========================

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory(STATIC_DIR, 'index.html')


@app.route('/api/upload', methods=['POST'])
def upload_photo():
    """
    Upload endpoint - accepts photo and starts processing

    Request: multipart/form-data with 'photo' field
    Response: {"job_id": "uuid"}
    """
    try:
        # Validate file upload
        if 'photo' not in request.files:
            return jsonify({"error": "No photo provided"}), 400

        file = request.files['photo']

        if file.filename == '':
            return jsonify({"error": "Empty filename"}), 400

        # Validate file type
        allowed_extensions = {'.jpg', '.jpeg', '.png'}
        file_ext = os.path.splitext(file.filename)[1].lower()

        if file_ext not in allowed_extensions:
            return jsonify({"error": "Only JPG and PNG files allowed"}), 400

        # Generate unique job ID
        job_id = str(uuid.uuid4())

        # Save uploaded file
        photo_path = UPLOAD_DIR / f"{job_id}.jpg"

        # Convert to JPEG if needed (for consistency)
        try:
            img = Image.open(file.stream)
            img = img.convert('RGB')  # Ensure RGB mode
            img.save(photo_path, 'JPEG', quality=95)
            log(f"Job {job_id}: Photo uploaded and saved to {photo_path}")
        except Exception as e:
            log(f"Image processing error: {str(e)}")
            return jsonify({"error": "Invalid image file"}), 400

        # Initialize status
        update_status(job_id, stage="uploading", progress=10)

        # Start background processing thread
        thread = threading.Thread(target=process_job, args=(job_id, photo_path))
        thread.daemon = True
        thread.start()

        log(f"Job {job_id}: Background processing started")

        return jsonify({"job_id": job_id}), 200

    except Exception as e:
        log(f"Upload error: {str(e)}")
        log(traceback.format_exc())
        return jsonify({"error": "Upload failed"}), 500


@app.route('/api/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """
    Status endpoint - returns current pipeline status

    Response: {
        "stage": "uploading" | "generating_image" | "creating_3d" | "ready",
        "progress": 0-100,
        "image_url": "/api/image/<job_id>" (when available),
        "model_url": "/api/model/<job_id>" (when available),
        "error": null | "error message"
    }
    """
    try:
        # Sanitize job_id (prevent path traversal)
        try:
            uuid.UUID(job_id)
        except ValueError:
            return jsonify({"error": "Invalid job ID"}), 400

        status = get_status(job_id)

        if not status:
            return jsonify({"error": "Job not found"}), 404

        response = {
            "stage": status.get("stage", "unknown"),
            "progress": status.get("progress", 0),
            "error": status.get("error")
        }

        # Add URLs for available resources
        tpose_path = GENERATED_DIR / f"{job_id}_tpose.png"
        if tpose_path.exists():
            response["image_url"] = f"/api/image/{job_id}"

        model_path = GENERATED_DIR / f"{job_id}_model.glb"
        if model_path.exists():
            response["model_url"] = f"/api/model/{job_id}"

        return jsonify(response), 200

    except Exception as e:
        log(f"Status check error: {str(e)}")
        return jsonify({"error": "Status check failed"}), 500


@app.route('/api/image/<job_id>', methods=['GET'])
def get_tpose_image(job_id):
    """
    Serve generated T-pose image
    """
    try:
        # Sanitize job_id
        try:
            uuid.UUID(job_id)
        except ValueError:
            return jsonify({"error": "Invalid job ID"}), 400

        image_path = GENERATED_DIR / f"{job_id}_tpose.png"

        if not image_path.exists():
            return jsonify({"error": "Image not found"}), 404

        return send_file(image_path, mimetype='image/png')

    except Exception as e:
        log(f"Image serve error: {str(e)}")
        return jsonify({"error": "Failed to serve image"}), 500


@app.route('/api/model/<job_id>', methods=['GET'])
def get_3d_model(job_id):
    """
    Serve generated 3D model (.glb)
    """
    try:
        # Sanitize job_id
        try:
            uuid.UUID(job_id)
        except ValueError:
            return jsonify({"error": "Invalid job ID"}), 400

        model_path = GENERATED_DIR / f"{job_id}_model.glb"

        if not model_path.exists():
            return jsonify({"error": "Model not found"}), 404

        return send_file(model_path, mimetype='model/gltf-binary')

    except Exception as e:
        log(f"Model serve error: {str(e)}")
        return jsonify({"error": "Failed to serve model"}), 500


@app.route('/api/download/<job_id>', methods=['GET'])
def download_model(job_id):
    """
    Download 3D model with proper filename
    """
    try:
        # Sanitize job_id
        try:
            uuid.UUID(job_id)
        except ValueError:
            return jsonify({"error": "Invalid job ID"}), 400

        model_path = GENERATED_DIR / f"{job_id}_model.glb"

        if not model_path.exists():
            return jsonify({"error": "Model not found"}), 404

        return send_file(
            model_path,
            mimetype='model/gltf-binary',
            as_attachment=True,
            download_name=f"character_{job_id[:8]}.glb"
        )

    except Exception as e:
        log(f"Download error: {str(e)}")
        return jsonify({"error": "Download failed"}), 500


# Optional: Cleanup old files (runs in background)
def cleanup_old_files():
    """Remove files older than 1 hour"""
    while True:
        try:
            time.sleep(3600)  # Run every hour
            cutoff = datetime.now() - timedelta(hours=1)

            for directory in [UPLOAD_DIR, GENERATED_DIR]:
                for file_path in directory.iterdir():
                    if file_path.is_file():
                        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if file_time < cutoff:
                            file_path.unlink()
                            log(f"Cleaned up old file: {file_path}")

        except Exception as e:
            log(f"Cleanup error: {str(e)}")


if __name__ == '__main__':
    log("=" * 60)
    log("Photo-to-Game Flask Server Starting")
    log("=" * 60)
    log(f"Base directory: {BASE_DIR}")
    log(f"Upload directory: {UPLOAD_DIR}")
    log(f"Generated directory: {GENERATED_DIR}")
    log(f"Static directory: {STATIC_DIR}")

    # Check API keys
    if not GEMINI_API_KEY:
        log("WARNING: GEMINI_API_KEY not set!")
    else:
        log("✓ Gemini API key loaded")

    if not HYPER3D_API_KEY:
        log("WARNING: HYPER3D_API_KEY not set!")
    else:
        log("✓ Hyper3D API key loaded")

    # Start cleanup thread
    cleanup_thread = threading.Thread(target=cleanup_old_files)
    cleanup_thread.daemon = True
    cleanup_thread.start()
    log("✓ Cleanup thread started")

    log("=" * 60)
    log("Server running on http://localhost:5000")
    log("Press Ctrl+C to stop")
    log("=" * 60)

    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
