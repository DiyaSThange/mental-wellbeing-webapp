from flask import Flask, render_template, request, redirect, url_for, session
from models.sentiment import analyze_text
from logic.analysis import calculate_percentages, concern_level
import csv
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "dev_secret_key"

QUESTIONS = {
    "Mood": [
        "How often have you felt sad or down for most of the day?",
        "How often have you lost interest in activities you usually enjoy?",
        "How often have you felt hopeless about the future?"
    ],
    "Anxiety": [
        "How often have you felt nervous, anxious, or on edge?",
        "How often have you had racing thoughts or constant worrying?",
        "How often have you felt sudden fear or panic without a clear reason?"
    ],
    "Stress": [
        "How often have you felt that you had too many things to do?",
        "How often have you felt under pressure from studies/work/family?",
        "How often have you felt that you could not cope with everything?"
    ],
    "Sleep": [
        "How often have you had trouble falling or staying asleep?",
        "How often have you woken up feeling unrefreshed or tired?",
        "How often has poor sleep affected your daytime activities?"
    ],
    "Energy": [
        "How often have you felt low in energy or physically exhausted?",
        "How often have you struggled to start tasks because you felt too tired?",
        "How often have you felt physically slowed down?"
    ],
    "Social": [
        "How often have you avoided meeting people or social situations?",
        "How often have you felt lonely even when around others?",
        "How often have you felt you have no one to talk to about your feelings?"
    ]
}

OPTIONS = [
    ("Never", 0),
    ("Rarely", 1),
    ("Sometimes", 2),
    ("Often", 3),
    ("Almost always", 4)
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/consent")
def consent():
    return render_template("consent.html")

@app.route("/questionnaire", methods=["GET", "POST"])
def questionnaire():
    if request.method == "POST":
        answers = {}
        for category in QUESTIONS:
            answers[category] = []
            for i in range(len(QUESTIONS[category])):
                key = f"{category}_{i}"
                answers[category].append(int(request.form.get(key)))
        session["answers"] = answers
        return redirect(url_for("text_input"))

    return render_template(
        "questionnaire.html",
        questions=QUESTIONS,
        options=OPTIONS
    )

@app.route("/text-input", methods=["GET", "POST"])
def text_input():
    if request.method == "POST":
        text = request.form.get("emotion_text", "")
        label, confidence, difficulty = analyze_text(text)

        session["text_analysis"] = {
            "text": text,
            "label": label,
            "confidence": round(confidence * 100, 1),
            "difficulty": difficulty
        }
        return redirect(url_for("results"))

    return render_template("text_input.html")

@app.route("/results")
def results():
    answers = session.get("answers")
    text_data = session.get("text_analysis")

    if not answers or not text_data:
        return redirect(url_for("index"))

    percentages = calculate_percentages(answers)

    overall_rule = round(sum(percentages.values()) / len(percentages), 1)
    overall_hybrid = round(
        (sum(percentages.values()) + text_data["difficulty"]) /
        (len(percentages) + 1), 1
    )

    # ---------- SAVE TO CSV ----------
    csv_path = "data/results.csv"
    file_exists = os.path.isfile(csv_path)

    with open(csv_path, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "timestamp",
                "overall_rule",
                "overall_hybrid",
                "text_sentiment",
                "text_confidence"
            ])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            overall_rule,
            overall_hybrid,
            text_data["label"],
            text_data["confidence"]
        ])

    results_table = []
    for category, pct in percentages.items():
        results_table.append({
            "category": category,
            "percentage": pct,
            "level": concern_level(pct)
        })

    results_table.append({
        "category": "Text Mood",
        "percentage": text_data["difficulty"],
        "level": concern_level(text_data["difficulty"])
    })

    return render_template(
        "result.html",
        results=results_table,
        overall_rule=overall_rule,
        overall_hybrid=overall_hybrid,
        text_data=text_data
    )

@app.route("/history")
def history():
    records = []

    csv_path = "data/results.csv"
    if os.path.isfile(csv_path):
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(row)

    return render_template("history.html", records=records)

if __name__ == "__main__":
    app.run()
