import json
import base64
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Tuple
import io
from functools import wraps
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import cv2
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Secret key for sessions
CORS(app)

# Owner credentials
ADMIN_EMAIL = "ahan4096@gmail.com"  # Admin email address
OWNER_PASSWORD = "admin123"  # Change this to your desired password

# Email Configuration for OTP
# SECURITY: For better security, use environment variables instead of hardcoding credentials
# Set these in your system environment or create a .env file (not committed to Git)
# 
# To send emails via Gmail:
# 1. Enable 2-Step Verification on your Gmail account
# 2. Generate an App Password: https://myaccount.google.com/apppasswords
# 3. Set environment variables:
#    - SMTP_EMAIL=your-email@gmail.com
#    - SMTP_PASSWORD=your-app-password
#
# Or set them here temporarily (NOT RECOMMENDED for production):
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")  # Read from environment variable
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")  # Read from environment variable

# OTP storage (in production, use Redis or database)
otp_storage = {}  # {session_id: {'otp': str, 'expires_at': datetime}}

DATA_DIR = Path("data/faces")
MODEL_PATH = Path("models/lbph_model.xml")
LABELS_PATH = Path("models/labels.json")
ATTENDANCE_PATH = Path("attendance.xlsx")
CASCADE_PATH = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"

# Global variables for model (loaded once)
recognizer = None
labels = None
cascade = None
recorded_today = set()


def load_model() -> Tuple[cv2.face_LBPHFaceRecognizer, Dict[int, str]]:
    """Load the trained model and labels."""
    if not MODEL_PATH.exists() or not LABELS_PATH.exists():
        raise FileNotFoundError("Model or labels not found. Run register_user.py first.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(MODEL_PATH))

    with LABELS_PATH.open("r", encoding="utf-8") as f:
        labels_raw = json.load(f)
    labels = {int(k): v for k, v in labels_raw.items()}
    return recognizer, labels


def initialize_models():
    """Initialize models on startup."""
    global recognizer, labels, cascade
    try:
        recognizer, labels = load_model()
        cascade = cv2.CascadeClassifier(str(CASCADE_PATH))
        print("[INFO] Models loaded successfully")
    except Exception as e:
        print(f"[ERROR] Failed to load models: {e}")
        recognizer = None
        labels = None
        cascade = None


def mark_attendance(name: str) -> bool:
    """Mark attendance for a person. Returns True if successfully marked, False if already marked today."""
    today = datetime.now().strftime("%Y-%m-%d")
    key = f"{name}_{today}"
    
    if key in recorded_today:
        return False  # Already marked today
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_row = pd.DataFrame([{"Name": name, "Timestamp": timestamp}])

    if ATTENDANCE_PATH.exists():
        df = pd.read_excel(ATTENDANCE_PATH)
        df = pd.concat([df, new_row], ignore_index=True)
    else:
        df = new_row

    df.to_excel(ATTENDANCE_PATH, index=False)
    recorded_today.add(key)
    print(f"[ATTENDANCE] {name} @ {timestamp}")
    return True


def recognize_face(image_data: bytes, threshold: float = 70.0) -> Dict:
    """Recognize face from image data. Returns recognition result."""
    if recognizer is None or labels is None or cascade is None:
        return {"error": "Models not loaded. Please ensure models are trained."}
    
    try:
        # Decode image from bytes
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return {"error": "Failed to decode image"}
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
        
        if len(faces) == 0:
            return {"error": "No face detected", "success": False}
        
        # Use the largest face
        x, y, w, h = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)[0]
        roi = gray[y:y+h, x:x+w]
        roi_resized = cv2.resize(roi, (200, 200))
        
        # Recognize
        label_id, confidence = recognizer.predict(roi_resized)
        name = labels.get(label_id, "Unknown")
        
        result = {
            "success": confidence <= threshold and name != "Unknown",
            "name": name,
            "confidence": float(confidence),
            "face_detected": True,
            "box": [int(x), int(y), int(w), int(h)]
        }
        
        # Mark attendance if recognized
        if result["success"]:
            attendance_marked = mark_attendance(name)
            result["attendance_marked"] = attendance_marked
            if not attendance_marked:
                result["message"] = f"{name} already marked attendance today"
            else:
                result["message"] = f"Attendance marked for {name}"
        else:
            result["message"] = "Face not recognized"
        
        return result
        
    except Exception as e:
        return {"error": str(e), "success": False}


def login_required(f):
    """Decorator to require login for admin routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Serve the public attendance page."""
    return render_template('index.html')


def generate_otp() -> str:
    """Generate a 6-digit OTP."""
    return str(random.randint(100000, 999999))


