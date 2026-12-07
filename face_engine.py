"""Face detection (Haar cascade) and recognition (LBPH) helpers."""
import os

import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODEL_PATH = os.path.join(BASE_DIR, "trainer.yml")

FACE_SIZE = (200, 200)
# LBPH confidence is a distance: LOWER = better match.
# Raise this if known students are shown as "Unknown", lower it if strangers get matched.
CONF_THRESHOLD = 70


class FaceEngine:
    def __init__(self):
        if not hasattr(cv2, "face"):
            raise RuntimeError(
                "cv2.face not found. Install 'opencv-contrib-python' "
                "(and uninstall 'opencv-python' if present)."
            )
        cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
        self.detector = cv2.CascadeClassifier(cascade_path)
        if self.detector.empty():
            raise RuntimeError(f"Could not load Haar cascade: {cascade_path}")
        self.recognizer = None
        self.load_model()

    # ---------- detection ----------
    def detect(self, frame):
        """Return (equalized gray image, list of (x, y, w, h))."""
        gray = cv2.equalizeHist(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        faces = self.detector.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80))
        return gray, faces

    @staticmethod
    def crop_face(gray, box):
        x, y, w, h = box
        return cv2.resize(gray[y:y + h, x:x + w], FACE_SIZE)

    # ---------- dataset / training ----------
    @staticmethod
    def save_samples(student_id, samples):
        folder = os.path.join(DATASET_DIR, str(student_id))
        os.makedirs(folder, exist_ok=True)
        for i, img in enumerate(samples):
            cv2.imwrite(os.path.join(folder, f"{i}.jpg"), img)

    def train(self):
        """Train LBPH on everything in dataset/. Returns True on success."""
        images, labels = [], []
        if not os.path.isdir(DATASET_DIR):
            return False
        for folder in os.listdir(DATASET_DIR):
            path = os.path.join(DATASET_DIR, folder)
            if not (folder.isdigit() and os.path.isdir(path)):
                continue
            for fname in os.listdir(path):
                img = cv2.imread(os.path.join(path, fname), cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    images.append(cv2.resize(img, FACE_SIZE))
                    labels.append(int(folder))
        if not images:
            return False
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(images, np.array(labels))
        recognizer.write(MODEL_PATH)
        self.recognizer = recognizer
        return True

    def load_model(self):
        if os.path.exists(MODEL_PATH):
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
            self.recognizer.read(MODEL_PATH)
        else:
            self.recognizer = None
        return self.recognizer is not None

    # ---------- recognition ----------
    def predict(self, face_img):
        """Return (student_id or None, confidence)."""
        if self.recognizer is None:
            return None, 999.0
        label, conf = self.recognizer.predict(face_img)
        return (label if conf < CONF_THRESHOLD else None), conf
