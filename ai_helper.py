
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent

# Load local .env when running on your computer.
# Render will supply environment variables separately.
load_dotenv(BASE_DIR / ".env")

MODEL_NAME = "gemini-flash-lite-latest"


def analyze_student(name, attendance, result):
    """Generate academic feedback using Google Gemini."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return (
            "Gemini AI is not configured. "
            "Please add GEMINI_API_KEY to the environment variables."
        )

    prompt = f"""
You are StudentAI, an academic performance assistant.

Student Name: {name}
Attendance: {attendance}%
Internal Marks: {result['internal_60']} / 60
End Semester Marks: {result['end_sem_40']} / 40
Total Marks: {result['total_marks']} / 100
University Grade: {result['letter_grade']}
Grade Point: {result['grade_point']}
Description: {result['description']}

Prepare a personalized academic report containing:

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
        client = genai.Client(
            api_key=api_key,
            http_options={"api_version": "v1beta"}
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return response.text or "Gemini returned an empty response."

    except Exception:
        print("Gemini AI request failed.")
        return (
            "AI analysis is temporarily unavailable. "
            "Your university grade has still been calculated successfully."
        )
