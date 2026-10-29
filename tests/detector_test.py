import cv2

from app.services.camera_service import camera_service
from app.services.detector_service import detector_service

camera_service.start()

while True:

    frame = camera_service.get_frame()

    if frame is None:
        continue

    detected, frame = detector_service.detect(frame)

    if detected:
        cv2.putText(
            frame,
            "PERSON DETECTED",
            (20,40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,0,255),
            2
        )

    cv2.imshow("Detector Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera_service.stop()
cv2.destroyAllWindows()