# Quick Start Guide - Web Interface

## Step 1: Install Dependencies
```powershell
pip install -r requirements.txt
```

## Step 2: Register Users (if not already done)
```powershell
python register_user.py --name "Your Name" --samples 30
```

## Step 3: Start the Web Server
```powershell
python app.py
```

## Step 4: Open in Browser
Open your web browser and go to: **http://localhost:5000**

## Step 5: Mark Attendance
1. Click "Start Camera" (allow camera permissions)
2. Position your face in front of the camera
3. Click "Mark Attendance"
4. Your attendance will be automatically recorded!

## Troubleshooting

### Camera not working?
- Make sure you grant camera permissions in your browser
- Try a different browser (Chrome, Firefox, Edge)
- Check if other applications are using the camera

### Face not recognized?
- Make sure you're registered: `python register_user.py --name "Your Name"`
- Ensure good lighting
- Face the camera directly
- Try again - sometimes it takes a few attempts

### Server won't start?
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 5000 is already in use
- Ensure models are trained (run `register_user.py` first)

