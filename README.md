# Smart Attendance System (Face Recognition)

Quick, webcam-based attendance tracker using OpenCV's LBPH recognizer. Faces are registered from the webcam, a model is trained, and recognized attendees are logged to `attendance.xlsx`.

## Prerequisites
- Windows with a working webcam
- Python 3.13 (virtual env already created at `.venv`)
- Modern web browser (Chrome, Firefox, Edge)

## Setup
```powershell
cd "C:\Users\Sahil Singh\OneDrive\Desktop\smart attendance system"
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### Configure Admin Login
1. Edit `app.py` and change the default admin password:
   ```python
   OWNER_PASSWORD = "admin123"  # ⚠️ Change this to a strong password!
   ADMIN_EMAIL = "your-admin-email@gmail.com"  # Change to your admin email
   ```

### Configure Email (Optional - for Forgot Password feature)
To enable email sending for password reset:
1. Set environment variables:
   ```powershell
   $env:SMTP_EMAIL="your-email@gmail.com"
   $env:SMTP_PASSWORD="your-gmail-app-password"
   ```
2. See `SETUP.md` for detailed email configuration instructions.

## Register a face (collect samples + train)
```powershell
python register_user.py --name "Your Name" --samples 30
```
- Look at the camera; it will capture the largest detected face until it reaches the requested samples (press `q` to stop early).
- Each run saves images in `data/faces/<name>/` and retrains `models/lbph_model.xml` plus `models/labels.json`.

## Web Interface (Recommended)

### Start the Web Server
```powershell
python app.py
```

The server will start on `http://localhost:5000`

### Using the Web Interface
1. Open your web browser and navigate to `http://localhost:5000`
2. Click "Start Camera" to begin webcam access (grant permissions if prompted)
3. Position your face in front of the camera
4. Click "Mark Attendance" to recognize and mark your attendance
5. Your attendance will be automatically recorded in `attendance.xlsx`

### Features
- **Real-time webcam feed** with face detection
- **One-click attendance marking** via face recognition
- **View registered users** and recent attendance records
- **Modern, responsive UI** that works on desktop and mobile
- **Automatic duplicate prevention** (one attendance per day per person)

## Command Line Interface (Alternative)

### Run attendance via command line
```powershell
python run_attendance.py --threshold 70
```
- Shows the webcam feed with bounding boxes. Press `q` to quit.
- When a known face is confidently matched (confidence ≤ threshold), the name is logged once per session to `attendance.xlsx` with a timestamp.

### Useful flags
- `--camera-index`: choose a different webcam (default `0`).
- `--threshold`: lower numbers require a closer match (default `70`).

## Files
- `app.py`: Flask web server with REST API endpoints
- `register_user.py`: capture samples and train LBPH model.
- `run_attendance.py`: live recognition + Excel attendance logging (command line).
- `templates/index.html`: Web interface HTML
- `static/style.css`: Web interface styling
- `static/script.js`: Web interface JavaScript
- `data/faces/`: stored face crops per person.
- `models/`: trained LBPH model + label map.
- `attendance.xlsx`: output log (auto-created).

## Admin Features
- **Admin Login**: `/login` - Login with admin email and password
- **Admin Dashboard**: `/admin` - Manage registered users and view attendance
- **Forgot Password**: OTP-based password reset via email

## API Endpoints

- `GET /` - Main web interface
- `GET /login` - Admin login page
- `POST /login` - Admin authentication
- `GET /admin` - Admin dashboard (requires login)
- `POST /forgot-password` - Request password reset OTP
- `POST /reset-password` - Reset password with OTP
- `POST /api/recognize` - Face recognition endpoint (expects base64 image)
- `GET /api/attendance` - Get attendance records
- `GET /api/registered` - Get list of registered users
- `POST /api/register-user` - Register new user (admin only)
- `POST /api/delete-user` - Delete user (admin only)

## Notes
- Good lighting and front-facing shots improve recognition.
- If no model exists, run `register_user.py` first to create training data.
- The web interface requires browser camera permissions.
- Attendance is marked once per day per person to prevent duplicates.

