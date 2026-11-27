import cv2
import re

class VisionSystem:
    """Camera, vehicle detection (YOLO) and OCR.
    YOLO and EasyOCR are loaded lazily so the application can still open if
    optional AI dependencies or model downloads are unavailable.
    """
    def __init__(self):
        self.camera = None
        self.model = None
        self.reader = None
        self.ai_message = "IA non initialisée"

    def open_camera(self, index=0):
        self.camera = cv2.VideoCapture(index)
        if not self.camera.isOpened():
            self.camera.release()
            self.camera = None
            return False
        return True

    def read_frame(self):
        if self.camera is None:
            return None
        ok, frame = self.camera.read()
        return frame if ok else None

    def close_camera(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None

    def load_detector(self):
        if self.model is not None:
            return True
        try:
            from ultralytics import YOLO
            self.model = YOLO("yolov8n.pt")
            self.ai_message = "YOLO prêt"
            return True
        except Exception as exc:
            self.ai_message = f"YOLO indisponible: {exc}"
            return False

    def detect_cars(self, frame):
        """Draw boxes around COCO vehicle classes: car, motorcycle, bus, truck."""
        output = frame.copy()
        detected = False
        if self.model is None:
            return output, False
        try:
            result = self.model.predict(frame, conf=0.35, verbose=False)[0]
            names = result.names
            vehicle_ids = {2, 3, 5, 7}
            for box in result.boxes:
                cls_id = int(box.cls[0])
                if cls_id in vehicle_ids:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    label = names.get(cls_id, "Vehicule")
                    cv2.rectangle(output, (x1, y1), (x2, y2), (80, 255, 130), 3)
                    cv2.putText(output, label, (x1, max(25, y1 - 10)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (80, 255, 130), 2)
                    detected = True
        except Exception as exc:
            self.ai_message = f"Erreur détection: {exc}"
        return output, detected

    def load_ocr(self):
        if self.reader is not None:
            return True
        try:
            import easyocr
            self.reader = easyocr.Reader(["en", "ar"], gpu=False)
            return True
        except Exception as exc:
            self.ai_message = f"OCR indisponible: {exc}"
            return False

    @staticmethod
    def clean_plate(text):
        text = text.strip().upper()
        text = re.sub(r"\s+", " ", text)
        return text

    def read_plate(self, frame):
        """General OCR attempt. For reliable Tunisian plates, train/use a
        dedicated plate detector and validate OCR against real local samples."""
        if not self.load_ocr():
            return ""
        try:
            import cv2
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
            gray = cv2.bilateralFilter(gray, 11, 17, 17)
            results = self.reader.readtext(gray, detail=0, paragraph=False)
            candidates = [self.clean_plate(t) for t in results if t.strip()]
            return max(candidates, key=len) if candidates else ""
        except Exception as exc:
            self.ai_message = f"Erreur OCR: {exc}"
            return ""
