# -------------------------------
# Victor Assistant – FULL Integrated Version (Updated)
# -------------------------------
import os, json, datetime, threading, ssl, webbrowser, urllib.parse, requests, playsound
import speech_recognition as sr
import pyttsx3
import wikipedia
from twilio.rest import Client
from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, render_template_string
import openai

# -------------------------------
# CONFIG – replace with your keys
# -------------------------------
OWM_KEY = "YOUR_OPENWEATHERMAP_API_KEY"
EMAIL_USER = "your@gmail.com"
EMAIL_PW = "your_app_password"
openai.api_key = "YOUR_OPENAI_API_KEY"
MQTT_BROKER = "192.168.1.50"

# -------------------------------
# GLOBALS
# -------------------------------
EXPECTING_SONG = False
HEALTH_DATA_FILE = "health_record.json"
WAKE_PHRASES = ["hey victor"]
DING_FILE = "ding.wav"

# -------------------------------
# SPEECH / LISTEN
# -------------------------------
engine = pyttsx3.init()
recogniser = sr.Recognizer()
mic = sr.Microphone()

def speak(txt: str):
    print("🗣", txt)
    engine.say(txt)
    engine.runAndWait()

def listen_once(prompt="", timeout=7):
    if prompt:
        speak(prompt)
    with mic as source:
        recogniser.adjust_for_ambient_noise(source)
        audio = recogniser.listen(source, phrase_time_limit=timeout)
    try:
        return recogniser.recognize_google(audio, language="en-IN")
    except sr.UnknownValueError:
        return ""

# -------------------------------
# JSON HELPERS
# -------------------------------
def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def load_json(path, default):
    return json.load(open(path)) if os.path.exists(path) else default

# -------------------------------
# HEALTH MODULE
# -------------------------------
def load_health():
    return load_json(HEALTH_DATA_FILE, {"patient_name": "", "health_issue": "", "appointments": [], "hospital_number": ""})

def save_health(d):
    save_json(HEALTH_DATA_FILE, d)

def start_medical_module():
    d = load_health()
    d["patient_name"] = listen_once("Name?")
    d["health_issue"] = listen_once("Health issue?")
    save_health(d)
    speak("Saved.")

def show_health_records():
    d = load_health()
    speak(f"Patient {d['patient_name']} with {d['health_issue']}" if d['patient_name'] else "No health records")

def set_appointment():
    d = load_health()
    if not d['patient_name']:
        return speak("Start medical module first")
    date = listen_once("Date? (DD-MM-YYYY)")
    time_s = listen_once("Time?")
    hosp = listen_once("Hospital?")
    doc = listen_once("Doctor?")
    loc = listen_once("Location?")
    if all([date, time_s, hosp, doc, loc]):
        appt = {"date": date, "time": time_s, "hospital": hosp, "doctor": doc, "location": loc}
        d['appointments'].append(appt)
        save_health(d)
        speak("Appointment saved")

def todays_appointment():
    d = load_health()
    today = datetime.datetime.now().strftime("%d-%m-%Y")
    matches = [a for a in d['appointments'] if a['date'] == today]
    if not matches:
        return speak("No appointments today")
    for a in matches:
        speak(f"{a['time']} with Dr {a['doctor']} at {a['hospital']}")

# -------------------------------
# MUSIC & WIKI
# -------------------------------
def play_music(query: str):
    if not query:
        return speak("No song name heard.")
    speak(f"Searching YouTube for {query}")
    q = urllib.parse.quote_plus(query)
    webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
    speak("Opened YouTube, enjoy!")

def who_is(name: str):
    try:
        speak(wikipedia.summary(name, sentences=2, auto_suggest=True))
    except Exception:
        webbrowser.open(f"https://www.google.com/search?q=who+is+{urllib.parse.quote_plus(name)}")
        speak("Opened Google.")

# -------------------------------
# REMINDER
# -------------------------------
scheduler = BackgroundScheduler()
scheduler.start()

def set_reminder(text, when_str):
    try:
        now = datetime.datetime.now()
        future = datetime.datetime.strptime(when_str, "%I %p")
        future = future.replace(year=now.year, month=now.month, day=now.day)
        delay = (future - now).total_seconds()
        if delay <= 0:
            delay += 86400
        scheduler.add_job(lambda: speak(f"Reminder: {text}"), 'date', run_date=now + datetime.timedelta(seconds=delay))
        speak("Reminder set")
    except Exception:
        speak("Time format should be like '5 PM' or '11 AM'")

