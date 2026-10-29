import cv2

print("=" * 60)
print("SMARTGUARD CAMERA TEST")
print("=" * 60)

print("Opening webcam...")

cap = cv2.VideoCapture(
    0,
    cv2.CAP_DSHOW
)

if not cap.isOpened():

    print("DirectShow failed.")

    cap.release()

    print("Trying default backend...")

    cap = cv2.VideoCapture(0)


if not cap.isOpened():

    print("=" * 60)
    print("CAMERA FAILED")
    print("=" * 60)

    exit()


print("Camera opened successfully.")

print("Reading frame...")

success, frame = cap.read()


if not success:

    print("Could not read frame.")

    cap.release()

    exit()


print("Frame received.")

print(
    "Frame size:",
    frame.shape
)


while True:

    success, frame = cap.read()

    if not success:

        print(
            "Frame read failed."
        )

        break


    cv2.imshow(
        "SmartGuard Camera Test",
        frame
    )


    key = cv2.waitKey(1) & 0xFF


    if key == ord("q"):

        break


cap.release()

cv2.destroyAllWindows()

print("Camera test finished.")