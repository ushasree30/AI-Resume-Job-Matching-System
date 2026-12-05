
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load API key
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

api_key = os.getenv("GEMINI_API_KEY", "").strip()

if not api_key:
    print("ERROR: API key missing. Check your .env file.")

else:
    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Reply with exactly: Gemini connection successful!"
        )

        print("SUCCESS: Gemini connection established!")
        print(response.text)

    except Exception as error:
        print("Gemini connection failed.")
        print("Error:", error)