# -------------------------------
# WEATHER
# -------------------------------
def weather_now(city="Chennai"):
    try:
        data = requests.get(f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OWM_KEY}&units=metric").json()
        temp = data['main']['temp']
        desc = data['weather'][0]['description']
        speak(f"{city} {temp:.0f}°C with {desc}")
    except:
        speak("Weather unavailable")

# -------------------------------
# EMERGENCY ALERT
# -------------------------------
def send_emergency_alert():
    d = load_health()
    phone = d.get('hospital_number') or listen_once("10-digit hospital number?")
    phone = "".join(filter(str.isdigit, phone))
    if len(phone) != 10:
        return speak("Invalid phone")
    d['hospital_number'] = phone
    save_health(d)

    acc = "your_account_sid_here"
    token = "your_auth_token_here"
    tw_num = "+14155238886"

    try:
        Client(acc, token).messages.create(
            body=f"Emergency! Patient {d.get('patient_name', 'Unknown')} needs help",
            from_=tw_num,
            to="+91" + phone
        )
        speak("Emergency SMS sent")
    except Exception:
        speak("SMS failed")

# -------------------------------
# CHATGPT Q&A
# -------------------------------
def chatgpt_answer(query):
    try:
        completion = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": query}]
        )
        answer = completion.choices[0].message["content"]
        speak(answer)
    except Exception as e:
        speak("ChatGPT request failed")
        print("Error:", e)

# -------------------------------
# DASHBOARD
# -------------------------------
app = Flask(__name__)

@app.route('/')
def dash():
    return render_template_string('<h1>Victor Dashboard</h1><pre>{{d}}</pre>', d=json.dumps(load_health(), indent=4))

def start_dashboard():
    threading.Thread(target=lambda: app.run(port=5000), daemon=True).start()
    speak("Dashboard at http://localhost:5000")

# -------------------------------
# ROUTE COMMANDS
# -------------------------------
def route_command(query):
    global EXPECTING_SONG
    if "play music" in query:
        EXPECTING_SONG = True
        speak("Say any song or movie name")
    elif EXPECTING_SONG:
        play_music(query)
        EXPECTING_SONG = False
    elif "set reminder" in query:
        task = listen_once("Reminder for what?")
        t = listen_once("Time?")
        set_reminder(task, t)
    elif "weather" in query:
        city = listen_once("City?") or "Chennai"
        weather_now(city)
    elif "dashboard" in query:
        start_dashboard()
    elif "who is" in query:
        who_is(query.replace("who is", ""))
    elif "start medical module" in query:
        start_medical_module()
    elif "show health records" in query:
        show_health_records()
    elif "set appointment" in query:
        set_appointment()
    elif "show my appointments" in query:
        todays_appointments()
    elif "send emergency alert" in query:
        send_emergency_alert()
    elif "victor" in query:
        chatgpt_answer(query)
    elif "stop" in query:
        speak("Good Bye Boss And Have A Great Day For U Boss")
        os._exit(0)
    else:
        speak("Sorry I didn't get that")

# -------------------------------
# ACTIVE LISTEN
# -------------------------------
def active_command():
    q = listen_once(timeout=8).lower()
    if not q:
        speak("I didn't catch that. Say the command again or say stop.")
        return True
    print("🎤 Command heard:", q)
    route_command(q)
    return True

# -------------------------------
# PASSIVE LOOP
# -------------------------------
def passive_loop():
    print("✅ Wake listener started.")
    while True:
        phrase = listen_once(timeout=3).lower()
        print("👂 Heard:", phrase)
        if any(p in phrase for p in WAKE_PHRASES):
            if os.path.exists(DING_FILE):
                threading.Thread(target=lambda: playsound.playsound(DING_FILE, block=True), daemon=True).start()
            speak("Yes Boss?")
            while True:
                if not active_command():
                    break

# -------------------------------
# MAIN ENTRY
# -------------------------------
if __name__ == "__main__":
    print("🚀 Victor starting...")
    speak("Good day boss, Victor is online and ready")
    passive_loop()
