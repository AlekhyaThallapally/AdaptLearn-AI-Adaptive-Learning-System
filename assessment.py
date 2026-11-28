
from performance import analyze_student

def get_valid_score(label):
    while True:
        try:
            score = float(input(f"Enter {label} (0-100): "))

            if 0 <= score <= 100:
                return score

            print("Score must be between 0 and 100.")

        except ValueError:
            print("Please enter a valid number.")

print("\n===== STUDENT ASSESSMENT SYSTEM =====")

name = input("Enter student name: ")
subject = input("Enter subject: ")
topic = input("Enter topic: ")

print("\nEnter assessment scores")

data = {
    "assignment": get_valid_score("Assignment score"),
    "practical": get_valid_score("Practical score"),
    "project": get_valid_score("Project score"),
    "teacher": get_valid_score("Teacher evaluation"),
    "self_assessment": get_valid_score("Self assessment"),
    "previous": get_valid_score("Previous performance"),
    "current": get_valid_score("Current performance")
}

result = analyze_student(data)

print("\n===== KNOWLEDGE GAP REPORT =====")

print("Student:", name)
print("Subject:", subject)
print("Topic:", topic)

print("Mastery Score:", result["mastery"])
print("Performance:", result["level"])
print("Learning Progress:", result["progress"])

print("Recommendation:", result["recommendation"])