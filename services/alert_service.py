import time
from app_utils.screenshot import save_screenshot

class AlertService:
    def __init__(self, buzzer, email_service):
        self.buzzer = buzzer
        self.email_service = email_service

        self.last_screenshot_time = 0
        self.screenshot_interval = 5  # seconds
        self.latest_screenshot = None

    def handle(self, person_detected, frame):
        now = time.time()

        if person_detected:
            self.buzzer.start()

            # take screenshot every 5 seconds
            if now - self.last_screenshot_time >= self.screenshot_interval:
                self.latest_screenshot = save_screenshot(frame)
                self.last_screenshot_time = now

            # send email with latest screenshot
            self.email_service.send_alert(self.latest_screenshot)

        else:
            self.buzzer.stop()
