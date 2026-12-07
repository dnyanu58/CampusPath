
def analyze_skill_gap(profile, career_goal):
    """
    Compare the student's current skills with the skills
    required for the selected career role.
    """

    role = (career_goal.get("target_role") or "").lower()

    # Required skill levels for different career roles
    role_requirements = {
        "python developer": {
            "python": "Advanced",
            "sql": "Intermediate",
            "aptitude": "Intermediate",
            "communication": "Intermediate"
        },
        "data analyst": {
            "python": "Intermediate",
            "sql": "Advanced",
            "aptitude": "Advanced",
            "communication": "Intermediate"
        },
        "data scientist": {
            "python": "Advanced",
            "sql": "Intermediate",
            "aptitude": "Advanced",
            "communication": "Intermediate"
        },
        "machine learning engineer": {
            "python": "Advanced",
            "sql": "Intermediate",
            "aptitude": "Advanced",
            "communication": "Intermediate"
        },
        "web developer": {
            "python": "Intermediate",
            "sql": "Intermediate",
            "aptitude": "Intermediate",
            "communication": "Intermediate"
        },
        "software developer": {
            "python": "Advanced",
            "sql": "Intermediate",
            "aptitude": "Advanced",
            "communication": "Intermediate"
        }
    }

    # Default requirements for other career roles
    default_requirements = {
        "python": "Intermediate",
        "sql": "Intermediate",
        "aptitude": "Intermediate",
        "communication": "Intermediate"
    }

    requirements = role_requirements.get(
        role, default_requirements
    )

    skill_fields = {
        "python": "python_level",
        "sql": "sql_level",
        "aptitude": "aptitude_level",
        "communication": "communication_level"
    }

    levels = {
        "beginner": 1,
        "intermediate": 2,
        "advanced": 3
    }

    results = []

    for skill, field in skill_fields.items():
        current_level = (
            profile.get(field) or "Beginner"
        ).strip().lower()

        required_level = requirements[skill].lower()

        current_score = levels.get(current_level, 1)
        required_score = levels.get(required_level, 2)

        if current_score >= required_score:
            status = "Sufficient"
        else:
            status = "Needs Improvement"

        results.append({
            "skill": skill.title(),
            "current_level": current_level.title(),
            "required_level": required_level.title(),
            "status": status
        })

    return results
