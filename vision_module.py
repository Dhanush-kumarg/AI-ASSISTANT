import cv2
from voice.speak import speak  # ✅ Enables voice response

def start_vision():
    cap = cv2.VideoCapture(0)
    speak_text = "Object detection started. Press 'Q' to quit."
    speak(speak_text)  # 🗣️ Victor speaks this

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.imshow("Vision Module", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


def record_face():
    cap = cv2.VideoCapture(0)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    speak_text = "Recording face data. Press 'Q' to quit."
    speak(speak_text)  # 🗣️ Victor speaks this

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)

        cv2.imshow("Face Recorder", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
