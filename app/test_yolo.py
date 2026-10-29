import cv2
from detector import detect_person

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()

    if not ret:
        break

    detected, frame = detect_person(frame)

    if detected:
        print("Person Detected")

    cv2.imshow("YOLO Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()