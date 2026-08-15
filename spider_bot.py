# spider_bot.py

from voice.speak import speak

def activate_spider():
    speak("Activating spider bot system...")
    print("🕷️ Spider bot system activated.")

    # Simulate actual activation (replace with real control logic or API call)
    try:
        # Example: requests.post("http://localhost:5000/spider/activate")
        # or GPIO pin activation on Raspberry Pi
        speak("Spider bot is now active and ready for commands.")
    except Exception as e:
        speak(f"Failed to activate spider bot due to: {e}")
