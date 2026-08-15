import datetime
import string
import pyttsx3
from command_handlers.weather_module import get_weather
from command_handlers.jokes_module import tell_tamil_joke
from command_handlers.wikipedia_module import search_wikipedia
from command_handlers.vision_module import start_vision_module
from command_handlers.spider_bot import activate_spider
from command_handlers.music_module import play_music_prompt
from command_handlers.reminder_module import set_reminder_with_sms

# Import the appointments function
from appointments import tell_todays_appointments

engine = pyttsx3.init()

def speak(text):
    print(text)
    engine.say(text)
    engine.runAndWait()

# Normalize voice input: lowercase, remove punctuation, strip spaces
def normalize(text):
    return text.lower().translate(str.maketrans('', '', string.punctuation)).strip()

def handle_command(command):
    normalized_command = normalize(command)

    if "time" in normalized_command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time now is {now}")

    elif "tell me a joke" in normalized_command or "tell me two jokes" in normalized_command:
        speak("Here are some Tamil jokes for you, boss.")
        for _ in range(2 if "two" in normalized_command else 1):
            speak(tell_tamil_joke())

    elif "play music" in normalized_command:
        speak("Say anything — song or movie name to go")

    elif normalized_command.startswith("search wikipedia for"):
        topic = normalized_command.replace("search wikipedia for", "").strip()
        speak(search_wikipedia(topic))

    elif "search wikipedia" in normalized_command:
        speak("Please say: search Wikipedia for [topic]")

    elif "weather" in normalized_command:
        speak(get_weather())

    elif "start vision module" in normalized_command or "start vision mode module" in normalized_command:
        start_vision_module()

    elif "activate spider bot" in normalized_command or "activated spider bot" in normalized_command:
        activate_spider()

    elif "set reminder" in normalized_command:
        set_reminder_with_sms()

    elif "stop" in normalized_command:
        speak("Good Bye Boss And Have A Great Day For U Boss")
        exit()

    # ✅ Appointments command (fixed)
    elif "todays appointments" in normalized_command or "all the appointment details" in normalized_command:
        tell_todays_appointments()

    else:
        speak("Sorry, I did not understand that. Please try asking something else.")
