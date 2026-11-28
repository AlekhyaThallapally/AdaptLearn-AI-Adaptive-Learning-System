
import os
import json
import uuid

from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template, request, session
from google import genai
from google.genai import types


# --------------------------------------------------
# APPLICATION SETUP
# --------------------------------------------------

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "adaptlearn-development-secret"
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "Gemini API key not found. Check your .env file."
    )

client = genai.Client(api_key=GEMINI_API_KEY)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

SUBJECTS = [
    "Mathematics",
    "Science",
    "English",
    "Computer Science",
    "General Knowledge"
]

TOPICS = [
    "Mixed topics",
    "Arithmetic",
    "Algebra",
    "Geometry",
    "Physics",
    "Chemistry",
    "Biology",
    "Grammar",
    "Programming"
]

DIFFICULTIES = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

active_quizzes = {}

HISTORY_FILE = Path(__file__).with_name("quiz_history.json")


# --------------------------------------------------
# QUIZ HISTORY: LOAD AND SAVE
# --------------------------------------------------

def load_quiz_history():
    if not HISTORY_FILE.exists():
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        app.logger.exception("Could not load quiz history.")
        return []


quiz_history = load_quiz_history()


def save_quiz_history():
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(quiz_history, file, indent=4)

    except OSError:
        app.logger.exception("Could not save quiz history.")


# --------------------------------------------------
# GENERATE QUESTIONS USING GEMINI
# --------------------------------------------------

