
import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent

# Load .env locally. Render supplies environment variables separately.
load_dotenv(BASE_DIR / ".env")

# Read model name from Render, with a current default.
MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
).strip()


def analyze_student(name, attendance, result):
    """Generate personalized academic feedback using Google Gemini."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        logging.error("GEMINI_API_KEY is missing.")
        return (
            "Gemini AI is not configured. "
            "Please configure the API key in Render."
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
        client = genai.Client(api_key=api_key)

        logging.info("Sending student analysis request to Gemini.")

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        analysis = getattr(response, "text", None)

        if not analysis or not analysis.strip():
            logging.error("Gemini returned an empty response.")
            return "Gemini returned an empty response. Please try again."

        logging.info("Gemini analysis generated successfully.")

        return analysis.strip()

    except Exception:
        # Log the real error in Render without exposing the API key.
        logging.exception(
            "Gemini request failed. Model: %s",
            MODEL_NAME
        )

        return (
            "AI analysis is temporarily unavailable. "
            "Your university grade has still been calculated successfully."
        )
