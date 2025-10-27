import cv2
import face_recognition
import pickle
import csv
from datetime import datetime
import sys
import os

# Load known faces
try:
    with open("encodings.pickle", "rb") as file:
        known_faces = pickle.load(file)
        # """
        # {
        #     'name1': [face_encoding1],
        #     'name2': [face_encoding2],
        #     ...
        # }
        # """
except FileNotFoundError:
    print(
        "❌ Error: No face data found! Please run the face capture script first."
    )
    sys.exit(1)

# Setup CSV file
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
csv_file = f"{timestamp}_attendance.csv"

# Ensure CSV has headers
if not os.path.exists(csv_file):
    with open(csv_file, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Timestamp"])

# Load existing attendance records to prevent duplicates
recorded_names = set()
with open(csv_file, "r") as file:
    reader = csv.reader(file)
    next(reader, None)  # Skip header
    for row in reader:
        if row:
            recorded_names.add(row[0])

print("\n🎥 Starting Attendance System")
print("Press 'q' to quit\n")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Error: Cannot access camera")
    sys.exit(1)

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Error: Failed to capture image")
        break

    # Detect faces in the current frame
    face_locations = face_recognition.face_locations(frame)
    face_encodings = face_recognition.face_encodings(frame, face_locations)

    for (top, right, bottom, left), face_encoding in zip(
        face_locations, face_encodings
    ):
        name = "Unknown"
        color = (0, 0, 255)  # Red for unknown

        matches = face_recognition.compare_faces(
            list(known_faces.values()), face_encoding
        )
        print("matches", matches)
        if True in matches:
            match_index = matches.index(True)
            print("match index", match_index)
            name = list(known_faces.keys())[match_index]
            color = (0, 255, 0)  # Green for recognized faces

            # Log attendance if not already recorded
            if name not in recorded_names:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open(csv_file, "a", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow([name, timestamp])
                recorded_names.add(name)
                print(f"✅ {name} marked present at {timestamp}")
            else:
                print(f"🟢 {name} already marked")

        else:
            print("❌ Unknown face detected!")

        # Draw rectangle and label
        cv2.rectangle(frame, (left, top), (right, bottom), color, 3)
        cv2.putText(
            frame,
            name,
            (left, top - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            color,
            2,
        )

    # Show the frame
    cv2.imshow("Attendance System", frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("\n📄 Attendance session ended. Data saved to:", csv_file)
