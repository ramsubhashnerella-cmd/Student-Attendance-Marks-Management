# Student Attendance & Marks Management System

A beginner-friendly full-stack college project built with **Python Flask, SQLite, HTML, CSS and Bootstrap-style custom CSS**. It provides a dashboard, student records, attendance entry, marks entry and student-wise reports.

## Features

- Dashboard with student count, attendance rate and average marks.
- Add students with unique roll numbers; delete students.
- Record attendance by date and subject. Re-entering the same student's attendance for the same subject/date updates the existing record.
- Record marks by student, subject and exam. Re-entering the same student/subject/exam updates the existing marks.
- Student-wise attendance and marks report.
- SQLite database is created automatically on first run.

## Requirements

- Python 3.9 or newer
- pip

## Run locally

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment (recommended):

   **Windows**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open http://127.0.0.1:5000 in your browser.

The `students.db` SQLite database is generated in the project folder automatically.

## Project structure

```text
student-attendance-marks/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── students.html
│   ├── attendance.html
│   ├── marks.html
│   └── reports.html
└── static/
    └── style.css
```

## Upload to GitHub

Create an empty repository on GitHub, then run these commands inside this folder:

```bash
git init
git add .
git commit -m "Initial student attendance and marks management system"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL.

## Notes

- This is an educational starter project. It does not include user login/roles or production security.
- Before deploying publicly, set a strong secret key using an environment variable, turn off Flask debug mode, add authentication and authorization, and use a production WSGI server.
- Do not commit your local database or virtual environment. They are excluded by `.gitignore`.
