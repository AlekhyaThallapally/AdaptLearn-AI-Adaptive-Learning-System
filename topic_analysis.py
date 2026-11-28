
def analyze_topics(topic_scores):
    """
    Analyze each topic using scores between 0 and 100.
    """

    results = []

    for topic, score in topic_scores.items():

        if not 0 <= score <= 100:
            raise ValueError(
                f"Invalid score for {topic}. Use 0 to 100."
            )

        if score >= 85:
            level = "Excellent Mastery"
            recommendation = "Try advanced problems."

        elif score >= 70:
            level = "Good Understanding"
            recommendation = "Practice intermediate problems."

        elif score >= 50:
            level = "Developing"
            recommendation = "Revise concepts and solve examples."

        else:
            level = "Needs Support"
            recommendation = "Start with basic lessons and guided practice."

        results.append({
            "topic": topic,
            "score": score,
            "level": level,
            "knowledge_gap": score < 70,
            "recommendation": recommendation
        })

    results.sort(key=lambda item: item["score"])

    return results
