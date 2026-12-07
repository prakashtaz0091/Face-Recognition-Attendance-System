"""School Face Attendance System - Tkinter UI.

Left panel : Take Attendance
Right panel: New Registration
"""
import csv
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog

import cv2
from PIL import Image, ImageTk

import database as db
from face_engine import FaceEngine

CAMERA_INDEX = 0
VIEW_W, VIEW_H = 420, 315
SAMPLES_NEEDED = 30      # face images captured per new student
SAMPLE_EVERY_N = 3       # take one sample every N frames (gives some variety)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("School Face Attendance System")
        self.resizable(False, False)

        db.init_db()
        try:
            self.engine = FaceEngine()
        except RuntimeError as e:
            messagebox.showerror("Setup error", str(e))
            self.destroy()
            raise SystemExit(1)

        self.cap = None
        self.mode = "idle"            # idle | attendance | register
        self.photo = None
        self.marked_ids = set()
        self.student_cache = {}
        self.reg_info = None
        self.reg_samples = []
        self.frame_count = 0

        self._build_ui()
        self._refresh_table()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        ttk.Label(self, text="School Face Attendance System",
                  font=("Segoe UI", 18, "bold")).pack(pady=(10, 4))
        container = ttk.Frame(self, padding=10)
        container.pack(fill="both", expand=True)

        # ----- Left: attendance -----
        left = ttk.LabelFrame(container, text=" Take Attendance ", padding=10)
        left.grid(row=0, column=0, padx=8, sticky="n")

        self.att_view = self._make_view(left)

        self.att_btn = ttk.Button(left, text="Start Attendance", command=self._toggle_attendance)
        self.att_btn.pack(pady=8, fill="x")

        self.att_status = ttk.Label(left, text="Ready", anchor="w")
        self.att_status.pack(fill="x")

        ttk.Label(left, text="Today's attendance:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        cols = ("roll", "name", "class", "time")
        self.table = ttk.Treeview(left, columns=cols, show="headings", height=6)
        for c, t, w in (("roll", "Roll No", 70), ("name", "Name", 160),
                        ("class", "Class", 80), ("time", "Time", 80)):
            self.table.heading(c, text=t)
            self.table.column(c, width=w, anchor="w")
        self.table.pack(fill="x")

        export = ttk.Frame(left)
        export.pack(fill="x", pady=(8, 0))
        ttk.Label(export, text="Date (YYYY-MM-DD, blank = all):").pack(side="left")
        self.export_date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(export, textvariable=self.export_date, width=12).pack(side="left", padx=6)
        ttk.Button(export, text="Export CSV", command=self._export_csv).pack(side="right")

        # ----- Right: registration -----
        right = ttk.LabelFrame(container, text=" New Registration ", padding=10)
        right.grid(row=0, column=1, padx=8, sticky="n")

        self.reg_view = self._make_view(right)

        form = ttk.Frame(right)
        form.pack(fill="x", pady=8)
        self.roll_var, self.name_var, self.class_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
        for i, (label, var) in enumerate((("Roll No:", self.roll_var),
                                          ("Full Name:", self.name_var),
                                          ("Class / Section:", self.class_var))):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=2)
            ttk.Entry(form, textvariable=var, width=36).grid(row=i, column=1, padx=8, pady=2)

        self.reg_btn = ttk.Button(right, text="Register & Capture Face", command=self._toggle_registration)
        self.reg_btn.pack(fill="x")

        self.progress = ttk.Progressbar(right, maximum=SAMPLES_NEEDED)
        self.progress.pack(fill="x", pady=(8, 2))
        self.reg_status = ttk.Label(right, text="Fill in the details, then click the button.", anchor="w")
        self.reg_status.pack(fill="x")

    @staticmethod
    def _make_view(parent):
        """Fixed-size video area (a label alone would resize itself to the image)."""
        box = tk.Frame(parent, width=VIEW_W, height=VIEW_H, bg="#222")
        box.pack()
        box.pack_propagate(False)
        label = tk.Label(box, text="Camera off", bg="#222", fg="#ccc")
        label.pack(fill="both", expand=True)
        return label

    # ------------------------------------------------------------ camera
    def _start_camera(self, mode):
        if self.mode != "idle":
            return False
        cap = cv2.VideoCapture(CAMERA_INDEX)
        if not cap.isOpened():
            messagebox.showerror("Camera error", "Could not open the camera.")
            return False
        self.cap, self.mode, self.frame_count = cap, mode, 0
        self._loop()
        return True

    def _stop_camera(self):
        self.mode = "idle"
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        for lbl in (self.att_view, self.reg_view):
            lbl.configure(image="", text="Camera off")
        self.att_btn.configure(text="Start Attendance", state="normal")
        self.reg_btn.configure(text="Register & Capture Face", state="normal")

    def _loop(self):
        if self.mode == "idle" or self.cap is None:
            return
        ok, frame = self.cap.read()
        if ok:
            frame = cv2.flip(frame, 1)
            frame = cv2.resize(frame, (VIEW_W, VIEW_H))
            self.frame_count += 1
            if self.mode == "attendance":
                self._process_attendance(frame)
                self._show(frame, self.att_view)
            elif self.mode == "register":
                self._process_registration(frame)
                self._show(frame, self.reg_view)
        if self.mode != "idle":
            self.after(30, self._loop)

    def _show(self, frame, label):
        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        self.photo = ImageTk.PhotoImage(img)
        label.configure(image=self.photo, text="")

    # -------------------------------------------------------- attendance
    def _toggle_attendance(self):
        if self.mode == "attendance":
            self._stop_camera()
            self.att_status.configure(text="Stopped")
            return
        if self.mode != "idle":
            messagebox.showinfo("Busy", "Finish or cancel registration first.")
            return
        if not self.engine.load_model():
            messagebox.showwarning("No data", "No faces registered yet. Register a student first.")
            return
        self.marked_ids = db.get_today_marked_ids()
        self.student_cache.clear()
        if self._start_camera("attendance"):
            self.att_btn.configure(text="Stop Attendance")
            self.reg_btn.configure(state="disabled")
            self.att_status.configure(text="Scanning...")

    def _process_attendance(self, frame):
        gray, faces = self.engine.detect(frame)
        for box in faces:
            x, y, w, h = box
            sid, conf = self.engine.predict(self.engine.crop_face(gray, box))
            if sid is None:
                color, text = (0, 0, 255), "Unknown"
            else:
                if sid not in self.student_cache:
                    self.student_cache[sid] = db.get_student(sid)
                student = self.student_cache[sid]
                if student is None:      # student deleted from DB but still in model
                    color, text = (0, 0, 255), "Unknown"
                else:
                    color, text = (0, 200, 0), student["name"]
                    if sid not in self.marked_ids:
                        self.marked_ids.add(sid)
                        if db.mark_attendance(sid):
                            self.att_status.configure(text=f"Marked present: {student['name']}")
                            self._refresh_table()
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, text, (x, max(y - 8, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    def _refresh_table(self):
        self.table.delete(*self.table.get_children())
        for r in db.get_today_attendance():
            self.table.insert("", "end", values=(r["roll_no"], r["name"], r["class_name"], r["time"]))

    def _export_csv(self):
        date = self.export_date.get().strip()
        if date:
            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Invalid date", "Use the format YYYY-MM-DD, e.g. 2026-12-07.")
                return
        rows = db.get_attendance(date or None)
        if not rows:
            messagebox.showinfo("No records", "No attendance records found for that selection.")
            return
        path = filedialog.asksaveasfilename(
            title="Save attendance CSV",
            defaultextension=".csv",
            initialfile=f"attendance_{date or 'all'}.csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if not path:
            return
        try:
            # utf-8-sig so Excel displays non-English names correctly
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Date", "Roll No", "Name", "Class", "Time"])
                for r in rows:
                    writer.writerow([r["date"], r["roll_no"], r["name"], r["class_name"], r["time"]])
        except OSError as e:
            messagebox.showerror("Export failed", str(e))
            return
        messagebox.showinfo("Exported", f"{len(rows)} record(s) saved to:\n{path}")

    # ------------------------------------------------------ registration
    def _toggle_registration(self):
        if self.mode == "register":
            self._stop_camera()
            self.progress["value"] = 0
            self.reg_status.configure(text="Registration cancelled.")
            return
        if self.mode != "idle":
            messagebox.showinfo("Busy", "Stop attendance first.")
            return

        roll, name, cls = (v.get().strip() for v in (self.roll_var, self.name_var, self.class_var))
        if not (roll and name and cls):
            messagebox.showwarning("Missing details", "Please fill in all fields.")
            return
        if db.roll_exists(roll):
            messagebox.showerror("Duplicate", f"Roll number '{roll}' is already registered.")
            return

        self.reg_info = (roll, name, cls)
        self.reg_samples = []
        self.progress["value"] = 0
        if self._start_camera("register"):
            self.reg_btn.configure(text="Cancel")
            self.att_btn.configure(state="disabled")
            self.reg_status.configure(text="Look at the camera. Move your head slightly...")

    def _process_registration(self, frame):
        gray, faces = self.engine.detect(frame)
        if len(faces) != 1:
            msg = "No face detected" if len(faces) == 0 else "Only one person please"
            self.reg_status.configure(text=msg)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 165, 255), 2)
            return

        box = faces[0]
        x, y, w, h = box
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 120, 0), 2)
        if self.frame_count % SAMPLE_EVERY_N == 0:
            self.reg_samples.append(self.engine.crop_face(gray, box))
            self.progress["value"] = len(self.reg_samples)
            self.reg_status.configure(text=f"Captured {len(self.reg_samples)}/{SAMPLES_NEEDED}")
        if len(self.reg_samples) >= SAMPLES_NEEDED:
            self._finish_registration()

    def _finish_registration(self):
        roll, name, cls = self.reg_info
        self._stop_camera()
        self.reg_status.configure(text="Saving and training model...")
        self.update_idletasks()
        try:
            sid = db.add_student(roll, name, cls)
        except Exception as e:
            messagebox.showerror("Database error", str(e))
            return
        self.engine.save_samples(sid, self.reg_samples)
        if self.engine.train():
            self.reg_status.configure(text=f"Registered {name} successfully.")
            messagebox.showinfo("Done", f"{name} (Roll {roll}) registered.")
        else:
            self.reg_status.configure(text="Saved, but model training failed.")
        for v in (self.roll_var, self.name_var, self.class_var):
            v.set("")
        self.progress["value"] = 0

    # -------------------------------------------------------------- misc
    def _on_close(self):
        self._stop_camera()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()