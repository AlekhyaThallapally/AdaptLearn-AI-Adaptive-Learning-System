
from topic_analysis import analyze_topics

student_name = "Alex"
subject = "Mathematics"

topic_scores = {
    "Linear Equations": 90,
    "Quadratic Equations": 35,
    "Factorisation": 55,
    "Polynomials": 80,
    "Algebraic Expressions": 45
}

results = analyze_topics(topic_scores)

print("\n===== TOPIC-WISE KNOWLEDGE GAP REPORT =====")
print("Student:", student_name)
print("Subject:", subject)

for result in results:
    print("\nTopic:", result["topic"])
    print("Score:", result["score"])
    print("Performance:", result["level"])
    print("Knowledge Gap:", result["knowledge_gap"])
    print("Recommendation:", result["recommendation"])

print("\n===== PRIORITY LEARNING TOPICS =====")

gaps = [result for result in results if result["knowledge_gap"]]

if gaps:
    for gap in gaps:
        print(f"{gap['topic']} - {gap['score']}%")
else:
    print("No topics below the support threshold.")
