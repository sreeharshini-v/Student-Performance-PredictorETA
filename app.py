
from flask import Flask, render_template, request, redirect, url_for, flash
import os

from model import calculate_grade
from ai_helper import analyze_student

app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "studentai-local-secret-key"
)


@app.route("/")
def index():
    # No database: dashboard starts with empty statistics.
    stats = {
        "total": 0,
        "average": 0,
        "fail": 0,
        "counts": {
            "O": 0,
            "A+": 0,
            "A": 0,
            "B+": 0,
            "B": 0,
            "C": 0,
            "P": 0,
            "F": 0
        }
    }

    return render_template(
        "index.html",
        stats=stats,
        recent=[],
        model_name="Google Gemini AI"
    )


@app.route("/predict", methods=["GET", "POST"])
def predict():

    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()

            if not name:
                raise ValueError("Please enter the student's name.")

            attendance = float(request.form["attendance"])
            internal_60 = float(request.form["internal_60"])
            end_sem_40 = float(request.form["end_sem_40"])

            status = request.form.get("status", "Regular")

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

            if status not in {"Regular", "I", "AU", "W", "AB"}:
                raise ValueError("Please select a valid result status.")

            result = calculate_grade(
                internal_60,
                end_sem_40,
                status
            )

            ai_analysis = analyze_student(
                name,
                attendance,
                result
            )

            return render_template(
                "result.html",
                name=name,
                attendance=attendance,
                result=result,
                record_id="Not saved",
                ai_analysis=ai_analysis
            )

        except (ValueError, KeyError) as error:
            flash(str(error), "error")
            return redirect(url_for("predict"))

        except Exception:
            app.logger.exception("Prediction processing failed")
            flash("Something went wrong. Please try again.", "error")
            return redirect(url_for("predict"))

    return render_template(
        "predict.html",
        model_name="Google Gemini AI"
    )


@app.route("/history")
def history():
    # History is unavailable because this version does not save records.
    return render_template(
        "history.html",
        records=[]
    )


@app.route("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    app.run(
        debug=False,
        host="127.0.0.1",
        port=5000
    )
