
from performance import analyze_student
from topic_analysis import analyze_topics

print("\n===== ADAPTIVE LEARNING SYSTEM =====")

# Student details
name = input("Enter student name: ")
subject = input("Enter subject: ")

# Overall assessment scores
print("\n===== OVERALL ASSESSMENT =====")

def get_score(label):
    while True:
        try:
            score = float(input(f"Enter {label} (0-100): "))
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Enter a valid number.")

assessment_data = {
    "assignment": get_score("Assignment"),
    "practical": get_score("Practical"),
    "project": get_score("Project"),
    "teacher": get_score("Teacher evaluation"),
    "self_assessment": get_score("Self assessment"),
    "previous": get_score("Previous performance"),
    "current": get_score("Current performance")
}

# Overall analysis
performance_result = analyze_student(assessment_data)

# Topic-wise scores
print("\n===== TOPIC-WISE ASSESSMENT =====")

topic_scores = {}

while True:
    topic = input("Enter topic name (or type 'done' to finish): ")

    if topic.strip().lower() == "done":
        if topic_scores:
            break
        print("Please enter at least one topic.")
        continue

    if not topic.strip():
        print("Topic name cannot be empty.")
        continue

    if topic in topic_scores:
        print("This topic is already entered.")
        continue

    topic_scores[topic] = get_score(f"{topic} score")

# Topic analysis
topic_results = analyze_topics(topic_scores)

# Combined report
print("\n========== STUDENT ANALYSIS REPORT ==========")

print("Student:", name)
print("Subject:", subject)

print("\n--- Overall Performance ---")
print("Mastery Score:", performance_result["mastery"])
print("Performance:", performance_result["level"])
print("Learning Progress:", performance_result["progress"])

print("\n--- Assessment Knowledge Gaps ---")

if performance_result["gaps"]:
    for gap in performance_result["gaps"]:
        print(
            gap["area"],
            "-",
            gap["score"],
            "-",
            gap["status"]
        )
else:
    print("No assessment areas need support.")

print("\n--- Topic-wise Analysis ---")

for result in topic_results:
    print(
        result["topic"],
        "-",
        result["score"],
        "-",
        result["level"]
    )

print("\n--- Priority Learning Topics ---")

priority_topics = [
    result for result in topic_results
    if result["knowledge_gap"]
]

if priority_topics:
    for topic in priority_topics:
        print(
            topic["topic"],
            "-",
            topic["recommendation"]
        )
else:
    print("No topics below the support threshold.")

print("\n=============================================")
