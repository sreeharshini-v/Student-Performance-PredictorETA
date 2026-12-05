
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Find project directory
BASE_DIR = Path(__file__).resolve().parent

# Load API key
load_dotenv(BASE_DIR / ".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

# Use a current Gemini model
MODEL_NAME = "gemini-3.5-flash-lite"

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        api_version="v1beta"
    )
)

def analyze_student(name, attendance, result):
    """Generate student academic analysis using Gemini."""

    if client is None:
        return "Gemini API key is missing. Please check your .env file."

    prompt = f"""
You are StudentAI, an academic performance assistant.

Analyze this student:

Name: {name}
Attendance: {attendance}%
Internal Marks: {result['internal_60']} / 60
End Semester Marks: {result['end_sem_40']} / 40
Total Marks: {result['total_marks']} / 100
University Grade: {result['letter_grade']}
Grade Point: {result['grade_point']}
Description: {result['description']}

Prepare a personalized academic report with:

1. Overall Performance Analysis
2. Academic Strengths
3. Areas for Improvement
4. Attendance Analysis
5. Three Study Recommendations
6. Weekly Study Plan

Use simple English.
Be encouraging and realistic.
Do not change the university grade.
Attendance is separate from total marks.
"""

    try:
        print("Connecting to Gemini...")
        print("Selected model:", MODEL_NAME)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if response.text:
            print("Gemini response generated successfully!")
            return response.text

        return "Gemini returned an empty response."

    except Exception as error:
        print("GEMINI API ERROR:", repr(error))

        if hasattr(error, "code"):
            print("ERROR CODE:", error.code)

        if hasattr(error, "message"):
            print("ERROR MESSAGE:", error.message)

        return (
            "Gemini AI could not generate the report. "
            "Please check the terminal for the exact error."
        )
