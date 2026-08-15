import os
from openai import OpenAI
from dotenv import load_dotenv

# Load the .env file
load_dotenv()

# Get API key from .env
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env file")

# Initialize OpenAI client
client = OpenAI(api_key=api_key)

def run_test():
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Hello Victor!"}]
        )
        print("✅ OpenAI Connection Successful!")
        print("Assistant reply:", response.choices[0].message.content)

    except Exception as e:
        print("❌ Error connecting to OpenAI:", e)

if __name__ == "__main__":
    run_test()
