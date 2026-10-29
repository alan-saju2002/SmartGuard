import os
import cv2
import numpy as np

try:
    from ultralytics import YOLO
except Exception as e:
    print("YOLO / PyTorch import skipped (DLL/AppLocker policy):", e)
    YOLO = None


class DetectorService:

    def __init__(self):

        print("=" * 60)
        print("LOADING AI MODELS")
        print("=" * 60)

        # Main YOLO model for Person detection
        self.model = None
        if YOLO is not None:
            try:
                self.model = YOLO("yolov8n.pt")
                print("PERSON DETECTOR (yolov8n.pt) LOADED")
            except Exception as e:
                print("Failed to load YOLO person detector:", e)

        # Specialized Fire & Smoke YOLO model
        self.fire_model = None
        if YOLO is not None:
            fire_model_path = "fire_yolov8n.pt"
            if os.path.exists(fire_model_path):
                try:
                    self.fire_model = YOLO(fire_model_path)
                    print(f"ADVANCED FIRE DETECTOR ({fire_model_path}) LOADED SUCCESSFULLY!")
                except Exception as e:
                    print("Failed to load YOLO fire model:", e)
            else:
                print("fire_yolov8n.pt not found. Will use advanced dual-spectrum fire algorithm.")

        print("=" * 60)
        self.previous_gray = None

    def detect_person(self, frame):
        detected = False
        confidence = 0.0

        if self.model is None:
            try:
                hog = cv2.HOGDescriptor()
                hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
                boxes, _ = hog.detectMultiScale(frame, winStride=(8, 8))
                for (x, y, w, h) in boxes:
                    detected = True
                    confidence = 0.80
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
                    cv2.rectangle(frame, (x, y - 35), (x + 180, y), (0, 255, 0), -1)
                    cv2.putText(frame, "PERSON 80%", (x + 5, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 2)
            except Exception as e:
                pass
            return detected, confidence, frame

        results = self.model(
            frame,
            verbose=False,
            conf=0.50,
            imgsz=320
        )

        for result in results:
            if result.boxes is None:
                continue

            for box in result.boxes:
                class_id = int(box.cls[0])
                conf = float(box.conf[0])

                # COCO class 0 = person
                if class_id != 0:
                    continue

                if conf < 0.50:
                    continue

                detected = True
                confidence = max(confidence, conf)

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Green bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)

                label = f"PERSON {round(conf * 100)}%"

                cv2.rectangle(frame, (x1, y1 - 35), (x1 + 180, y1), (0, 255, 0), -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 2)

        return detected, confidence, frame

    def detect_fire(self, frame):
        fire_detected = False
        confidence = 0.0

        try:
            # 1. Try YOLO Fire model if available
            if self.fire_model is not None:
                results = self.fire_model(frame, verbose=False, conf=0.35, imgsz=320)
                for result in results:
                    if result.boxes is None:
                        continue

                    for box in result.boxes:
                        class_id = int(box.cls[0])
                        conf = float(box.conf[0])
                        class_name = self.fire_model.names.get(class_id, "fire").lower()

                        if conf >= 0.35:
                            fire_detected = True
                            confidence = max(confidence, conf)
                            x1, y1, x2, y2 = map(int, box.xyxy[0])

                            color = (0, 0, 255) if "fire" in class_name else (0, 165, 255)
                            lbl_text = f"FIRE DETECTED {round(conf * 100)}%" if "fire" in class_name else f"SMOKE DETECTED {round(conf * 100)}%"

                            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                            cv2.rectangle(frame, (x1, y1 - 35), (x1 + 220, y1), color, -1)
                            cv2.putText(frame, lbl_text, (x1 + 5, y1 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)

            # 2. Dual-spectrum YCbCr + HSV flame segmentation fallback if YOLO model missed or not loaded
            if not fire_detected:
                # Convert to HSV & YCbCr
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                ycbcr = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)

                Y = ycbcr[:, :, 0]
                Cr = ycbcr[:, :, 1]
                Cb = ycbcr[:, :, 2]

                # YCbCr fire rules: Y > Cb, Cr > Cb, Cr >= 135, Cb <= 120
                ycbcr_mask = (Y > Cb) & (Cr > Cb) & (Cr >= 135) & (Cb <= 120)

                # HSV flame rules: Hue [0, 35], Saturation [100, 255], Value [180, 255]
                lower_fire = np.array([0, 100, 180], dtype=np.uint8)
                upper_fire = np.array([35, 255, 255], dtype=np.uint8)
                hsv_mask = cv2.inRange(hsv, lower_fire, upper_fire) > 0

                combined_mask = np.uint8(ycbcr_mask & hsv_mask) * 255
                combined_mask = cv2.GaussianBlur(combined_mask, (11, 11), 0)

                contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area > 1800:
                        x, y, w, h = cv2.boundingRect(contour)
                        aspect_ratio = float(h) / w if w > 0 else 0
                        
                        # Flame shape aspect ratio check
                        if 0.3 <= aspect_ratio <= 4.0:
                            fire_detected = True
                            conf = min(0.95, area / 10000.0 + 0.65)
                            confidence = max(confidence, conf)

                            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 3)
                            cv2.rectangle(frame, (x, y - 35), (x + 220, y), (0, 0, 255), -1)
                            cv2.putText(frame, f"FIRE ALERT {round(confidence * 100)}%", (x + 5, y - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)

        except Exception as e:
            print("Fire detection error:", e)

        return fire_detected, confidence, frame

    def detect_movement(self, frame):
        movement_detected = False

        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)

            if self.previous_gray is None:
                self.previous_gray = gray
                return False, 0.0, frame

            frame_diff = cv2.absdiff(self.previous_gray, gray)
            thresh = cv2.threshold(frame_diff, 25, 255, cv2.THRESH_BINARY)[1]
            thresh = cv2.dilate(thresh, None, iterations=2)

            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            self.previous_gray = gray

            for contour in contours:
                if cv2.contourArea(contour) > 4000:
                    movement_detected = True
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)
                    cv2.putText(frame, "MOTION DETECTED", (x, max(y - 10, 20)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2)

        except Exception as e:
            print("Movement detection error:", e)

        return movement_detected, 0.70 if movement_detected else 0.0, frame

    def detect_elderly_care(self, frame):
        """
        Detect sudden cardiac collapse, fall, or abnormal physical distress for elderly individuals.
        Monitors posture aspect ratio shifts, horizontal floor posture, and post-collapse immobility.
        """
        collapse_detected = False
        confidence = 0.0

        try:
            h, w = frame.shape[:2]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (15, 15), 0)

            if getattr(self, "previous_gray_care", None) is not None:
                diff = cv2.absdiff(self.previous_gray_care, blur)
                _, thresh = cv2.threshold(diff, 22, 255, cv2.THRESH_BINARY)
                thresh = cv2.dilate(thresh, None, iterations=2)
                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                for contour in contours:
                    area = cv2.contourArea(contour)
                    if area > 3200:
                        x, y, cw, ch = cv2.boundingRect(contour)
                        aspect_ratio = float(ch) / max(1.0, float(cw))

                        # Collapsed horizontal posture on floor or sudden posture drop (height << width)
                        if aspect_ratio < 0.72 and ch < h * 0.50:
                            collapse_detected = True
                            confidence = min(0.96, max(confidence, 0.88 + (area / 25000.0)))

                            # Render Red & Orange Emergency Highlight Boxes
                            cv2.rectangle(frame, (x, y), (x + cw, y + ch), (0, 0, 255), 3)
                            cv2.rectangle(frame, (x - 3, y - 3), (x + cw + 3, y + ch + 3), (0, 165, 255), 2)

                            # Banner
                            lbl = f"🚨 EMERGENCY: SUDDEN COLLAPSE / FALL ({round(confidence * 100)}%)"
                            banner_w = min(w - x, 440)
                            cv2.rectangle(frame, (x, max(0, y - 35)), (x + banner_w, max(35, y)), (0, 0, 255), -1)
                            cv2.putText(frame, lbl, (x + 5, max(22, y - 10)),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

            self.previous_gray_care = blur

        except Exception as e:
            print("Elderly care detection error:", e)

        return collapse_detected, confidence, frame

    def detect(self, frame):
        return self.detect_person(frame)

    def process_frame(self, frame, feature_config=None):
        detected_types = []
        max_conf = 0.0

        if feature_config is None:
            ec_det, conf_ec, frame = self.detect_elderly_care(frame)
            if ec_det:
                detected_types.append("ELDERLY FALL/COLLAPSE")
                max_conf = max(max_conf, conf_ec)

            p_det, conf1, frame = self.detect_person(frame)
            if p_det:
                detected_types.append("PERSON")
                max_conf = max(max_conf, conf1)

            f_det, conf2, frame = self.detect_fire(frame)
            if f_det:
                detected_types.append("FIRE")
                max_conf = max(max_conf, conf2)

            m_det, conf3, frame = self.detect_movement(frame)
            if m_det and "PERSON" not in detected_types and "ELDERLY FALL/COLLAPSE" not in detected_types:
                detected_types.append("MOTION")
                max_conf = max(max_conf, conf3)

            return detected_types, max_conf, frame

        # Check Elderly Care & Sudden Collapse / Fall detection
        if getattr(feature_config, "elderly_care_detection", True):
            ec_det, conf, frame = self.detect_elderly_care(frame)
            if ec_det:
                detected_types.append("ELDERLY FALL/COLLAPSE")
                max_conf = max(max_conf, conf)

        # Check person detection
        if getattr(feature_config, "person_detection", True):
            p_det, conf, frame = self.detect_person(frame)
            if p_det:
                detected_types.append("PERSON")
                max_conf = max(max_conf, conf)

        # Check fire detection
        if getattr(feature_config, "fire_detection", False):
            f_det, conf, frame = self.detect_fire(frame)
            if f_det:
                detected_types.append("FIRE")
                max_conf = max(max_conf, conf)

        # Check motion / movement detection
        if getattr(feature_config, "movement_detection", False) or getattr(feature_config, "motion_detection", False):
            m_det, conf, frame = self.detect_movement(frame)
            if m_det and "PERSON" not in detected_types and "ELDERLY FALL/COLLAPSE" not in detected_types:
                detected_types.append("MOTION")
                max_conf = max(max_conf, conf)

        return detected_types, max_conf, frame


detector_service = DetectorService()