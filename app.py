
from flask import Flask, render_template, request, redirect, url_for, flash
import os

from database import (
    init_db,
    save_grade_record,
    get_recent_predictions,
    get_dashboard_stats
)

from model import calculate_grade
from ai_helper import analyze_student


# ---------------------------------
# FLASK APPLICATION CONFIGURATION
# ---------------------------------

app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "studentai-local-secret-key"
)

# Initialize SQLite database
init_db()


# ---------------------------------
# HOME / DASHBOARD
# ---------------------------------

@app.route("/")
def index():

    stats = get_dashboard_stats()
    recent = get_recent_predictions(limit=5)

    return render_template(
        "index.html",
        stats=stats,
        recent=recent,
        model_name="Google Gemini AI"
    )


# ---------------------------------
# STUDENT GRADE PREDICTION
# ---------------------------------

@app.route("/predict", methods=["GET", "POST"])
def predict():

    if request.method == "POST":

        try:

            # STEP 1: GET STUDENT DETAILS

            name = request.form.get("name", "").strip()

            if not name:
                raise ValueError(
                    "Please enter the student's name."
                )

            attendance = float(request.form["attendance"])
            internal_60 = float(request.form["internal_60"])
            end_sem_40 = float(request.form["end_sem_40"])

            status = request.form.get("status", "Regular")

            # STEP 2: VALIDATE STUDENT DETAILS

            validation_rules = [
                (attendance, 0, 100, "Attendance percentage"),
                (internal_60, 0, 60, "Internal marks"),
                (end_sem_40, 0, 40, "End-semester marks")
            ]

            for value, low, high, label in validation_rules:

                if not low <= value <= high:

                    raise ValueError(
                        f"{label} must be between {low} and {high}."
                    )

            # STEP 3: VALIDATE RESULT STATUS

            if status not in {"Regular", "I", "AU", "W", "AB"}:

                raise ValueError(
                    "Please select a valid result status."
                )

            # STEP 4: CALCULATE UNIVERSITY GRADE

            result = calculate_grade(
                internal_60,
                end_sem_40,
                status
            )

            app.logger.info(
                "University grade calculated for %s",
                name
            )

            # STEP 5: SEND STUDENT DETAILS TO GEMINI AI

            app.logger.info(
                "Sending student details to Gemini AI..."
            )

            ai_analysis = analyze_student(
                name,
                attendance,
                result
            )

            app.logger.info(
                "Gemini analysis function returned a response."
            )

            # STEP 6: SAVE STUDENT RECORD

            record_id = save_grade_record(
                name,
                attendance,
                internal_60,
                end_sem_40,
                result
            )

            # STEP 7: DISPLAY RESULT AND AI ANALYSIS

            return render_template(
                "result.html",
                name=name,
                attendance=attendance,
                result=result,
                record_id=record_id,
                ai_analysis=ai_analysis
            )

        except (ValueError, KeyError) as error:

            flash(str(error), "error")

            return redirect(
                url_for("predict")
            )

        except Exception as error:

            app.logger.exception(
                "Prediction processing failed: %s",
                error
            )

            flash(
                "Something went wrong. Please try again.",
                "error"
            )

            return redirect(
                url_for("predict")
            )

    # DISPLAY PREDICTION FORM

    return render_template(
        "predict.html",
        model_name="Google Gemini AI"
    )


# ---------------------------------
# STUDENT PREDICTION HISTORY
# ---------------------------------

@app.route("/history")
def history():

    records = get_recent_predictions(limit=100)

    return render_template(
        "history.html",
        records=records
    )


# ---------------------------------
# RUN FLASK APPLICATION
# ---------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
