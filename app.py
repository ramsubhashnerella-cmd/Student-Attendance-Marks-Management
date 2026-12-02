from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("students.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            email TEXT,
            department TEXT,
            year INTEGER
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent')),
            UNIQUE(student_id, subject, attendance_date),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            exam TEXT NOT NULL,
            score REAL NOT NULL CHECK(score >= 0),
            max_score REAL NOT NULL CHECK(max_score > 0 AND score <= max_score),
            UNIQUE(student_id, subject, exam),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """)

@app.route("/")
def dashboard():
    with get_db() as db:
        total_students = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        total_records = db.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
        present = db.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'").fetchone()[0]
        attendance_rate = round((present / total_records) * 100, 1) if total_records else 0
        average = db.execute("""
            SELECT ROUND(AVG(score * 100.0 / max_score), 1) FROM marks
        """).fetchone()[0] or 0
        recent = db.execute("""
            SELECT s.name, s.roll_no, a.subject, a.attendance_date, a.status
            FROM attendance a JOIN students s ON s.id=a.student_id
            ORDER BY a.attendance_date DESC, a.id DESC LIMIT 6
        """).fetchall()
    return render_template("dashboard.html", total_students=total_students,
                           attendance_rate=attendance_rate, average=average, recent=recent)

@app.route("/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        data = (request.form.get("roll_no","").strip(), request.form.get("name","").strip(),
                request.form.get("email","").strip(), request.form.get("department","").strip(),
                request.form.get("year") or None)
        if not data[0] or not data[1]:
            flash("Roll number and student name are required.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO students (roll_no,name,email,department,year) VALUES (?,?,?,?,?)", data)
                flash("Student added successfully.", "success")
            except sqlite3.IntegrityError:
                flash("That roll number already exists. Use a unique roll number.", "error")
        return redirect(url_for("students"))
    with get_db() as db:
        rows = db.execute("SELECT * FROM students ORDER BY roll_no").fetchall()
    return render_template("students.html", students=rows)

@app.post("/students/<int:student_id>/delete")
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student and related records deleted.", "success")
    return redirect(url_for("students"))

@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    if request.method == "POST":
        student_id = request.form.get("student_id")
        subject = request.form.get("subject","").strip()
        attendance_date = request.form.get("attendance_date") or date.today().isoformat()
        status = request.form.get("status")
        if not student_id or not subject or status not in ("Present", "Absent"):
            flash("Please complete all attendance fields.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("""INSERT INTO attendance (student_id,subject,attendance_date,status)
                                  VALUES (?,?,?,?) ON CONFLICT(student_id,subject,attendance_date)
                                  DO UPDATE SET status=excluded.status""",
                               (student_id, subject, attendance_date, status))
                flash("Attendance saved.", "success")
            except sqlite3.IntegrityError:
                flash("Select a valid student.", "error")
        return redirect(url_for("attendance"))
    with get_db() as db:
        student_rows = db.execute("SELECT id,roll_no,name FROM students ORDER BY roll_no").fetchall()
        records = db.execute("""SELECT a.*,s.name,s.roll_no FROM attendance a
                                JOIN students s ON s.id=a.student_id
                                ORDER BY attendance_date DESC,a.id DESC LIMIT 100""").fetchall()
    return render_template("attendance.html", students=student_rows, records=records,
                           today=date.today().isoformat())

@app.route("/marks", methods=["GET", "POST"])
def marks():
    if request.method == "POST":
        student_id = request.form.get("student_id")
        subject = request.form.get("subject","").strip()
        exam = request.form.get("exam","").strip()
        try:
            score = float(request.form.get("score",""))
            max_score = float(request.form.get("max_score",""))
            if not student_id or not subject or not exam or max_score <= 0 or score < 0 or score > max_score:
                raise ValueError
            with get_db() as db:
                db.execute("""INSERT INTO marks (student_id,subject,exam,score,max_score)
                              VALUES (?,?,?,?,?)
                              ON CONFLICT(student_id,subject,exam)
                              DO UPDATE SET score=excluded.score,max_score=excluded.max_score""",
                           (student_id, subject, exam, score, max_score))
            flash("Marks saved.", "success")
        except (ValueError, TypeError, sqlite3.IntegrityError):
            flash("Enter valid marks. Score must be between 0 and maximum marks.", "error")
        return redirect(url_for("marks"))
    with get_db() as db:
        student_rows = db.execute("SELECT id,roll_no,name FROM students ORDER BY roll_no").fetchall()
        records = db.execute("""SELECT m.*,s.name,s.roll_no,
                                ROUND(m.score*100.0/m.max_score,1) AS percentage
                                FROM marks m JOIN students s ON s.id=m.student_id
                                ORDER BY m.id DESC LIMIT 100""").fetchall()
    return render_template("marks.html", students=student_rows, records=records)

@app.route("/reports")
def reports():
    with get_db() as db:
        rows = db.execute("""
            SELECT s.id,s.roll_no,s.name,
              (SELECT COUNT(*) FROM attendance a WHERE a.student_id=s.id) AS total_classes,
              (SELECT COUNT(*) FROM attendance a WHERE a.student_id=s.id AND a.status='Present') AS present_classes,
              (SELECT ROUND(AVG(m.score*100.0/m.max_score),1) FROM marks m WHERE m.student_id=s.id) AS average_marks
            FROM students s ORDER BY s.roll_no
        """).fetchall()
    return render_template("reports.html", students=rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
