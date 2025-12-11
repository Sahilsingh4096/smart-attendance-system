import argparse
import json
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np


DATA_DIR = Path("data/faces")
MODEL_PATH = Path("models/lbph_model.xml")
LABELS_PATH = Path("models/labels.json")
CASCADE_PATH = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"


def ensure_paths() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)


def capture_faces(name: str, samples: int, camera_index: int) -> None:
    ensure_paths()
    cascade = cv2.CascadeClassifier(str(CASCADE_PATH))
    cap = cv2.VideoCapture(camera_index)

    target_dir = DATA_DIR / name
    target_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    print(f"[INFO] Capturing {samples} face samples for {name} (press 'q' to stop)...")
    while count < samples:
        ret, frame = cap.read()
        if not ret:
            print("[WARN] Unable to read from webcam. Exiting capture loop.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
        if len(faces) == 0:
            cv2.imshow("Capture", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            continue

        # Use the largest detected face for stability
        x, y, w, h = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)[0]
        face_crop = gray[y : y + h, x : x + w]
        face_resized = cv2.resize(face_crop, (200, 200))

        filename = target_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        cv2.imwrite(str(filename), face_resized)
        count += 1

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, f"{name} ({count}/{samples})", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Capture", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"[INFO] Collected {count} samples for {name}.")


def load_dataset():
    images = []
    labels = []
    label_map = {}
    current_label = 0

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
            labels.append(current_label)

        current_label += 1

    return images, np.array(labels, dtype=np.int32), label_map


def train_model():
    images, labels, label_map = load_dataset()
    if len(images) == 0:
        raise RuntimeError("No face images found. Please capture samples first.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(images, labels)
    recognizer.save(str(MODEL_PATH))

    with LABELS_PATH.open("w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in label_map.items()}, f, indent=2)

    print(f"[INFO] Trained model saved to {MODEL_PATH}")
    print(f"[INFO] Labels saved to {LABELS_PATH}")


def main():
    parser = argparse.ArgumentParser(description="Register a new user and train the face recognizer.")
    parser.add_argument("--name", required=True, help="Name of the person to register")
    parser.add_argument("--samples", type=int, default=30, help="Number of face samples to capture")
    parser.add_argument("--camera-index", type=int, default=0, help="Index of the webcam (default 0)")
    args = parser.parse_args()

    capture_faces(args.name, args.samples, args.camera_index)
    train_model()


if __name__ == "__main__":
    main()

