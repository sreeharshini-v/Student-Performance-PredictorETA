# Student Performance and University Grade Estimator

A beginner-friendly full-stack college project built with Python Flask, SQLite,
HTML, CSS and JavaScript. It follows the university marks pattern and grading
reference supplied for this project.

## Features
- Record a student's attendance percentage.
- Enter internal assessment marks (assignments + mid examinations) out of 60.
- Enter actual or expected end-semester examination marks out of 40.
- Calculate total marks out of 100, letter grade, grade point and description.
- Support special result statuses: I (Incomplete), AU (Audit), W (Withdraw), AB (Absent).
- Dashboard with average total marks, F-grade count and letter-grade distribution.
- SQLite database and saved grade history.

## University marks calculation

`Total marks = Internal marks (out of 60) + End-semester marks (out of 40)`

Attendance is recorded and displayed separately. It is not added to the 100 marks.
For a pre-examination estimate, enter the end-semester marks you expect to score.

## Grading reference

| Marks | Grade | Grade point | Description |
|---:|:---:|---:|---|
| 90–100 | O | 10 | Outstanding |
| 80–89 | A+ | 9 | Excellent |
| 70–79 | A | 8 | Very Good |
| 60–69 | B+ | 7 | Good |
| 50–59 | B | 6 | Above Average |
| 45–49 | C | 5 | Average |
| 40–44 | P | 4 | Pass |
| Below 40 | F | 0 | Fail |

The special statuses I, AU, W and AB have grade point 0 and do not show a numeric
percentage/total grade.

## Run on Windows

1. Extract the ZIP file.
2. Open the `student_performance_predictor` folder in VS Code.
3. Open Terminal > New Terminal in that folder.
4. Run these commands:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python app.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

If PowerShell blocks activation, run the following commands without activating:

   ```powershell
   python -m pip install -r requirements.txt
   python app.py
   ```

## Project structure

```text
student_performance_predictor/
├── app.py
├── model.py
├── database.py
├── requirements.txt
├── README.md
├── run_windows.bat
├── run_mac_linux.sh
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── predict.html
│   ├── result.html
│   └── history.html
└── static/
    └── style.css
```

## Important notes

- This version calculates grades from the marks entered; it does not currently
  use TabPFN or another trained machine-learning model to predict unknown marks.
  If the end-semester examination has not happened, the student can enter an
  expected mark to estimate the final grade.
- Attendance is not included in the total because no attendance-to-marks rule
  was supplied. If your university has such a rule, it can be added separately.
- The app automatically adds the new grading columns to an older SQLite database.
  Old demo records without the new university marks are preserved but hidden from
  the updated grade history and statistics.
- This is an academic demonstration, not an official university result system.
  Confirm the grading bands and special statuses with your department before use.

## Troubleshooting

- `python is not recognized`: install Python and select "Add Python to PATH".
- `ModuleNotFoundError`: activate the virtual environment and run
  `pip install -r requirements.txt`.
- Port 5000 busy: change `app.run(debug=True)` in `app.py` to
  `app.run(debug=True, port=5001)` and open http://127.0.0.1:5001.
- To reset demo history, stop the app and delete `students.db`. It will be
  recreated the next time the app starts.
