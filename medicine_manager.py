import json
import threading
import time
from datetime import datetime, timedelta

FILE_NAME = "medicine_schedule.json"


def save_medicine(name, timing_type, time_str):
    record = {
        "name": name,
        "type": timing_type,
        "time": time_str,
        "created_at": str(datetime.now())
    }

    try:
        with open(FILE_NAME, "r") as f:
            data = json.load(f)
    except:
        data = []

    data.append(record)

    with open(FILE_NAME, "w") as f:
        json.dump(data, f, indent=4)

    return record


def start_medicine_reminder(name, timing_type, time_str, speak_function):
    def reminder():
        try:
            # Convert given time string (09:30 AM) into datetime
            reminder_time = datetime.strptime(time_str, "%I:%M %p")
            now = datetime.now()

            # Set reminder for today
            reminder_time = reminder_time.replace(
                year=now.year,
                month=now.month,
                day=now.day
            )

            # If already passed, schedule tomorrow
            if reminder_time <= now:
                reminder_time = reminder_time + timedelta(days=1)

            seconds_to_wait = (reminder_time - now).total_seconds()

            print(f"[Medicine Scheduled] Will remind in {seconds_to_wait} seconds")

            # ⏳ Wait until correct time
            time.sleep(seconds_to_wait)

            # 🔔 Speak reminder
            speak_function(
                f"Boss, it is time to take {name} {timing_type}. Please take your medicine now."
            )

        except Exception as e:
            print("Medicine Reminder Error:", e)

    threading.Thread(target=reminder, daemon=True).start()
