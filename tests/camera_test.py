import cv2
from app.services.camera_service import camera_service

camera_service.start()

while True:

    frame = camera_service.get_frame()

    if frame is None:
        continue

    cv2.imshow("Camera Service Test", frame)

    if cv2.waitKey(1) == ord("q"):
        break

camera_service.stop()
cv2.destroyAllWindows()