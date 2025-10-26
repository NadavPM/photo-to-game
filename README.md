# Photo to Playable Game 🎮

Transform any photo into a playable 3D game character in minutes using AI! Built for hackathons and demos.

## 🌟 Features

- **Photo Upload**: Drag-and-drop or browse to upload photos
- **AI T-Pose Generation**: Gemini 2.5 Flash creates game-ready character poses
- **3D Model Creation**: Hyper3D Rodin converts images to 3D models (.glb)
- **Interactive 3D Viewer**: Rotate and inspect your character with Three.js
- **Playable Game**: Jump into a platform game with your custom character
- **Star Collection**: Navigate platforms and collect stars
- **Download Models**: Export your 3D character for use in other projects

## 🎯 Tech Stack

- **Backend**: Python Flask
- **Frontend**: Vanilla JavaScript + Three.js
- **AI APIs**:
  - Google Gemini 2.5 Flash Image (T-pose generation)
  - Hyper3D Rodin (3D model generation)
- **3D Rendering**: Three.js with GLTFLoader and OrbitControls

## 📋 Prerequisites

### Required Software

1. **Python 3.9 or higher**
   - Download from: https://www.python.org/downloads/
   - ✅ During installation, CHECK "Add Python to PATH"
   - Verify installation:
     ```bash
     python --version
     ```

2. **pip** (comes with Python)
   - Verify installation:
     ```bash
     pip --version
     ```

### Required API Keys

You'll need API keys from two services:

#### 1. Google Gemini API Key

1. Visit https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)

#### 2. Hyper3D Rodin API Key

1. Visit https://hyper3d.ai/
2. Sign up for an account
3. Navigate to API settings
4. Generate an API key
5. Copy the key

## 🚀 Setup Instructions (Windows)

### Step 1: Navigate to Project Directory

Open PowerShell or Command Prompt and navigate to the project:

```bash
cd "C:\Users\olive\SC Hack\photo-to-game"
```

### Step 2: Install Python Dependencies

Install all required packages:

```bash
pip install -r requirements.txt
```

If you encounter permission errors, try:

```bash
pip install --user -r requirements.txt
```

### Step 3: Configure API Keys

1. Open the `.env` file in Notepad:
   ```bash
   notepad .env
   ```

2. Replace the placeholder values with your actual API keys:
   ```
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   HYPER3D_API_KEY=your_actual_hyper3d_api_key_here
   SECRET_KEY=hackathon-demo-secret-key-2025
   ```

3. Save and close Notepad (File > Save)

### Step 4: Run the Application

Start the Flask server:

```bash
python app.py
```

You should see output like:
```
============================================================
Photo-to-Game Flask Server Starting
============================================================
Base directory: C:\Users\olive\SC Hack\photo-to-game
Upload directory: C:\Users\olive\SC Hack\photo-to-game\uploads
Generated directory: C:\Users\olive\SC Hack\photo-to-game\generated
Static directory: C:\Users\olive\SC Hack\photo-to-game\static
✓ Gemini API key loaded
✓ Hyper3D API key loaded
✓ Cleanup thread started
============================================================
Server running on http://localhost:5000
Press Ctrl+C to stop
============================================================
```

### Step 5: Open in Browser

1. Open your web browser
2. Navigate to: **http://localhost:5000**
3. You should see the Photo to Playable Game interface!

## 🎮 How to Use

### 1. Upload a Photo

- Click "Browse Files" or drag and drop a photo
- Best results with **full-body photos** in good lighting
- Supported formats: JPG, PNG (max 10MB)
- Click "Upload Photo"

### 2. Wait for Processing

The application will process your photo in stages:

**Stage 1: T-Pose Generation (30-60 seconds)**
- Gemini AI creates a game-ready version with T-pose
- Progress bar shows completion

**Stage 2: 3D Model Creation (2-5 minutes)**
- Hyper3D Rodin generates a 3D model
- This takes the longest - be patient!
- Progress updates every 15 seconds

### 3. View Your Character

- Interactive 3D viewer appears
- **Drag** to rotate the model
- **Scroll** to zoom in/out
- Model animates automatically (rotation + bounce)

### 4. Download or Play

- **Download Model (.glb)**: Save the 3D model for use in Blender, Unity, etc.
- **Play Now!**: Opens the game in a new tab

### 5. Play the Game

**Controls:**
- **W / Up Arrow**: Move forward
- **S / Down Arrow**: Move backward
- **A / Left Arrow**: Move left
- **D / Right Arrow**: Move right
- **Spacebar**: Jump

**Objective:**
- Collect all 10 yellow stars
- Navigate platforms and ramps
- Complete as fast as possible!

