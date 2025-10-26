# Quick Start Guide 🚀

## First Time Setup (5 minutes)

### 1. Install Python
- Download Python 3.9+ from https://python.org/downloads/
- ✅ CHECK "Add Python to PATH" during installation

### 2. Run Setup Script
Double-click `setup.bat` or run in PowerShell:
```bash
.\setup.bat
```

### 3. Add API Keys
Edit `.env` file (opens in Notepad):
- Get Gemini key: https://aistudio.google.com/app/apikey
- Get Hyper3D key: https://hyper3d.ai/
- Paste your keys, save, close

## Running the App (Every Time)

### Option 1: Quick Start (Recommended)
Double-click `start.bat`

### Option 2: Manual Start
```bash
cd "C:\Users\olive\SC Hack\photo-to-game"
python app.py
```

### Option 3: PowerShell
```powershell
cd "C:\Users\olive\SC Hack\photo-to-game"
python app.py
```

Then open browser to: **http://localhost:5000**

## Usage Flow

1. **Upload Photo** → Click or drag & drop
2. **Wait 3-6 minutes** → AI processing
3. **View 3D Model** → Rotate and inspect
4. **Play Game** → Collect 10 stars!

## Controls (In Game)

- **WASD** or **Arrow Keys** = Move
- **Spacebar** = Jump
- **Mouse** = Look around (in model viewer)

## Troubleshooting One-Liners

| Problem | Solution |
|---------|----------|
| "Python not recognized" | Reinstall Python, check "Add to PATH" |
| "No module named flask" | Run `pip install -r requirements.txt` |
| "API key not set" | Edit `.env` with real API keys |
| Port 5000 in use | Change port in `app.py` line 571 |
| Stuck processing | Wait up to 10 min, check internet |

## File Locations

- **Upload interface**: http://localhost:5000
- **Game**: Opens automatically after processing
- **Downloaded models**: Your Downloads folder
- **Generated files**: `generated/` folder (auto-cleanup after 1 hour)

## Expected Timing

- Upload: Instant
- T-Pose Generation: 30-60 seconds
- 3D Model Creation: 2-5 minutes
- **Total**: 3-6 minutes

## Tips for Best Results

✅ **Good Photos:**
- Full body visible
- Good lighting
- Clear background
- Standing straight

❌ **Avoid:**
- Cropped photos (head/shoulders only)
- Dark/blurry images
- Busy backgrounds
- Sitting/lying down

## Need Help?

1. Check `README.md` for full documentation
2. Look at Flask console for errors
3. Press F12 in browser → Console tab
4. Verify API keys are valid

## Project Structure
```
photo-to-game/
├── start.bat          ← Double-click to run
├── setup.bat          ← First-time setup
├── app.py             ← Flask server
├── .env               ← Your API keys here
├── static/
│   ├── index.html     ← Upload page
│   ├── game.html      ← Playable game
│   └── style.css      ← Styling
├── uploads/           ← Your photos
└── generated/         ← AI outputs
```

## Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python app.py

# Stop server
Ctrl + C

# Check Python version
python --version

# Check pip version
pip --version
```

## API Key Checklist

- [ ] Got Gemini API key from https://aistudio.google.com/app/apikey
- [ ] Got Hyper3D API key from https://hyper3d.ai/
- [ ] Opened `.env` file
- [ ] Pasted Gemini key (replace placeholder)
- [ ] Pasted Hyper3D key (replace placeholder)
- [ ] Saved `.env` file
- [ ] Restarted server if it was running

---

**That's it! You're ready to create playable game characters from photos!** 🎮✨
