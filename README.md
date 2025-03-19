# 🎯 Face Recognition Attendance System

This project is an **Attendance System** powered by **face recognition** technology. It captures and recognizes faces to automatically mark attendance. It’s built using Python and relies on the `face_recognition` library.

✨ **Features:**

- Face Registration with GUI
- Automatic Face Encoding and Saving
- Attendance Marking via Face Recognition
- Encodings stored securely in a `.pkl` file

---

## 📁 Project Structure

```plaintext
📂 Face_Recognition_Attendance_System
│
├── 📄 requirements.txt        # All required packages
│
├── 🛠️ registration.py         # Handles face registration logic
│
├── 🖥️ registration_gui.py     # GUI for registering faces easily
│
├── 📝 attendance.py           # Recognizes faces and marks attendance
│
└── 📌 encodings.pkl           # Stores face encodings for recognition
```

---

## 🚀 Installation

1. **Clone the Repository**

   ```bash
   git clone https://github.com/prakashtaz0091/Face-Recognition-Attendance-System.git
   ```

2. **Create Virtual Environment**

   - For Windows:

   ```bash
   python -m venv venv
   ```

   - For Linux/Mac:

   ```bash
   python3 -m venv venv
   ```

   OR

   ```bash
   pip3 install virtualenv
   virtualenv venv
   ```

3. **Activate Virtual Environment**

   - For Windows:

   ```bash
   venv\Scripts\activate
   ```

   - For Linux/Mac:

   ```bash
   source venv/bin/activate
   ```

4. **Install Required Packages**  
   Ensure you have Python 3.8+ installed, then run:
   ```bash
   pip install -r requirements.txt
   ```

---

## 📸 Registering Faces

1. **Run the Registration GUI**

   ```bash
   python registration_gui.py
   ```

   This opens a GUI window where you can capture the face and enter the name for registration. It automatically saves the encoding to `encodings.pkl`.

---

## ✅ Marking Attendance

To start the face recognition attendance system:

```bash
python attendance.py
```

The system captures your face and matches it against saved encodings to mark attendance automatically.

---

## 🔧 Customization

- **Change the webcam index:** If you have multiple cameras, modify `cv2.VideoCapture(0)` in `attendance.py` to `cv2.VideoCapture(1)` (or other index).
- **Adjust recognition sensitivity:** The face recognition model allows tuning tolerance. In `attendance.py`, modify:
  ```python
  matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
  ```
  Lower the tolerance for stricter matching (e.g., `0.4`) or increase for more lenient matching (e.g., `0.6`).

---

## 📌 Notes

- Ensure `encodings.pkl` is saved after registration.
- For optimal recognition, ensure good lighting and face visibility.
- Supports multiple people — register each person individually.

---

## 🛠️ Troubleshooting

**Issue:** Camera not working?  
✅ Ensure your webcam is connected and accessible.  
✅ Try changing the camera index (`0`, `1`, etc.).

**Issue:** Face not recognized?  
✅ Ensure you registered properly.  
✅ Try adjusting the `tolerance` value in `attendance.py`.  
✅ Ensure the lighting is good and the face is clearly visible.

---

## 📜 License

This project is open-source under the **MIT License** — feel free to contribute or modify!
