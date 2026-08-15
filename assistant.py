import sys
import os
import pyttsx3
import speech_recognition as sr
import threading
import queue
import time
import dateparser
from datetime import datetime
from flask import Flask, request, jsonify

# ===== Import utility modules =====
from utils.openai_utils import ask_openai
from utils.invoice_utils import create_invoice, list_invoices
from health_monitor import analyze_vitals
from medicine_manager import save_medicine, start_medicine_reminder

# ===== Flask Setup =====
app = Flask(__name__)

APP_NAME = "Phoenix Man Power"
CORE_ENGINE = "Victor AI Core"

# ===========================
# TTS SYSTEM
# ===========================

speech_queue = queue.Queue()
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

def tts_worker():
    while True:
        text = speech_queue.get()
        if text == "STOP_TTS":
            break
        try:
            print(f"{CORE_ENGINE}: {text}")
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("TTS Error:", e)
        speech_queue.task_done()

threading.Thread(target=tts_worker, daemon=True).start()

def speak(text):
    speech_queue.put(text)

# ===========================
# LISTEN FUNCTION (STABLE)
# ===========================
def listen():
    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Listening...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            audio = r.listen(source, timeout=5, phrase_time_limit=5)

        command = r.recognize_google(audio)
        print("You said:", command)
        return command.lower()

    except sr.WaitTimeoutError:
        return ""

    except sr.UnknownValueError:
        return ""

    except sr.RequestError:
        print("Internet issue.")
        return ""

    except Exception as e:
        print("Mic error:", e)
        return ""


# ===========================
# HEALTH MODULE
# ===========================

def handle_health(command):
    if "health" in command:

        speak("Enter blood pressure value.")
        try:
            bp = int(input("BP: "))
        except:
            bp = 120

        speak("Enter heart rate.")
        try:
            heart = int(input("Heart Rate: "))
        except:
            heart = 80

        result = analyze_vitals(bp, heart)

        speak(f"Blood pressure is {result['bp_status']} and heart rate is {result['heart_status']}.")
        return True

    return False

# ===========================
# INVOICE MODULE
# ===========================

def handle_invoice(command):
    if "create invoice" in command:

        customer = "Test Customer"
        items = [{"name": "Service", "qty": 1, "price": 1000}]
        invoice = create_invoice(customer, items)

        speak(f"Invoice {invoice['invoice_id']} created.")
        return True

    elif "show invoices" in command:
        invoices = list_invoices()
        if invoices:
            for inv in invoices:
                speak(f"Invoice {inv['invoice_id']} total {inv['total']}")
        else:
            speak("No invoices found.")
        return True

    return False

# ===========================
# MEDICINE MODULE
# ===========================

def handle_medicine(command):

    if "add medicine" in command:

        # 1️⃣ Medicine Name
        speak("What is the medicine name?")
        name = listen()

        if not name:
            speak("I did not hear the medicine name.")
            return True

        print("Medicine Name:", name)

        # 2️⃣ Before / After Food
        speak("Should you take it before food or after food?")
        food_type = listen()

        if not food_type:
            speak("I did not hear the food instruction.")
            return True

        if "before" in food_type:
            timing_type = "before food"
        elif "after" in food_type:
            timing_type = "after food"
        else:
            timing_type = "as prescribed"

        print("Food Type:", timing_type)

        # 3️⃣ Time
        speak("Tell me the consumption time. Example 9 30 AM.")
        raw_time = listen()

        if not raw_time:
            speak("I did not hear the time.")
            return True

        print("Raw Time:", raw_time)

        parsed_time = dateparser.parse(raw_time)

        if parsed_time:
            time_str = parsed_time.strftime("%I:%M %p")
        else:
            speak("Time not understood. Setting default 09:00 AM.")
            time_str = "09:00 AM"

        print("Final Time:", time_str)

        # 4️⃣ Save
        save_medicine(name, timing_type, time_str)

        speak(f"{name} scheduled at {time_str}, {timing_type}.")

        # 5️⃣ Start Reminder
        start_medicine_reminder(name, timing_type, time_str, speak)

        return True

    return False


# ===========================
# WEATHER PLACEHOLDER
# ===========================

def handle_apps_and_weather(command):
    if "weather" in command:
        speak("Weather feature coming soon.")
        return True
    return False

# ===========================
# FLASK ROUTE
# ===========================

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    command = data.get("command", "").lower()

    if not command:
        return jsonify({"reply": "Please say something, boss."})

    handled = (
        handle_invoice(command)
        or handle_apps_and_weather(command)
        or handle_health(command)
        or handle_medicine(command)
    )

    if not handled:
        reply = ask_openai(command)
        speak(reply)
    else:
        reply = "Command executed successfully."

    return jsonify({"reply": reply})

# ===========================
# START SYSTEM (VOICE LOOP)
# ===========================

# ===========================
# MAIN WAKE WORD LOOP
# ===========================

if __name__ == "__main__":

    speak(f"Good day boss. Welcome to {APP_NAME}. Powered by {CORE_ENGINE}.")

    while True:

        print("\n🎧 Waiting for wake word (say Phoenix)...")
        wake = listen()

        if not wake:
            continue

        if "phoenix" in wake:
            speak("Yes boss. What can I help you?")

            command = listen()

            if not command:
                speak("I did not hear any command.")
                continue

            print("Command received:", command)

            if "exit" in command or "stop" in command:
                speak("Shutting down. Goodbye boss.")
                break

            if (
                handle_invoice(command)
                or handle_health(command)
                or handle_medicine(command)
            ):
                continue
            else:
                reply = ask_openai(command)
                speak(reply)
