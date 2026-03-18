from flask import Flask, render_template, request
import sqlite3

from model import analyze_performance
from gemini_ai import generate_questions
from azure_tts import speak_text

app = Flask(__name__)

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("login.html")


# ---------------- QUIZ ----------------
@app.route('/quiz')
def quiz():

    name = request.args.get("name")
    subject = request.args.get("subject")
    topic = request.args.get("topic")

    # fallback topic
    if not topic:
        topic = "basic"

    questions = generate_questions(subject, topic)

    return render_template("quiz.html",
                           name=name,
                           subject=subject,
                           questions=questions)


# ---------------- RECOMMENDATION FUNCTION ----------------
def recommend_subject(subject, level):

    if level != "Weak":
        return "Keep practicing. You're doing well!"

    if subject.lower() == "math":
        return "Revise basics, formulas and practice more problems."

    elif subject.lower() == "science":
        return "Focus on concepts, diagrams and experiments."

    elif subject.lower() == "english":
        return "Improve grammar, vocabulary and reading comprehension."

    else:
        return "Revise fundamentals and practice regularly."


# ---------------- RESULT ----------------
@app.route('/result', methods=["POST"])
def result():

    name = request.form.get("name")
    subject = request.form.get("subject")

    # regenerate same questions safely
    questions = generate_questions(subject, "basic")

    score = 0

    for i, q in enumerate(questions):
        if request.form.get(f"q{i}") == q["answer"]:
            score += 1

    total = len(questions)

    # ANALYSIS
    level, suggestion, accuracy = analyze_performance(score, total)

    # ✅ RECOMMENDATION
    recommendation = recommend_subject(subject, level)

    # AZURE (safe simulation)
    speak_text(f"{name}, your score is {score} out of {total}. Level is {level}")

    # DATABASE SAVE
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        subject TEXT,
        score INTEGER,
        level TEXT
    )
    """)

    cursor.execute(
        "INSERT INTO students(name,subject,score,level) VALUES(?,?,?,?)",
        (name, subject, score, level)
    )

    conn.commit()
    conn.close()
    recommendation = recommend_subject(subject, level)

    return render_template(
        "result.html",
        name=name,
        subject=subject,
        score=score,
        total=total,
        level=level,
        suggestion=suggestion,
        recommendation=recommendation   # ✅ IMPORTANT
    )


# ---------------- STUDENT DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    name = request.args.get("name")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT subject, score, level FROM students WHERE name=?",
        (name,)
    )

    data = cursor.fetchall()

    conn.close()

    return render_template("dashboard.html", name=name, data=data)


# ---------------- TEACHER DASHBOARD ----------------
@app.route('/teacher')
def teacher():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name,subject,score,level FROM students")
    data = cursor.fetchall()

    conn.close()

    return render_template("teacher.html", data=data)


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)