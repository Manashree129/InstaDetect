import torch
import cv2
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# ===== Service Imports =====
from services.detection_service import DetectionService
from services.alert_service import AlertService
from services.email_service import EmailService
from app_utils.buzzer import Buzzer


# ===== Load YOLO Model =====
model = torch.hub.load('ultralytics/yolov5', 'yolov5s')


class YOLOApp:
    def __init__(self, root):
        self.root = root
        self.root.title("InstaDetect")
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="#1a1a1a")

        self.screen_width = root.winfo_screenwidth()
        self.screen_height = root.winfo_screenheight()

        # ===== Header =====
        header = tk.Frame(root, bg="#2c3e50", height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="InstaDetect",
            font=("Helvetica", 18, "bold"),
            bg="#2c3e50",
            fg="white"
        ).pack(side=tk.LEFT, padx=20)

        tk.Button(
            header,
            text="✕",
            font=("Helvetica", 16),
            bg="#c0392b",
            fg="white",
            relief="flat",
            command=self.quit_all
        ).pack(side=tk.RIGHT, padx=20)

        # ===== Controls =====
        self.button_frame = tk.Frame(root, bg="#1a1a1a")
        self.button_frame.pack(pady=10)

        self.activate_buzzer = tk.BooleanVar()

        tk.Checkbutton(
            self.button_frame,
            text="🔊 Activate Alerts",
            variable=self.activate_buzzer,
            bg="#1a1a1a",
            fg="white",
            selectcolor="#1a1a1a",
            font=("Helvetica", 12)
        ).grid(row=0, column=0, columnspan=4, pady=10)

        self.start_btn = tk.Button(
            self.button_frame,
            text="▶ Start Detection",
            font=("Helvetica", 14, "bold"),
            bg="#27ae60",
            fg="white",
            command=self.start_realtime
        )
        self.start_btn.grid(row=1, column=0, padx=10)

        self.pause_btn = tk.Button(
            self.button_frame,
            text="⏸ Pause",
            font=("Helvetica", 14, "bold"),
            bg="#f39c12",
            fg="white",
            command=self.pause_realtime,
            state=tk.DISABLED
        )
        self.pause_btn.grid(row=1, column=1, padx=10)

        self.quit_btn = tk.Button(
            self.button_frame,
            text="❌ Quit",
            font=("Helvetica", 14, "bold"),
            bg="#e74c3c",
            fg="white",
            command=self.quit_realtime,
            state=tk.DISABLED
        )
        self.quit_btn.grid(row=1, column=2, padx=10)



        # ===== Canvas =====
        self.canvas = tk.Canvas(root, bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # ===== Status =====
        self.status = tk.Label(
            root,
            text="Ready",
            bg="#2c3e50",
            fg="white",
            anchor="w"
        )
        self.status.pack(fill=tk.X)

        # ===== Camera & Flags =====
        self.cap = None
        self.running = False
        self.paused = False

        # ===== Services =====
        self.detection_service = DetectionService(model)
        self.email_service = EmailService()
        self.buzzer = Buzzer("assets/buzzer.mp3")
        self.alert_service = AlertService(
            self.buzzer,
            self.email_service
        )

    # ================= CAMERA =================

    def start_realtime(self):
        self.cap = cv2.VideoCapture(1)
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Camera not accessible")
            return

        self.running = True
        self.paused = False

        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL)
        self.quit_btn.config(state=tk.NORMAL)

        self.status.config(text="Real-time Detection Running...")
        self.update_video()

    def update_video(self):
        if not self.running or self.paused:
            return

        ret, frame = self.cap.read()
        if not ret:
            return

        annotated, person_detected = self.detection_service.detect_person(frame)

        if self.activate_buzzer.get():
            self.alert_service.handle(person_detected, annotated)

        resized = cv2.resize(
            annotated,
            (self.screen_width, self.screen_height)
        )

        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        img = ImageTk.PhotoImage(Image.fromarray(rgb))

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=img)
        self.canvas.image = img

        self.root.after(10, self.update_video)

    # ================= CONTROLS =================

    def pause_realtime(self):
        self.paused = True
        self.buzzer.stop()
        self.status.config(text="Detection Paused")
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)

    def quit_realtime(self):
        self.running = False
        self.paused = False

        if self.cap:
            self.cap.release()
            self.cap = None

        self.buzzer.stop()
        self.canvas.delete("all")
        self.status.config(text="Detection Stopped")

        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED)
        self.quit_btn.config(state=tk.DISABLED)


    def quit_all(self):
        self.quit_realtime()
        self.root.quit()


# ================= MAIN =================

if __name__ == "__main__":
    root = tk.Tk()
    app = YOLOApp(root)
    root.mainloop()
