import cv2
import os
import time

def save_screenshot(frame):
    os.makedirs("screenshots", exist_ok=True)
    path = f"screenshots/person_{int(time.time())}.jpg"
    cv2.imwrite(path, frame)
    return path   
