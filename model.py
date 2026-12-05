"""University grading rules for the StudentAI grade estimator.

The grade is calculated from internal marks (out of 60) plus end-semester
marks (out of 40). Attendance is recorded separately and is not added to marks.
"""

MODEL_NAME = "University grading rules (deterministic calculator)"

GRADE_BANDS = [
    (90, 100, "O", 10, "Outstanding"),
    (80, 89.999999, "A+", 9, "Excellent"),
    (70, 79.999999, "A", 8, "Very Good"),
    (60, 69.999999, "B+", 7, "Good"),
    (50, 59.999999, "B", 6, "Above Average"),
    (45, 49.999999, "C", 5, "Average"),
    (40, 44.999999, "P", 4, "Pass"),
    (0, 39.999999, "F", 0, "Fail"),
]

SPECIAL_STATUSES = {
    "I": (0, "Incomplete"),
    "AU": (0, "Audit"),
    "W": (0, "Withdraw"),
    "AB": (0, "Absent"),
}


def calculate_grade(internal_60, end_sem_40, status="Regular"):
    if status in SPECIAL_STATUSES:
        point, description = SPECIAL_STATUSES[status]
        return {
            "internal_60": internal_60,
            "end_sem_40": end_sem_40,
            "total_marks": None,
            "letter_grade": status,
            "grade_point": point,
            "description": description,
            "result_status": status,
            "is_special": True,
        }

    total = round(internal_60 + end_sem_40, 2)
    for low, high, letter, point, description in GRADE_BANDS:
        if low <= total <= high:
            return {
                "internal_60": internal_60,
                "end_sem_40": end_sem_40,
                "total_marks": total,
                "letter_grade": letter,
                "grade_point": point,
                "description": description,
                "result_status": "Regular",
                "is_special": False,
            }
    raise ValueError("Unable to calculate grade for the entered marks.")
