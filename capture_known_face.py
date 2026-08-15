import cv2

def capture_known_face():
    cap = cv2.VideoCapture(0)
    print("[INFO] Press 's' to save your image as 'known.jpg'.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to capture image")
            break

        cv2.imshow("Capture Face", frame)

        key = cv2.waitKey(1)
        if key == ord('s'):
            cv2.imwrite("known.jpg", frame)
            print("[INFO] Image saved as known.jpg")
            break
        elif key == ord('q'):
            print("[INFO] Capture canceled.")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    capture_known_face()
