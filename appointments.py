import mysql.connector
from utils.speech import speak
from datetime import datetime

def tell_todays_appointments():
    try:
        # Connect to MySQL
        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="admin123",  # <-- replace with your MySQL root password
            database="victor_assistant"
        )
        cursor = db.cursor(dictionary=True)

        # Get today's date in YYYY-MM-DD format
        today = datetime.now().strftime("%Y-%m-%d")

        # Query appointments for today
        query = "SELECT * FROM appointments WHERE DATE(date) = %s"
        cursor.execute(query, (today,))
        results = cursor.fetchall()

        if not results:
            speak("Boss, you have no appointments today.")
        else:
            speak(f"Boss, you have {len(results)} appointments today.")
            for app in results:
                purpose = app.get("purpose", "No purpose")
                time = app.get("time", "No time")
                hospital = app.get("hospital", "No hospital")
                doctor = app.get("doctor", "No doctor")
                location = app.get("location", "No location")
                speak(f"Appointment for {purpose} at {time}, Hospital: {hospital}, Doctor: {doctor}, Location: {location}")

        cursor.close()
        db.close()

    except mysql.connector.Error as e:
        speak(f"Sorry Boss, I cannot fetch appointments. Error: {e}")
