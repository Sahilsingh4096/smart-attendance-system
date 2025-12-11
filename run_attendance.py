import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Set, Tuple

import cv2
import numpy as np
import pandas as pd


DATA_DIR = Path("data/faces")
MODEL_PATH = Path("models/lbph_model.xml")
LABELS_PATH = Path("models/labels.json")
ATTENDANCE_PATH = Path("attendance.xlsx")
CASCADE_PATH = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"


def load_model() -> Tuple[cv2.face_LBPHFaceRecognizer, Dict[int, str]]:
    if not MODEL_PATH.exists() or not LABELS_PATH.exists():
        raise FileNotFoundError("Model or labels not found. Run register_user.py first.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(MODEL_PATH))

    with LABELS_PATH.open("r", encoding="utf-8") as f:
        labels_raw = json.load(f)
    labels = {int(k): v for k, v in labels_raw.items()}
    return recognizer, labels


def mark_attendance(name: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_row = pd.DataFrame([{"Name": name, "Timestamp": timestamp}])

    if ATTENDANCE_PATH.exists():
        df = pd.read_excel(ATTENDANCE_PATH)
        df = pd.concat([df, new_row], ignore_index=True)
    else:
        df = new_row

    df.to_excel(ATTENDANCE_PATH, index=False)
    print(f"[ATTENDANCE] {name} @ {timestamp}")


def run(camera_index: int, threshold: float) -> None:
    recognizer, labels = load_model()
    cascade = cv2.CascadeClassifier(str(CASCADE_PATH))
    cap = cv2.VideoCapture(camera_index)

    recorded: Set[str] = set()
    print("[INFO] Starting attendance. Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[WARN] Unable to read from webcam. Exiting.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)

        for (x, y, w, h) in faces:
            roi = gray[y : y + h, x : x + w]
            roi_resized = cv2.resize(roi, (200, 200))

            label_id, confidence = recognizer.predict(roi_resized)
            name = labels.get(label_id, "Unknown")

            if confidence <= threshold and name != "Unknown":
                if name not in recorded:
                    mark_attendance(name)
                    recorded.add(name)
                color = (0, 200, 0)
                text = f"{name} ({confidence:.1f})"
            else:
                color = (0, 0, 255)
                text = f"Unknown ({confidence:.1f})"

            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        cv2.imshow("Smart Attendance", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Attendance session ended.")


def main():
    parser = argparse.ArgumentParser(description="Run face-recognition-based attendance.")
    parser.add_argument("--camera-index", type=int, default=0, help="Index of webcam (default 0)")
    parser.add_argument("--threshold", type=float, default=70.0, help="LBPH confidence threshold (lower = stricter)")
    args = parser.parse_args()

    run(args.camera_index, args.threshold)


if __name__ == "__main__":
    main()

