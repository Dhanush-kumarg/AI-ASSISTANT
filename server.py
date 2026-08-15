from flask import Flask, request, jsonify
from flask_cors import CORS
import wikipedia
import openai

openai.api_key = "YOUR_OPENAI_API_KEY"  # <-- Replace with your actual API key

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({"message": "Victor Web Server is running"})

@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    message = data.get("message", "")
    print(f"🧠 Received from frontend: {message}")

    # Basic replies
    if "hi" in message.lower():
        reply = "Hi Boss, Victor here!"
    elif "tamilnadu cm" in message.lower():
        reply = "The Chief Minister of Tamil Nadu is M. K. Stalin."
    elif "weather" in message.lower():
        reply = "Currently sunny with 32°C in Chennai."
    else:
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": message}]
            )
            reply = response.choices[0].message["content"]
        except Exception as e:
            print("Error:", e)
            reply = "Sorry Boss, I couldn't connect to the AI server."

    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
