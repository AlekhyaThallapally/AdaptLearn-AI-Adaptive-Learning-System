
from performance import analyze_student

student = {
    "assignment": 85,
    "practical": 40,
    "project": 90,
    "teacher": 65,
    "self_assessment": 80,
    "previous": 60,
    "current": 75
}

result = analyze_student(student)

print("\n===== STUDENT PERFORMANCE REPORT =====")
print("Mastery Score:", result["mastery"])
print("Performance:", result["level"])
print("Learning Progress:", result["progress"])

print("\n===== KNOWLEDGE GAPS =====")

if result["gaps"]:
    for gap in result["gaps"]:
        print(
            gap["area"],
            "-",
            gap["score"],
            "-",
            gap["status"]
        )
else:
    print("No major knowledge gaps identified.")

print("\nRecommendation:", result["recommendation"])