def generate_questions(subject, topic, difficulty, count):

    prompt = f"""
Create exactly {count} original multiple-choice questions.

Subject: {subject}
Topic: {topic}
Difficulty: {difficulty}

Rules:
- Generate exactly four different options per question.
- Only one option must be correct.
- The answer must match one option exactly.
- Include a topic and a short explanation.
- Use clear language appropriate to the difficulty.
- For Mixed topics, cover different topics in the subject.
- Do not repeat questions within this quiz.

Return JSON in this format:

{{
    "questions": [
        {{
            "topic": "Arithmetic",
            "text": "What is 5 + 3?",
            "options": ["6", "7", "8", "9"],
            "answer": "8",
            "explanation": "Five plus three equals eight."
        }}
    ]
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.8
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    data = json.loads(response.text)
    questions = data.get("questions")

    if not isinstance(questions, list) or len(questions) != count:
        raise ValueError("Gemini returned an unexpected question list.")

    for index, question in enumerate(questions):

        if not isinstance(question, dict):
            raise ValueError("Invalid question format.")

        question_text = question.get("text")
        question_topic = question.get("topic")
        options = question.get("options")
        answer = question.get("answer")
        explanation = question.get("explanation")

        if (
            not isinstance(question_text, str)
            or not question_text.strip()
            or not isinstance(question_topic, str)
            or not question_topic.strip()
            or not isinstance(options, list)
            or len(options) != 4
            or not all(isinstance(option, str) for option in options)
            or len(set(options)) != 4
            or answer not in options
            or not isinstance(explanation, str)
        ):
            raise ValueError("Gemini returned an invalid question.")

        question["id"] = f"q{index + 1}"

    return questions


# --------------------------------------------------
# EVALUATE STUDENT ANSWERS
# --------------------------------------------------

def evaluate_answers(questions, submitted_answers):

    topic_scores = {}
    review = []

    for question in questions:

        topic = question["topic"]
        selected = submitted_answers.get(question["id"])
        is_correct = selected == question["answer"]

        if topic not in topic_scores:
            topic_scores[topic] = {
                "correct": 0,
                "total": 0
            }

        topic_scores[topic]["total"] += 1

        if is_correct:
            topic_scores[topic]["correct"] += 1

        review.append({
            "text": question["text"],
            "selected": selected or "Not answered",
            "answer": question["answer"],
            "explanation": question["explanation"],
            "correct": is_correct
        })

    results = []

    for topic, scores in topic_scores.items():

        percentage = round(
            scores["correct"] / scores["total"] * 100
        )

        if percentage < 40:
            status = "Needs improvement"
            recommendation = (
                "Revise the basics and practise easy questions."
            )

        elif percentage < 70:
            status = "Developing"
            recommendation = (
                "Review mistakes and practise more questions."
            )

        elif percentage < 100:
            status = "Almost mastered"
            recommendation = (
                "Practise more questions to confirm mastery."
            )

        else:
            status = "Strong performance"
            recommendation = (
                "Try more challenging questions."
            )

        results.append({
            "topic": topic,
            "score": percentage,
            "correct": scores["correct"],
            "total": scores["total"],
            "status": status,
            "recommendation": recommendation
        })

    return results, review


# --------------------------------------------------
# STUDENT DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    if not quiz_history:

        return render_template(
            "dashboard.html",
            has_real_data=False,
            overall_score=0,
            correct_answers=0,
            total_questions=0,
            strong_count=0,
            weak_count=0,
            topics=[],
            strengths=[],
            weak_topics=[],
            latest_results=[],
            learning_plan=[],
            score_improvement=0
        )

    topic_data = {}

    quiz_scores = []

    # Combine topic results from all completed quizzes

    for attempt in quiz_history:

        for result in attempt.get("results", []):

            topic = result["topic"]

            if topic not in topic_data:
                topic_data[topic] = {
                    "correct": 0,
                    "total": 0
                }

            topic_data[topic]["correct"] += result["correct"]
            topic_data[topic]["total"] += result["total"]

        attempt_total = sum(
            item["total"] for item in attempt.get("results", [])
        )

        attempt_correct = sum(
            item["correct"] for item in attempt.get("results", [])
        )

        attempt_score = round(
            attempt_correct / attempt_total * 100
        ) if attempt_total else 0

        quiz_scores.append(attempt_score)

    # Calculate topic-wise performance

    topics = []

    for topic, data in topic_data.items():

        score = round(
            data["correct"] / data["total"] * 100
        ) if data["total"] else 0

        if score < 40:
            status = "Needs improvement"

        elif score < 70:
            status = "Developing"

        elif score < 100:
            status = "Almost mastered"

        else:
            status = "Strong performance"

        topics.append({
            "topic": topic,
            "score": score,
            "correct": data["correct"],
            "total": data["total"],
            "status": status
        })

    topics.sort(key=lambda item: item["score"])

    # Overall performance

    correct_answers = sum(
        item["correct"] for item in topics
    )

    total_questions = sum(
        item["total"] for item in topics
    )

    overall_score = round(
        correct_answers / total_questions * 100
    ) if total_questions else 0

    # Strengths and knowledge gaps

    strengths = [
        item["topic"]
        for item in topics
        if item["score"] >= 70
    ]

    weak_topics = [
        item["topic"]
        for item in topics
        if item["score"] < 70
    ]

    # Improvement between first and latest quiz

    first_score = quiz_scores[0] if quiz_scores else 0
    latest_score = quiz_scores[-1] if quiz_scores else 0

    score_improvement = latest_score - first_score

    # Personalized learning plan

    learning_plan = []

    for item in topics:

        if item["score"] < 40:

            action = (
                "Revise basic concepts and solve easy examples."
            )
            priority = "High"

        elif item["score"] < 70:

            action = (
                "Review mistakes and practise intermediate questions."
            )
            priority = "Medium"

        else:

            action = (
                "Try advanced questions to strengthen mastery."
            )
            priority = "Low"

        learning_plan.append({
            "topic": item["topic"],
            "score": item["score"],
            "action": action,
            "priority": priority
        })

    # Highest-priority topics first

    learning_plan.sort(
        key=lambda item: item["score"]
    )

    return render_template(
        "dashboard.html",
        has_real_data=True,
        overall_score=overall_score,
        correct_answers=correct_answers,
        total_questions=total_questions,
        strong_count=len(strengths),
        weak_count=len(weak_topics),
        topics=topics,
        strengths=strengths,
        weak_topics=weak_topics,
        latest_results=quiz_history[-5:],
        learning_plan=learning_plan,
        score_improvement=score_improvement
    )


# --------------------------------------------------
# QUIZ PAGE
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def quiz():

    if request.method == "GET":

        old_id = session.pop("quiz_id", None)

        if old_id:
            active_quizzes.pop(old_id, None)

        session.pop("quiz_subject", None)
        session.pop("quiz_topic", None)
        session.pop("quiz_difficulty", None)

        return render_template(
            "quiz.html",
            questions=None,
            subjects=SUBJECTS,
            topics=TOPICS,
            difficulties=DIFFICULTIES
        )

    action = request.form.get("action")

    # START QUIZ

    
    if action == "start":

        subject = request.form.get("subject", "")
        topic = request.form.get("topic", "")
        difficulty = request.form.get("difficulty", "")

        try:
            count = int(request.form.get("count", "5"))
        except ValueError:
            return "Please choose 5 or 10 questions.", 400

        if (
            subject not in SUBJECTS
            or not topic.strip()
            or difficulty not in DIFFICULTIES
            or count not in [5, 10]
        ):
            return "Please select valid quiz options.", 400

        # ------------------------------------------
        # ADAPTIVE DIFFICULTY
        # ------------------------------------------

        difficulty_order = [
            "Beginner",
            "Intermediate",
            "Advanced"
        ]

        previous_attempt = None

        # Find the latest matching quiz attempt
        for attempt in reversed(quiz_history):

            if (
                attempt.get("subject") == subject
                and attempt.get("topic") == topic
            ):
                previous_attempt = attempt
                break

        if previous_attempt:

            previous_results = previous_attempt.get("results", [])

            total_correct = sum(
                item["correct"] for item in previous_results
            )

            total_questions = sum(
                item["total"] for item in previous_results
            )

            previous_score = (
                total_correct / total_questions * 100
                if total_questions else 0
            )

            current_index = difficulty_order.index(difficulty)

            if previous_score >= 80:
                current_index = min(
                    current_index + 1,
                    len(difficulty_order) - 1
                )

            elif previous_score < 50:
                current_index = max(current_index - 1, 0)

            difficulty = difficulty_order[current_index]

        # ------------------------------------------
        # GENERATE ADAPTIVE QUIZ
        # ------------------------------------------

        try:

            questions = generate_questions(
                subject,
                topic,
                difficulty,
                count
            )

            quiz_id = str(uuid.uuid4())

            active_quizzes[quiz_id] = questions

            session["quiz_id"] = quiz_id
            session["quiz_subject"] = subject
            session["quiz_topic"] = topic
            session["quiz_difficulty"] = difficulty

            return render_template(
                "quiz.html",
                questions=questions,
                subjects=SUBJECTS,
                topics=TOPICS,
                difficulties=DIFFICULTIES,
                subject=subject,
                topic=topic,
                difficulty=difficulty
            )

        except Exception as e:
            print("GEMINI ERROR:", repr(e), flush=True)

            app.logger.exception(
                "Gemini quiz generation failed."
            )

            return (
                "Quiz generation failed. Check the VS Code terminal. "
                "Verify your Gemini API key, quota, model access "
                "and internet connection.",
                500
            )


    # SUBMIT QUIZ

    if action == "submit":

        quiz_id = session.get("quiz_id")

        questions = active_quizzes.get(quiz_id)

        if not questions:
            return (
                "Your quiz expired. Please generate a new one.",
                400
            )

        results, review = evaluate_answers(
            questions,
            request.form
        )

        # Save completed quiz

        quiz_history.append({
            "subject": session.get("quiz_subject", "Unknown"),
            "topic": session.get("quiz_topic", "Unknown"),
            "difficulty": session.get(
                "quiz_difficulty", "Beginner"
            ),
            "date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "results": results,
            "review": review
        })

        # Save history permanently

        save_quiz_history()

        # Clear active quiz

        active_quizzes.pop(quiz_id, None)

        session.pop("quiz_id", None)
        session.pop("quiz_subject", None)
        session.pop("quiz_topic", None)
        session.pop("quiz_difficulty", None)

        return render_template(
            "result.html",
            results=results,
            review=review
        )

    return "Invalid request.", 400


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
