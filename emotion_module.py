# emotion_module.py

import cv2
from fer import FER
from voice.speak import speak

def detect_mood():
    speak("Initializing emotion detection. Please look at the camera.")
    detector = FER(mtcnn=True)

    # Start webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        speak("Could not open webcam.")
        return

    speak("Detecting mood. Hold still for a moment.")
    result_detected = False

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Analyze frame
        result = detector.top_emotion(frame)
        if result:
            emotion, score = result
            speak(f"I detected that you are feeling {emotion} with a confidence of {int(score * 100)} percent.")
            result_detected = True
            break

        # Press 'q' to exit manually
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    if not result_detected:
        speak("Sorry, I couldn't detect any emotion.")

    cap.release()
    cv2.destroyAllWindows()
