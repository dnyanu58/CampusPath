
from skill_analyzer import analyze_skill_gap


def generate_roadmap(profile, career_goal):

    role = (career_goal.get("target_role") or "").strip().lower()

    # Analyze the student's current skill gaps
    skill_results = analyze_skill_gap(profile, career_goal)

    weak_skills = {
        item["skill"].lower()
        for item in skill_results
        if item["status"] == "Needs Improvement"
    }

    skill_fields = {
        "python": "python_level",
        "sql": "sql_level",
        "aptitude": "aptitude_level",
        "communication": "communication_level"
    }

    # Career-specific learning roadmaps
    roadmaps = {

        "python developer": [
            ("Python Basics", "Learn variables, data types, loops and conditions.", ["python"]),
            ("Python Advanced", "Learn functions, OOP, modules and exception handling.", ["python"]),
            ("SQL and Database", "Learn SQL queries and database concepts.", ["sql"]),
            ("Flask Development", "Build web applications using Flask.", ["python"]),
            ("Projects", "Create Python projects for your portfolio.", ["python", "sql"]),
            ("Interview Preparation", "Practice coding and interview questions.", ["aptitude", "communication"])
        ],

        "data analyst": [
            ("Excel", "Learn formulas, charts and data cleaning.", ["aptitude"]),
            ("SQL", "Learn queries, joins and database operations.", ["sql"]),
            ("Python", "Learn Python for data analysis.", ["python"]),
            ("Pandas and NumPy", "Practice data manipulation and analysis.", ["python"]),
            ("Data Visualization", "Learn Power BI or Tableau.", ["aptitude"]),
            ("Projects", "Create data analysis projects.", ["python", "sql"])
        ],

        "data scientist": [
            ("Python Programming", "Learn Python fundamentals and OOP.", ["python"]),
            ("Mathematics", "Study statistics, probability and linear algebra.", ["aptitude"]),
            ("Data Analysis", "Learn NumPy, Pandas and data visualization.", ["python"]),
            ("Machine Learning", "Learn regression, classification and clustering.", ["python", "aptitude"]),
            ("Model Evaluation", "Practice evaluating machine learning models.", ["aptitude"]),
            ("Projects", "Build end-to-end data science projects.", ["python", "sql"])
        ],

        "machine learning engineer": [
            ("Python Programming", "Learn Python fundamentals and advanced concepts.", ["python"]),
            ("Mathematics", "Study statistics, probability and linear algebra.", ["aptitude"]),
            ("Data Processing", "Learn NumPy, Pandas and data preprocessing.", ["python"]),
            ("Machine Learning", "Learn supervised and unsupervised learning.", ["python", "aptitude"]),
            ("Deep Learning", "Understand neural networks and deep learning basics.", ["python"]),
            ("Projects", "Build and document machine learning projects.", ["python", "sql"])
        ],

        "web developer": [
            ("HTML", "Learn webpage structure and elements.", []),
            ("CSS", "Learn styling, layouts and responsive design.", []),
            ("JavaScript", "Learn programming and DOM manipulation.", []),
            ("Python and Flask", "Build backend applications using Flask.", ["python"]),
            ("Database", "Learn SQL and database integration.", ["sql"]),
            ("Projects", "Build web development projects.", ["python", "sql"])
        ],

        "software developer": [
            ("Programming Fundamentals", "Learn Python or Java fundamentals.", ["python"]),
            ("Object-Oriented Programming", "Learn classes, objects and inheritance.", ["python"]),
            ("Data Structures", "Study arrays, stacks, queues and linked lists.", ["python", "aptitude"]),
            ("Database", "Learn SQL and database management.", ["sql"]),
            ("Software Development", "Understand testing and debugging.", ["python"]),
            ("Projects", "Build software development projects.", ["python", "sql"])
        ]
    }

    default_roadmap = [
        ("Programming Fundamentals", "Learn basic programming concepts.", ["python"]),
        ("Python", "Learn Python programming.", ["python"]),
        ("SQL", "Learn database concepts and SQL queries.", ["sql"]),
        ("Data Structures", "Understand basic data structures.", ["python", "aptitude"]),
        ("Communication Skills", "Practice professional communication.", ["communication"]),
        ("Projects", "Build projects related to your career goal.", ["python", "sql"])
    ]

    selected_roadmap = roadmaps.get(role, default_roadmap)

    roadmap_items = []

    for index, item in enumerate(selected_roadmap, start=1):

        topic, description, related_skills = item

        # Find which related skills need improvement
        topic_gaps = [
            skill for skill in related_skills
            if skill in weak_skills
        ]

        if topic_gaps:
            priority = "High"

            for skill in topic_gaps:
                field = skill_fields[skill]
                current_level = profile.get(field) or "Beginner"

                description += (
                    f" Focus on improving your {skill.title()} "
                    f"skills (current level: {current_level})."
                )
        else:
            priority = "Medium"

        roadmap_items.append({
            "topic": topic,
            "description": description,
            "week_number": index,
            "priority": priority,
            "status": "Pending"
        })

    return roadmap_items
