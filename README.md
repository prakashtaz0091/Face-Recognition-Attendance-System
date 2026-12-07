# School Face Attendance System

Tkinter UI + OpenCV Haar cascade face detection + LBPH face recognition + SQLite records.

## Setup
    python -m venv venv
    venv\Scripts\activate          # Linux/Mac: source venv/bin/activate
    pip install -r requirements.txt
    python main.py

(tkinter ships with Python; on Debian/Ubuntu install it with `sudo apt install python3-tk`.)
Use `opencv-contrib-python` only - do not install `opencv-python` alongside it.

## Usage
1. **New Registration (right panel):** enter roll no, name, class, click *Register & Capture Face*.
   30 face images are captured and the model is retrained automatically.
2. **Take Attendance (left panel):** click *Start Attendance*. Recognised students are marked
   present once per day and appear in the table.

## Files
- `main.py`        - UI
- `face_engine.py` - detection, training, recognition (tune `CONF_THRESHOLD` here)
- `database.py`    - SQLite (`attendance.db`: `students`, `attendance`)
- `dataset/`, `trainer.yml` - created at runtime (face images and trained model)

Only one camera session runs at a time (attendance or registration).