def send_otp_email(email: str, otp: str) -> bool:
    """Send OTP email to the admin email address."""
    try:
        # Email configuration (using Gmail SMTP)
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables (more secure)
        sender_email = SMTP_EMAIL if SMTP_EMAIL else os.getenv("SMTP_EMAIL", "")
        sender_password = (SMTP_PASSWORD if SMTP_PASSWORD else os.getenv("SMTP_PASSWORD", "")).replace(" ", "")  # Remove spaces from app password
        
        # If credentials not set, print OTP to console
        if not sender_email or not sender_password or sender_email == "your-email@gmail.com":
            print(f"[INFO] OTP for {email}: {otp}")
            print("[WARNING] SMTP credentials not configured. OTP printed to console.")
            print("[INFO] To enable email sending, configure SMTP_EMAIL and SMTP_PASSWORD in app.py")
            return True  # Return True for development, but log the OTP
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = email
        msg['Subject'] = "Password Reset OTP - Smart Attendance System"
        
        body = f"""
        <html>
            <body>
                <h2>Password Reset Request</h2>
                <p>You have requested to reset your password for the Smart Attendance System.</p>
                <p><strong>Your OTP is: {otp}</strong></p>
                <p>This OTP will expire in 10 minutes.</p>
                <p>If you did not request this, please ignore this email.</p>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
        # For development, still return True and print OTP
        print(f"[INFO] OTP for {email}: {otp}")
        return True


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page for owner."""
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validate email
        if email != ADMIN_EMAIL.lower():
            return jsonify({"success": False, "error": "Invalid email or password"}), 401
        
        # Validate password
        if password == OWNER_PASSWORD:
            session['logged_in'] = True
            return jsonify({"success": True, "message": "Login successful"})
        else:
            return jsonify({"success": False, "error": "Invalid email or password"}), 401
    
    return render_template('login.html')


@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Send OTP to admin email for password reset."""
    try:
        # Generate OTP
        otp = generate_otp()
        
        # Store OTP in session with expiration (10 minutes)
        session_id = session.get('_id', str(os.urandom(16).hex()))
        session['_id'] = session_id
        
        otp_storage[session_id] = {
            'otp': otp,
            'expires_at': datetime.now() + timedelta(minutes=10)
        }
        
        # Send OTP email
        email_sent = send_otp_email(ADMIN_EMAIL, otp)
        
        if email_sent:
            return jsonify({
                "success": True,
                "message": f"OTP has been sent to {ADMIN_EMAIL}"
            })
        else:
            return jsonify({
                "success": False,
                "error": "Failed to send OTP email"
            }), 500
            
    except Exception as e:
        print(f"[ERROR] Forgot password error: {e}")
        return jsonify({
            "success": False,
            "error": "An error occurred. Please try again."
        }), 500


@app.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password using OTP verification."""
    try:
        data = request.get_json()
        otp = data.get('otp', '').strip()
        new_password = data.get('new_password', '').strip()
        
        # Validate inputs
        if not otp or len(otp) != 6:
            return jsonify({
                "success": False,
                "error": "Invalid OTP format"
            }), 400
        
        if not new_password or len(new_password) < 6:
            return jsonify({
                "success": False,
                "error": "Password must be at least 6 characters"
            }), 400
        
        # Get session ID
        session_id = session.get('_id')
        if not session_id or session_id not in otp_storage:
            return jsonify({
                "success": False,
                "error": "OTP session expired. Please request a new OTP."
            }), 400
        
        # Check OTP expiration
        otp_data = otp_storage[session_id]
        if datetime.now() > otp_data['expires_at']:
            del otp_storage[session_id]
            return jsonify({
                "success": False,
                "error": "OTP has expired. Please request a new OTP."
            }), 400
        
        # Verify OTP
        if otp != otp_data['otp']:
            return jsonify({
                "success": False,
                "error": "Invalid OTP"
            }), 400
        
        # Update password
        global OWNER_PASSWORD
        OWNER_PASSWORD = new_password
        
        # Clear OTP from storage
        del otp_storage[session_id]
        
        return jsonify({
            "success": True,
            "message": "Password reset successfully!"
        })
        
    except Exception as e:
        print(f"[ERROR] Reset password error: {e}")
        return jsonify({
            "success": False,
            "error": "An error occurred. Please try again."
        }), 500


