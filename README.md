# Smart Attendance System (Face Recognition)

Quick, webcam-based attendance tracker using OpenCV’s LBPH recognizer. Faces are registered from the webcam, a model is trained, and recognized attendees are logged to `attendance.xlsx`.

## Prerequisites
- Windows with a working webcam
- Python 3.13 (virtual env already created at `.venv`)

## Setup
```powershell
cd "C:\Users\Sahil Singh\OneDrive\Desktop\project"
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Register a face (collect samples + train)
```powershell
python register_user.py --name "Your Name" --samples 30
```
- Look at the camera; it will capture the largest detected face until it reaches the requested samples (press `q` to stop early).
- Each run saves images in `data/faces/<name>/` and retrains `models/lbph_model.xml` plus `models/labels.json`.

## Run attendance
```powershell
python run_attendance.py --threshold 70
```
- Shows the webcam feed with bounding boxes. Press `q` to quit.
- When a known face is confidently matched (confidence ≤ threshold), the name is logged once per session to `attendance.xlsx` with a timestamp.

### Useful flags
- `--camera-index`: choose a different webcam (default `0`).
- `--threshold`: lower numbers require a closer match (default `70`).

## Files
- `register_user.py`: capture samples and train LBPH model.
- `run_attendance.py`: live recognition + Excel attendance logging.
- `data/faces/`: stored face crops per person.
- `models/`: trained LBPH model + label map.
- `attendance.xlsx`: output log (auto-created).

## Notes
- Good lighting and front-facing shots improve recognition.
- If no model exists, run `register_user.py` first to create training data.

