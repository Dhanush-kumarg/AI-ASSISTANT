import speech_recognition as sr

def listen_for_wake_word():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)
        try:
            command = recognizer.recognize_google(audio)
            return command
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return "Sorry, I couldn’t reach the recognition service."
