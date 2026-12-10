class DetectionService:
    def __init__(self, model):
        self.model = model

    def detect_person(self, frame):
        results = self.model(frame)
        person_detected = any(
            int(cls) == 0 for *_, conf, cls in results.xyxy[0]
        )
        annotated = results.render()[0]
        return annotated, person_detected
