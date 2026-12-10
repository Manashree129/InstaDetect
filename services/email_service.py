import smtplib
import time
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

class EmailService:
    def __init__(self):
        self.last_email_time = 0
        self.interval = 60  # seconds

        self.sender = "instadetect2@gmail.com"
        self.receiver = "instadetectspy@gmail.com"
        self.password = "fwuygocpttctxsox"  # no spaces

    def send_alert(self, screenshot_path):
        now = time.time()

        if now - self.last_email_time < self.interval:
            return

        if not screenshot_path or not os.path.exists(screenshot_path):
            return  # no screenshot to attach

        msg = MIMEMultipart()
        msg["From"] = self.sender
        msg["To"] = self.receiver
        msg["Subject"] = "🚨 InstaDetect Alert: Person Detected"

        body = f"""
A person was detected by InstaDetect.

Time: {time.ctime()}
Please find the attached screenshot.
"""
        msg.attach(MIMEText(body, "plain"))

        # ---- ATTACH IMAGE ----
        with open(screenshot_path, "rb") as f:
            mime = MIMEBase("application", "octet-stream")
            mime.set_payload(f.read())

        encoders.encode_base64(mime)
        filename = os.path.basename(screenshot_path)
        mime.add_header("Content-Disposition", f'attachment; filename="{filename}"')
        msg.attach(mime)

        try:
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(self.sender, self.password)
            server.send_message(msg)
            server.quit()

            self.last_email_time = now
            print("Email sent with screenshot")

        except Exception as e:
            print("Email error:", e)


        # sender = "instadetect2@gmail.com"
        # receiver = "instadetectspy@gmail.com"
        # password = "fwuygocpttctxsox"
