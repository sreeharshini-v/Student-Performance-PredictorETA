
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: Gemini API key not found in .env")
    raise SystemExit(1)

print("API key found.")

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(api_version="v1beta")
)

try:
    print("\nChecking available Gemini models...")

    models = list(client.models.list())

    available = []

    for model in models:
        actions = getattr(model, "supported_actions", []) or []

        if "generateContent" in actions:
            name = model.name.replace("models/", "")
            available.append(name)
            print("Available:", name)

    if not available:
        print("No models supporting generateContent were found.")
        raise SystemExit(1)

    # Prefer a current Flash-Lite model if your key supports it.
    preferred = [
        "gemini-3.5-flash-lite",
        "gemini-3.8-flash",
        "gemini-3.5-flash"
    ]

    selected = next(
        (name for name in preferred if name in available),
        available[0]
    )

    print("\nTesting model:", selected)

    response = client.models.generate_content(
        model=selected,
        contents="Reply with: Gemini is working successfully!"
    )

    print("\nSUCCESS!")
    print(response.text)

except Exception as error:
    print("\nGEMINI CONNECTION FAILED")
    print("Exact error:", repr(error))
