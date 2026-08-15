import datetime
import webbrowser

def execute_command(command):
    if "time" in command:
        return f"The current time is {datetime.datetime.now().strftime('%H:%M')}"
    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube."
    elif "exit" in command or "shutdown" in command:
        return "Shutting down Victor. Goodbye!"
    else:
        return "I'm still learning. Try asking something else."
