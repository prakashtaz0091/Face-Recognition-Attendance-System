import cv2
import face_recognition
import pickle
import csv
from datetime import datetime
import tkinter as tk
from tkinter import messagebox

# Load known faces
try:
    with open('encodings.pickle', 'rb') as file:
        known_faces = pickle.load(file)
except FileNotFoundError:
    messagebox.showerror("Error", "No face data found! Please run the face capture script first.")
    exit()

# Setup CSV file
timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
csv_file = f'{timestamp}_attendance.csv'

# Ensure CSV has headers
try:
    with open(csv_file, 'x', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Name', 'Timestamp'])
except FileExistsError:
    pass

# Load existing attendance records to prevent duplicates
recorded_names = set()
with open(csv_file, 'r') as file:
    reader = csv.reader(file)
    next(reader)  # Skip header
    for row in reader:
        recorded_names.add(row[0])

# Tkinter GUI Setup
root = tk.Tk()
root.title("Face Detection Attendance System")
root.geometry("400x300")

status_label = tk.Label(root, text="Press 'Start' to begin attendance", font=("Arial", 14))
status_label.pack(pady=20)

result_label = tk.Label(root, text="", font=("Arial", 14), fg="blue")
result_label.pack(pady=10)

def start_attendance():
    cap = cv2.VideoCapture(0)
    status_label.config(text="Attendance in progress... Look at the camera!")
    result_label.config(text="")
    root.update()

    while True:
        ret, frame = cap.read()
        if not ret:
            messagebox.showerror("Error", "Failed to capture image")
            break

        # Detect faces in the current frame
        face_locations = face_recognition.face_locations(frame)
        face_encodings = face_recognition.face_encodings(frame, face_locations)

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Draw white border while processing
            cv2.rectangle(frame, (left, top), (right, bottom), (255, 255, 255), 5)
            
            # Compare detected face with known faces
            matches = face_recognition.compare_faces(list(known_faces.values()), face_encoding)
            name = "Unknown"

            if True in matches:
                match_index = matches.index(True)
                name = list(known_faces.keys())[match_index]
                
                # Log attendance to CSV (only if not already recorded)
                if name not in recorded_names:
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    with open(csv_file, 'a', newline='') as file:
                        writer = csv.writer(file)
                        writer.writerow([name, timestamp])
                    recorded_names.add(name)
                    # Green border for successful recognition
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 5)
                else:
                    # Green border if already marked
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 5)

            else:
                result_label.config(text="❌ Unknown face detected!", fg="red")
                # Red border for unrecognized faces
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 5)

        # Show the frame
        cv2.imshow('Attendance System', frame)
        
        # Press 'q' to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    status_label.config(text="Attendance session ended.")

start_button = tk.Button(root, text="Start Attendance", command=start_attendance, font=("Arial", 14), bg="green", fg="white")
start_button.pack(pady=20)

exit_button = tk.Button(root, text="Exit", command=root.quit, font=("Arial", 14), bg="red", fg="white")
exit_button.pack(pady=10)

root.mainloop()
