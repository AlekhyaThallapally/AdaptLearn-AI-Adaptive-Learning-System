
def calculate_mastery(
    assignment,
    practical,
    project,
    teacher,
    self_assessment
):
    mastery = (
        assignment * 0.30 +
        practical * 0.30 +
        project * 0.20 +
        teacher * 0.10 +
        self_assessment * 0.10
    )
    return round(mastery, 2)

def classify_performance(mastery):
    if mastery >= 85:
        return "Excellent Mastery"
    elif mastery >= 70:
        return "Good Understanding"
    elif mastery >= 50:
        return "Developing"
    else:
        return "Needs Support"

def calculate_progress(previous, current):
    return round(current - previous, 2)

def identify_knowledge_gaps(data):
    gaps = []

    assessment_areas = {
        "Assignment": data["assignment"],
        "Practical Skills": data["practical"],
        "Project Work": data["project"],
        "Teacher Evaluation": data["teacher"],
        "Self Assessment": data["self_assessment"]
    }

    for area, score in assessment_areas.items():
        if score < 50:
            gaps.append({
                "area": area,
                "score": score,
                "status": "Needs Improvement"
            })
        elif score < 70:
            gaps.append({
                "area": area,
                "score": score,
                "status": "Developing"
            })

    return gaps

def analyze_student(data):
    mastery = calculate_mastery(
        data["assignment"],
        data["practical"],
        data["project"],
        data["teacher"],
        data["self_assessment"]
    )

    level = classify_performance(mastery)

    progress = calculate_progress(
        data["previous"],
        data["current"]
    )

    gaps = identify_knowledge_gaps(data)

    if not gaps:
        recommendation = "Continue learning and try advanced challenges."
    else:
        recommendation = "Focus on improving: " + ", ".join(
            gap["area"] for gap in gaps
        )

    return {
        "mastery": mastery,
        "level": level,
        "progress": progress,
        "gaps": gaps,
        "recommendation": recommendation
    }