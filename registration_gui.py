import cv2
import face_recognition
import pickle
import tkinter as tk
from tkinter import messagebox, simpledialog
from PIL import Image, ImageTk

# Initialize main window
root = tk.Tk()
root.title("Face Capture System")
root.geometry("600x800")

# Global variables
frame = None
face_locations = []
video_streaming = False
cap = None  # Initialize video capture object outside functions

# Function to capture and display video feed
def show_frame():
    global frame, face_locations, video_streaming
    if not video_streaming:
        return  # Stop the video stream when stopped
    
    ret, frame = cap.read()
    if ret:
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(frame_rgb)

        # Draw rectangles around detected faces
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(frame_rgb, (left, top), (right, bottom), (0, 255, 0), 2)

        # Convert OpenCV frame to a format Tkinter can display
        img = Image.fromarray(frame_rgb)
        img_tk = ImageTk.PhotoImage(image=img)
        video_label.img_tk = img_tk
        video_label.configure(image=img_tk)
    
    video_label.after(10, show_frame)

# Function to save the face encoding
def save_face():
    global frame, face_locations
    
    if len(face_locations) == 0:
        messagebox.showerror("Error", "No face detected! Please try again.")
        return
    
    if len(face_locations) > 1:
        messagebox.showerror("Error", "Multiple faces detected! Ensure only one face is visible.")
        return
    
    # Encode the detected face
    face_encodings = face_recognition.face_encodings(frame, face_locations)
    name = simpledialog.askstring("Save Face", "Enter name for this face:")
    
    if not name:
        messagebox.showwarning("Warning", "Name cannot be empty!")
        return
    
    # Load existing encodings or create a new one
    try:
        with open('encodings.pickle', 'rb') as file:
            known_faces = pickle.load(file)
    except FileNotFoundError:
        known_faces = {}
    
    # Check if the name already exists
    if name in known_faces:
        overwrite = messagebox.askyesno("Duplicate Name", f"The name '{name}' already exists. Overwrite?")
        if not overwrite:
            messagebox.showinfo("Info", "Face not saved.")
            return
    
    # Save the new or updated encoding
    known_faces[name] = face_encodings[0]

    with open('encodings.pickle', 'wb') as file:
        pickle.dump(known_faces, file)
    
    messagebox.showinfo("Success", f"Face for {name} saved successfully!")

# Function to safely quit
def quit_app():
    cap.release()
    root.destroy()

# Function to toggle start/stop buttons
def start_capture():
    global video_streaming, cap
    cap = cv2.VideoCapture(0)  # Restart video capture when starting
    video_streaming = True  # Start video stream
    start_button.pack_forget()
    stop_button.pack(pady=10)
    save_button.pack(pady=10)  # Show Save Face button after starting capture
    show_frame()

def stop_capture():
    global video_streaming, cap
    video_streaming = False  # Stop video stream
    cap.release()  # Release the video capture
    video_label.configure(image="")  # Clear the video display
    stop_button.pack_forget()
    save_button.pack_forget()  # Hide Save Face button when stopping capture
    start_button.pack(pady=10)

# GUI Layout
video_label = tk.Label(root)
video_label.pack()

start_button = tk.Button(root, text="Start Capture", command=start_capture)
start_button.pack(pady=10)

stop_button = tk.Button(root, text="Stop Capture", command=stop_capture)
stop_button.pack_forget()

save_button = tk.Button(root, text="Save Face", command=save_face)
save_button.pack_forget()  # Initially hide Save Face button

quit_button = tk.Button(root, text="Quit", command=quit_app)
quit_button.pack(pady=10)

# Start Tkinter loop
root.mainloop()