@app.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint."""
    session.pop('logged_in', None)
    return jsonify({"success": True, "message": "Logged out successfully"})


@app.route('/admin')
def admin():
    """Admin dashboard (protected)."""
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('admin.html')


@app.route('/api/recognize', methods=['POST'])
def api_recognize():
    """API endpoint for face recognition."""
    try:
        # Get image data from request
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({"error": "No image data provided"}), 400
        
        # Decode base64 image
        image_data = data['image'].split(',')[1] if ',' in data['image'] else data['image']
        image_bytes = base64.b64decode(image_data)
        
        # Get threshold (optional, defaults to 70)
        threshold = float(data.get('threshold', 70.0))
        
        # Recognize face
        result = recognize_face(image_bytes, threshold)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e), "success": False}), 500


@app.route('/api/attendance', methods=['GET'])
def api_get_attendance():
    """Get attendance records."""
    try:
        if not ATTENDANCE_PATH.exists():
            return jsonify({"attendance": []})
        
        df = pd.read_excel(ATTENDANCE_PATH)
        attendance_list = df.to_dict('records')
        return jsonify({"attendance": attendance_list})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/registered', methods=['GET'])
def api_get_registered():
    """Get list of registered users."""
    try:
        if labels is None:
            return jsonify({"users": []})
        
        users = list(labels.values())
        return jsonify({"users": users})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/register-user', methods=['POST'])
@login_required
def api_register_user():
    """Register a new user (owner only)."""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        samples = int(data.get('samples', 30))
        camera_index = int(data.get('camera_index', 0))
        
        if not name:
            return jsonify({"error": "Name is required"}), 400
        
        # Check if user already exists
        if labels:
            if name in labels.values():
                return jsonify({"error": f"User '{name}' already exists"}), 400
        
        # Run register_user.py script
        script_path = Path("register_user.py")
        if not script_path.exists():
            return jsonify({"error": "Registration script not found"}), 500
        
        # Execute registration
        result = subprocess.run(
            ['python', str(script_path), '--name', name, '--samples', str(samples), '--camera-index', str(camera_index)],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        if result.returncode != 0:
            return jsonify({"error": f"Registration failed: {result.stderr}"}), 500
        
        # Reload models after registration
        initialize_models()
        
        return jsonify({"success": True, "message": f"User '{name}' registered successfully"})
        
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Registration timed out"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/check-auth', methods=['GET'])
def api_check_auth():
    """Check if user is authenticated."""
    return jsonify({"authenticated": session.get('logged_in', False)})


def retrain_model():
    """Retrain the model after user deletion."""
    try:
        images = []
        labels_list = []
        label_map = {}
        current_label = 0

        # Load all images from remaining user directories
        for person_dir in sorted(DATA_DIR.iterdir()):
            if not person_dir.is_dir():
                continue
            name = person_dir.name
            label_map[current_label] = name

            for img_path in person_dir.glob("*.jpg"):
                img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                images.append(img)
                labels_list.append(current_label)

            current_label += 1

        if len(images) == 0:
            # No users left, delete model and labels
            if MODEL_PATH.exists():
                MODEL_PATH.unlink()
            if LABELS_PATH.exists():
                LABELS_PATH.unlink()
            return True

        # Train new model
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(images, np.array(labels_list, dtype=np.int32))
        recognizer.save(str(MODEL_PATH))

        # Save updated labels
        with LABELS_PATH.open("w", encoding="utf-8") as f:
            json.dump({str(k): v for k, v in label_map.items()}, f, indent=2)

        return True
    except Exception as e:
        print(f"[ERROR] Retraining failed: {e}")
        return False


@app.route('/api/delete-user', methods=['POST'])
@login_required
def api_delete_user():
    """Delete a user (owner only)."""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        
        if not name:
            return jsonify({"error": "Name is required"}), 400
        
        # Check if user exists
        if labels is None:
            return jsonify({"error": "No users registered"}), 400
        
        if name not in labels.values():
            return jsonify({"error": f"User '{name}' not found"}), 404
        
        # Find and delete user's directory
        user_dir = None
        for person_dir in DATA_DIR.iterdir():
            if person_dir.is_dir() and person_dir.name == name:
                user_dir = person_dir
                break
        
        if user_dir is None:
            # Try to find by matching pattern (name might have extra info)
            for person_dir in DATA_DIR.iterdir():
                if person_dir.is_dir() and name in person_dir.name:
                    user_dir = person_dir
                    break
        
        if user_dir is None:
            return jsonify({"error": f"User directory for '{name}' not found"}), 404
        
        # Delete the user's directory
        shutil.rmtree(user_dir)
        print(f"[INFO] Deleted user directory: {user_dir}")
        
        # Retrain the model
        if not retrain_model():
            return jsonify({"error": "Failed to retrain model after deletion"}), 500
        
        # Reload models
        initialize_models()
        
        return jsonify({"success": True, "message": f"User '{name}' deleted successfully"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    initialize_models()
    print("[INFO] Starting Flask server...")
    print("[INFO] Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)