## 📁 Project Structure

```
photo-to-game/
├── app.py                  # Flask backend with API endpoints
├── requirements.txt        # Python dependencies
├── .env                    # API keys (DO NOT COMMIT)
├── README.md              # This file
├── static/
│   ├── index.html         # Main upload interface
│   ├── style.css          # Modern UI styling
│   └── game.html          # Playable game
├── uploads/               # User-uploaded photos
└── generated/             # AI-generated assets
    ├── {job_id}_tpose.png  # T-pose images
    └── {job_id}_model.glb  # 3D models
```

## 🔧 Troubleshooting

### "Python is not recognized"

- Python wasn't added to PATH during installation
- **Fix**: Reinstall Python and check "Add Python to PATH"
- Or manually add Python to PATH:
  1. Search "Environment Variables" in Windows
  2. Edit "Path" under System Variables
  3. Add: `C:\Users\YourName\AppData\Local\Programs\Python\Python3XX`

### "No module named 'flask'"

- Dependencies not installed
- **Fix**: Run `pip install -r requirements.txt`

### "GEMINI_API_KEY not set!"

- API keys not configured in `.env`
- **Fix**: Edit `.env` file with your actual API keys

### "Failed to load 3D model"

- Model generation might have failed
- **Fix**: Check console logs in browser (F12) and Flask terminal
- Ensure Hyper3D API key is valid

### Port 5000 Already in Use

- Another application is using port 5000
- **Fix**: Stop other Flask apps or change the port in `app.py`:
  ```python
  app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
  ```
  Then visit: http://localhost:5001

### Processing Takes Too Long

- **Expected Processing Time**: 3-6 minutes total
  - T-pose generation: 30-60 seconds
  - 3D model creation: 2-5 minutes
- If it takes longer than 10 minutes, check:
  - Your internet connection
  - API key validity
  - Flask console for errors

### Firewall Warnings

- Windows may ask for permission
- **Fix**: Allow Python through Windows Firewall

## 🎨 Customization

### Change Platform Layout

Edit `game.html` around line 250 to modify platform positions:

```javascript
const platform1 = createPlatform(10, 2, 0, 8, 1, 8, platformMaterial);
//                              x   y  z  w  h  d
```

### Add More Stars

In `game.html` around line 275, add more positions to `starPositions` array:

```javascript
const starPositions = [
    [5, 0.5, 5],
    // Add more [x, y, z] coordinates here
];
```

### Adjust Game Physics

In `game.html` at the top:

```javascript
const MOVEMENT_SPEED = 10;    // Character speed
const JUMP_FORCE = 12;        // Jump height
const GRAVITY = -30;          // Gravity strength
```

## 🔒 Security Notes

- ✅ File upload validation (type + size)
- ✅ UUID-based job IDs (prevents path traversal)
- ✅ CORS enabled for localhost development
- ⚠️ **DO NOT commit `.env` file to Git**
- ⚠️ For production, use proper authentication

## 📊 Expected Performance

- **Upload**: Instant
- **T-Pose Generation**: 30-60 seconds
- **3D Model Generation**: 2-5 minutes
- **Total Time**: 3-6 minutes from upload to playable game

## 🐛 Known Limitations

1. **Model Quality**: Depends on input photo quality
   - Best with: Full-body, well-lit, clear background
   - Avoid: Partial body, dark/blurry, cluttered background

2. **Character Animation**: Models don't include skeletal animations
   - Placeholder rotation/bounce used instead
   - Future: Add Uthana API for rigging

3. **Game Complexity**: Simple platform game demo
   - Not a full game engine
   - Designed for quick hackathon demos

4. **File Cleanup**: Old files deleted after 1 hour
   - Download models if you want to keep them

## 🚀 Future Enhancements

- [ ] Add Uthana API for skeletal animation rigging
- [ ] Multiple character customization options
- [ ] More complex game levels
- [ ] Multiplayer support
- [ ] Mobile touch controls
- [ ] Persistent storage (database)
- [ ] User accounts and galleries

## 📝 License

This project is created for hackathon demos and educational purposes. Feel free to modify and extend!

## 🤝 Contributing

This is a hackathon demo project. Feel free to fork and improve!

## 📧 Support

For issues or questions:
1. Check this README's Troubleshooting section
2. Review Flask console logs
3. Check browser console (F12 in browser)
4. Verify API keys are valid

## 🎉 Credits

- **AI Models**: Google Gemini, Hyper3D Rodin
- **3D Rendering**: Three.js
- **Backend**: Flask
- **Created for**: Hackathon Demo

---

**Happy Gaming! 🎮✨**

Built with ❤️ for the hackathon community.
