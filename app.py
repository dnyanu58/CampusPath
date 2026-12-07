import os
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import create_database, get_connection
from skill_analyzer import analyze_skill_gap
from roadmap import generate_roadmap

# ==========================================
# FLASK APPLICATION CONFIGURATION
# ==========================================

import os

app = Flask(__name__)

app.secret_key = os.environ.get("CAMPUSPATH_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("CAMPUSPATH_SECRET_KEY environment variable is not set.")


# ==========================================
# DATABASE HELPER
# ==========================================

def get_db():
    return get_connection()


# ==========================================
# LOGIN AND ROLE DECORATORS
# ==========================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


def student_required(function):

    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):

        if session.get("role") != "student":
            abort(403)

        return function(*args, **kwargs)

    return wrapper


def admin_required(function):

    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):

        if session.get("role") != "admin":
            abort(403)

        return function(*args, **kwargs)

    return wrapper


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    if session.get("role") == "student":
        return redirect(url_for("student_dashboard"))

    session.clear()

    return redirect(url_for("login"))


# ==========================================
# STUDENT REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)

        connection = get_db()

        try:

            connection.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (name, email, password_hash, "student")
            )

            connection.commit()

            flash("Registration successful! Please login.", "success")

            return redirect(url_for("login"))

        except Exception:
            connection.rollback()

            flash(
                "This email may already be registered. Please try another.",
                "danger"
            )

        finally:
            connection.close()

    return render_template("auth/register.html")


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db()

        try:

            user = connection.execute(
                """
                SELECT * FROM users
                WHERE email = ?
                """,
                (email,)
            ).fetchone()

        finally:
            connection.close()

        if user and check_password_hash(
            user["password_hash"], password
        ):

            session.clear()

            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["email"] = user["email"]
            session["role"] = user["role"]

            flash("Login successful!", "success")

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("student_dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html")


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("login"))


# ==========================================
# STUDENT DASHBOARD
# ==========================================

@app.route("/student/dashboard")
@student_required
def student_dashboard():

    connection = get_db()

    try:

        profile = connection.execute(
            """
            SELECT * FROM student_profiles
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()

        goal = connection.execute(
            """
            SELECT * FROM career_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
            LIMIT 1
            """,
            (session["user_id"],)
        ).fetchone()

        total_tasks = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM roadmap_items
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()["total"]

        completed_tasks = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM roadmap_items
            WHERE user_id = ? AND status = 'Completed'
            """,
            (session["user_id"],)
        ).fetchone()["total"]

        total_tests = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM test_attempts
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()["total"]

    finally:
        connection.close()

    return render_template(
        "student/dashboard.html",
        profile=profile,
        goal=goal,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        total_tests=total_tests
    )


# ==========================================
# STUDENT PROFILE
# ==========================================

@app.route("/student/profile", methods=["GET", "POST"])
@student_required
def student_profile():

    connection = get_db()

    if request.method == "POST":

        course = request.form.get("course", "").strip()
        specialization = request.form.get("specialization", "").strip()
        passing_year = request.form.get("passing_year")
        college_name = request.form.get("college_name", "").strip()

        python_level = request.form.get("python_level", "Beginner")
        sql_level = request.form.get("sql_level", "Beginner")
        aptitude_level = request.form.get("aptitude_level", "Beginner")
        communication_level = request.form.get(
            "communication_level", "Beginner"
        )

        try:

            if passing_year:
                passing_year = int(passing_year)
            else:
                passing_year = None

            connection.execute(
                """
                INSERT INTO student_profiles
                (
                    user_id,
                    course,
                    specialization,
                    passing_year,
                    college_name,
                    python_level,
                    sql_level,
                    aptitude_level,
                    communication_level
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(user_id) DO UPDATE SET

                    course = excluded.course,
                    specialization = excluded.specialization,
                    passing_year = excluded.passing_year,
                    college_name = excluded.college_name,
                    python_level = excluded.python_level,
                    sql_level = excluded.sql_level,
                    aptitude_level = excluded.aptitude_level,
                    communication_level = excluded.communication_level
                """,
                (
                    session["user_id"],
                    course,
                    specialization,
                    passing_year,
                    college_name,
                    python_level,
                    sql_level,
                    aptitude_level,
                    communication_level
                )
            )

            connection.commit()

            flash("Student profile saved successfully!", "success")

            return redirect(url_for("student_dashboard"))

        except (ValueError, Exception) as error:

            connection.rollback()
            flash("Unable to save profile: " + str(error), "danger")

    try:

        profile = connection.execute(
            """
            SELECT * FROM student_profiles
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()

    finally:
        connection.close()

    return render_template(
        "student/profile.html",
        profile=profile
    )


# ==========================================
# STUDENT CAREER GOAL
# ==========================================

@app.route("/student/career-goal", methods=["GET", "POST"])
@student_required
def student_career_goal():

    connection = get_db()

    if request.method == "POST":

        target_role = request.form.get("target_role", "").strip()
        target_company = request.form.get("target_company", "").strip()
        preferred_domain = request.form.get("preferred_domain", "").strip()
        goal_description = request.form.get("goal_description", "").strip()

        if not target_role:
            flash("Please select your target job role.", "danger")
        else:

            try:

                connection.execute(
                    """
                    INSERT INTO career_goals
                    (
                        user_id,
                        target_role,
                        target_company,
                        preferred_domain,
                        goal_description
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        session["user_id"],
                        target_role,
                        target_company,
                        preferred_domain,
                        goal_description
                    )
                )

                connection.commit()

                flash("Career goal saved successfully!", "success")

                return redirect(url_for("student_dashboard"))

            except Exception as error:

                connection.rollback()
                flash("Unable to save career goal: " + str(error), "danger")

    try:

        goal = connection.execute(
            """
            SELECT * FROM career_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
            LIMIT 1
            """,
            (session["user_id"],)
        ).fetchone()

    finally:
        connection.close()

    return render_template(
        "student/career_goal.html",
        goal=goal
    )


# ==========================================
# STUDENT SKILL ANALYSIS
# ==========================================

@app.route("/student/skill-analysis")
@student_required
def student_skill_analysis():

    connection = get_db()

    try:

        profile_row = connection.execute(
            """
            SELECT * FROM student_profiles
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()

        goal_row = connection.execute(
            """
            SELECT * FROM career_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
            LIMIT 1
            """,
            (session["user_id"],)
        ).fetchone()

    finally:
        connection.close()

    if not profile_row:
        flash("Please complete your student profile first.", "warning")
        return redirect(url_for("student_profile"))

    if not goal_row:
        flash("Please select your career goal first.", "warning")
        return redirect(url_for("student_career_goal"))

    profile = dict(profile_row)
    career_goal = dict(goal_row)

    results = analyze_skill_gap(profile, career_goal)

    return render_template(
        "student/skill_analysis.html",
        results=results
    )


# ==========================================
# AUTOMATIC CAREER ROADMAP
# ==========================================


@app.route("/student/roadmap")
@student_required
def student_roadmap():

    connection = get_db()

    try:
        user_id = session["user_id"]

        profile_row = connection.execute(
            """
            SELECT * FROM student_profiles
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        goal_row = connection.execute(
            """
            SELECT * FROM career_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
            LIMIT 1
            """,
            (user_id,)
        ).fetchone()

        if not profile_row or not goal_row:
            flash(
                "Complete your profile and career goal first.",
                "warning"
            )
            return redirect(url_for("student_dashboard"))

        profile = dict(profile_row)
        career_goal = dict(goal_row)

        # Get the latest existing roadmap
        existing_items = connection.execute(
            """
            SELECT * FROM roadmap_items
            WHERE user_id = ?
            ORDER BY week_number, roadmap_id
            """,
            (user_id,)
        ).fetchall()

        # Generate the latest personalized roadmap
        generated_roadmap = generate_roadmap(
            profile,
            career_goal
        )

        # Preserve completed and in-progress tasks
        preserved_items = [
            dict(item)
            for item in existing_items
            if item["status"] in ("Completed", "In Progress")
        ]

        preserved_topics = {
            item["topic"].strip().lower()
            for item in preserved_items
        }

        # Remove only old pending tasks
        connection.execute(
            """
            DELETE FROM roadmap_items
            WHERE user_id = ?
            AND status = 'Pending'
            """,
            (user_id,)
        )

        # Insert newly generated tasks not already preserved
        for item in generated_roadmap:

            if item["topic"].strip().lower() in preserved_topics:
                continue

            connection.execute(
                """
                INSERT INTO roadmap_items
                (
                    user_id,
                    topic,
                    description,
                    week_number,
                    priority,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    item["topic"],
                    item["description"],
                    item["week_number"],
                    item["priority"],
                    "Pending"
                )
            )

        connection.commit()

        # Fetch the updated roadmap
        roadmap = connection.execute(
            """
            SELECT * FROM roadmap_items
            WHERE user_id = ?
            ORDER BY week_number, roadmap_id
            """,
            (user_id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "student/roadmap.html",
        roadmap=roadmap
    )




# ==========================================
# UPDATE ROADMAP TASK STATUS
# ==========================================

@app.route(
    "/student/roadmap/update/<int:roadmap_id>",
    methods=["POST"]
)
@student_required
def update_roadmap(roadmap_id):

    status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Completed"
    ]

    if status not in allowed_statuses:
        abort(400)

    connection = get_db()

    try:
        connection.execute(
            """
            UPDATE roadmap_items
            SET status = ?
            WHERE roadmap_id = ? AND user_id = ?
            """,
            (
                status,
                roadmap_id,
                session["user_id"]
            )
        )

        connection.commit()

    finally:
        connection.close()

    flash("Roadmap progress updated!", "success")

    return redirect(url_for("student_roadmap"))



# ==========================================
# STUDENT NOTES
# ==========================================


# ==========================================
# STUDENT NOTES WITH AUTOMATIC RECOMMENDATIONS
# ==========================================

@app.route("/student/notes")
@student_required
def student_notes():

    connection = get_db()

    try:
        user_id = session["user_id"]

        # Get student profile
        profile_row = connection.execute(
            """
            SELECT * FROM student_profiles
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        # Get student's latest career goal
        goal_row = connection.execute(
            """
            SELECT * FROM career_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
            LIMIT 1
            """,
            (user_id,)
        ).fetchone()

        # Get all available notes
        all_notes = connection.execute(
            """
            SELECT * FROM notes
            ORDER BY created_at DESC
            """
        ).fetchall()

        recommended_notes = []
        other_notes = []

        # Automatically identify weak skills
        if profile_row and goal_row:

            profile = dict(profile_row)
            career_goal = dict(goal_row)

            skill_results = analyze_skill_gap(
                profile,
                career_goal
            )

            weak_skills = {
                item["skill"].lower()
                for item in skill_results
                if item["status"] == "Needs Improvement"
            }

            # Match note categories with weak skills
            for note in all_notes:

                category = (
                    note["category"] or ""
                ).strip().lower()

                if any(
                    skill in category
                    or category in skill
                    for skill in weak_skills
                ):
                    recommended_notes.append(note)
                else:
                    other_notes.append(note)

        else:
            other_notes = list(all_notes)

    finally:
        connection.close()

    return render_template(
        "student/notes.html",
        notes=other_notes,
        recommended_notes=recommended_notes
    )



# ==========================================
# STUDENT TEST LIST
# ==========================================


# ==========================================
# STUDENT TESTS WITH AUTOMATIC RECOMMENDATIONS
# ==========================================

@app.route("/student/tests")
@student_required
def student_tests():

    connection = get_db()

    try:
        user_id = session["user_id"]

        profile_row = connection.execute(
            """
            SELECT * FROM student_profiles
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        goal_row = connection.execute(
            """
            SELECT * FROM career_goals
            WHERE user_id = ?
            ORDER BY goal_id DESC
            LIMIT 1
            """,
            (user_id,)
        ).fetchone()

        all_tests = connection.execute(
            """
            SELECT * FROM tests
            ORDER BY test_id DESC
            """
        ).fetchall()

        recommended_tests = []
        other_tests = []

        if profile_row and goal_row:

            profile = dict(profile_row)
            career_goal = dict(goal_row)

            skill_results = analyze_skill_gap(
                profile,
                career_goal
            )

            weak_skills = {
                item["skill"].strip().lower()
                for item in skill_results
                if item["status"] == "Needs Improvement"
            }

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

            for test in all_tests:

                category = (
                    test["category"] or ""
                ).strip().lower()

                difficulty = (
                    test["difficulty"] or "Beginner"
                ).strip().lower()

                if category not in skill_fields:
                    other_tests.append(test)
                    continue

                student_skill = (
                    profile.get(skill_fields[category])
                    or "Beginner"
                ).strip().lower()

                student_level = levels.get(student_skill, 1)
                test_level = levels.get(difficulty, 1)

                skill_is_weak = category in weak_skills

                difficulty_is_suitable = (
                    test_level <= student_level
                )

                if skill_is_weak and difficulty_is_suitable:
                    recommended_tests.append(test)
                else:
                    other_tests.append(test)

        else:
            other_tests = list(all_tests)

    finally:
        connection.close()

    return render_template(
        "student/tests.html",
        tests=other_tests,
        recommended_tests=recommended_tests
    )




# ==========================================
# STUDENT - TAKE ONLINE TEST
# ==========================================

@app.route(
    "/student/test/<int:test_id>",
    methods=["GET", "POST"]
)
@student_required
def take_test(test_id):

    connection = get_db()

    try:

        test = connection.execute(
            """
            SELECT * FROM tests
            WHERE test_id = ?
            """,
            (test_id,)
        ).fetchone()

        if not test:
            abort(404)

        questions = connection.execute(
            """
            SELECT * FROM questions
            WHERE test_id = ?
            ORDER BY question_id
            """,
            (test_id,)
        ).fetchall()

        if request.method == "POST":

            if not questions:
                flash("This test has no questions yet.", "warning")
                return redirect(
                    url_for("student_tests")
                )

            obtained_marks = 0
            total_marks = len(questions)

            for question in questions:

                question_id = str(question["question_id"])

                selected_answer = request.form.get(
                    question_id, ""
                ).strip().upper()

                correct_answer = (
                    question["correct_answer"] or ""
                ).strip().upper()

                if selected_answer == correct_answer:
                    obtained_marks += 1

            connection.execute(
                """
                INSERT INTO test_attempts
                (
                    user_id,
                    test_id,
                    obtained_marks,
                    total_marks
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    test_id,
                    obtained_marks,
                    total_marks
                )
            )

            connection.commit()

            flash(
                f"Test submitted successfully! "
                f"Your score is {obtained_marks}/{total_marks}.",
                "success"
            )

            return redirect(
                url_for("student_progress")
            )

        return render_template(
            "student/take_test.html",
            test=test,
            questions=questions
        )

    finally:
        connection.close()


# ==========================================
# STUDENT PROGRESS REPORT
# ==========================================

@app.route("/student/progress")
@student_required
def student_progress():

    connection = get_db()

    try:

        total_tasks = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM roadmap_items
            WHERE user_id = ?
            """,
            (session["user_id"],)
        ).fetchone()["total"]

        completed_tasks = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM roadmap_items
            WHERE user_id = ?
            AND status = 'Completed'
            """,
            (session["user_id"],)
        ).fetchone()["total"]

        if total_tasks > 0:
            completion_percentage = round(
                (completed_tasks / total_tasks) * 100
            )
        else:
            completion_percentage = 0

        attempts = connection.execute(
            """
            SELECT
                test_attempts.*,
                tests.title,
                tests.category
            FROM test_attempts
            JOIN tests
            ON test_attempts.test_id = tests.test_id
            WHERE test_attempts.user_id = ?
            ORDER BY test_attempts.attempted_at DESC
            """,
            (session["user_id"],)
        ).fetchall()

        total_obtained = sum(
            attempt["obtained_marks"] or 0
            for attempt in attempts
        )

        total_possible = sum(
            attempt["total_marks"] or 0
            for attempt in attempts
        )

        if total_possible > 0:
            average_score = round(
                (total_obtained / total_possible) * 100
            )
        else:
            average_score = 0

        # Category-wise performance
        category_scores = {}

        for attempt in attempts:
            category = (attempt["category"] or "Other").strip()

            if category not in category_scores:
                category_scores[category] = {
                    "obtained": 0,
                    "total": 0
                }

            category_scores[category]["obtained"] += (
                attempt["obtained_marks"] or 0
            )

            category_scores[category]["total"] += (
                attempt["total_marks"] or 0
            )

        category_performance = []

        for category, scores in category_scores.items():
            percentage = 0

            if scores["total"] > 0:
                percentage = round(
                    (scores["obtained"] / scores["total"]) * 100
                )

            category_performance.append({
                "category": category,
                "percentage": percentage
            })

    finally:
        connection.close()

    return render_template(
        "student/progress.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        completion_percentage=completion_percentage,
        attempts=attempts,
        average_score=average_score,
        category_performance=category_performance
    )


# ==========================================
# ADMIN DASHBOARD
# ==========================================


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():

    connection = get_db()

    try:

        total_students = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM users
            WHERE role = 'student'
            """
        ).fetchone()["total"]

        total_notes = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM notes
            """
        ).fetchone()["total"]

        total_tests = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM tests
            """
        ).fetchone()["total"]

        recent_students = connection.execute(
            """
            SELECT user_id, name, email, created_at
            FROM users
            WHERE role = 'student'
            ORDER BY created_at DESC, user_id DESC
            LIMIT 5
            """
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin/dashboard.html",
        total_students=total_students,
        total_notes=total_notes,
        total_tests=total_tests,
        recent_students=recent_students
    )



# ==========================================
# ADMIN - MANAGE STUDENTS
# ==========================================

@app.route("/admin/students")
@admin_required
def admin_students():

    connection = get_db()

    try:

        students = connection.execute(
            """
            SELECT
                user_id,
                name,
                email,
                created_at
            FROM users
            WHERE role = 'student'
            ORDER BY user_id DESC
            """
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin/students.html",
        students=students
    )


# ==========================================
# ADMIN - DELETE STUDENT
# ==========================================

@app.route(
    "/admin/student/delete/<int:user_id>",
    methods=["POST"]
)
@admin_required
def delete_student(user_id):

    if user_id == session["user_id"]:
        flash("You cannot delete your own admin account.", "danger")
        return redirect(url_for("admin_students"))

    connection = get_db()

    try:

        user = connection.execute(
            """
            SELECT user_id FROM users
            WHERE user_id = ? AND role = 'student'
            """,
            (user_id,)
        ).fetchone()

        if not user:
            flash("Student not found.", "warning")
            return redirect(url_for("admin_students"))

        # Delete related student records first.

        connection.execute(
            "DELETE FROM test_attempts WHERE user_id = ?",
            (user_id,)
        )

        connection.execute(
            "DELETE FROM roadmap_items WHERE user_id = ?",
            (user_id,)
        )

        connection.execute(
            "DELETE FROM skill_assessments WHERE user_id = ?",
            (user_id,)
        )

        connection.execute(
            "DELETE FROM career_goals WHERE user_id = ?",
            (user_id,)
        )

        connection.execute(
            "DELETE FROM student_profiles WHERE user_id = ?",
            (user_id,)
        )

        connection.execute(
            """
            DELETE FROM users
            WHERE user_id = ? AND role = 'student'
            """,
            (user_id,)
        )

        connection.commit()

        flash("Student deleted successfully!", "success")

    except Exception as error:

        connection.rollback()
        flash("Unable to delete student: " + str(error), "danger")

    finally:
        connection.close()

    return redirect(url_for("admin_students"))


# ==========================================
# ADMIN - MANAGE NOTES
# ==========================================

@app.route("/admin/notes", methods=["GET", "POST"])
@admin_required
def manage_notes():

    connection = get_db()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not category or not content:
            flash("Please complete all note fields.", "danger")

        else:

            try:

                connection.execute(
                    """
                    INSERT INTO notes
                    (title, category, content)
                    VALUES (?, ?, ?)
                    """,
                    (title, category, content)
                )

                connection.commit()

                flash("Note added successfully!", "success")

            except Exception as error:

                connection.rollback()
                flash("Unable to add note: " + str(error), "danger")

    try:

        notes = connection.execute(
            """
            SELECT * FROM notes
            ORDER BY created_at DESC
            """
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin/notes.html",
        notes=notes
    )


# ==========================================
# ADMIN - DELETE NOTE
# ==========================================

@app.route(
    "/admin/notes/delete/<int:note_id>",
    methods=["POST"]
)
@admin_required
def delete_note(note_id):

    connection = get_db()

    try:

        connection.execute(
            """
            DELETE FROM notes
            WHERE note_id = ?
            """,
            (note_id,)
        )

        connection.commit()

        flash("Note deleted successfully!", "success")

    finally:
        connection.close()

    return redirect(url_for("manage_notes"))


# ==========================================
# ADMIN - MANAGE TESTS
# ==========================================


# ==========================================
# ADMIN - MANAGE TESTS
# ==========================================

@app.route("/admin/tests", methods=["GET", "POST"])
@admin_required
def manage_tests():

    connection = get_db()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        difficulty = request.form.get("difficulty", "").strip()

        allowed_difficulties = [
            "Beginner",
            "Intermediate",
            "Advanced"
        ]

        if (
            not title
            or not description
            or not category
            or difficulty not in allowed_difficulties
        ):
            flash("Please complete all test fields correctly.", "danger")

        else:

            try:

                connection.execute(
                    """
                    INSERT INTO tests
                    (title, description, category, difficulty)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        title,
                        description,
                        category,
                        difficulty
                    )
                )

                connection.commit()

                flash("Test created successfully!", "success")

            except Exception as error:

                connection.rollback()
                flash("Unable to create test: " + str(error), "danger")

    try:

        tests = connection.execute(
            """
            SELECT * FROM tests
            ORDER BY test_id DESC
            """
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin/tests.html",
        tests=tests
    )


# ==========================================
# ADMIN - MANAGE TEST QUESTIONS
# ==========================================

@app.route(
    "/admin/test/<int:test_id>/questions",
    methods=["GET", "POST"]
)
@admin_required
def manage_questions(test_id):

    connection = get_db()

    try:

        test = connection.execute(
            """
            SELECT * FROM tests
            WHERE test_id = ?
            """,
            (test_id,)
        ).fetchone()

        if not test:
            abort(404)

        if request.method == "POST":

            question_text = request.form.get(
                "question_text", ""
            ).strip()

            option_a = request.form.get("option_a", "").strip()
            option_b = request.form.get("option_b", "").strip()
            option_c = request.form.get("option_c", "").strip()
            option_d = request.form.get("option_d", "").strip()

            correct_answer = request.form.get(
                "correct_answer", ""
            ).strip().upper()

            if not all([
                question_text,
                option_a,
                option_b,
                option_c,
                option_d
            ]) or correct_answer not in ["A", "B", "C", "D"]:

                flash("Please complete all question fields.", "danger")

            else:

                connection.execute(
                    """
                    INSERT INTO questions
                    (
                        test_id,
                        question_text,
                        option_a,
                        option_b,
                        option_c,
                        option_d,
                        correct_answer
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        test_id,
                        question_text,
                        option_a,
                        option_b,
                        option_c,
                        option_d,
                        correct_answer
                    )
                )

                connection.commit()

                flash("Question added successfully!", "success")

        questions = connection.execute(
            """
            SELECT * FROM questions
            WHERE test_id = ?
            ORDER BY question_id
            """,
            (test_id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "admin/questions.html",
        test=test,
        questions=questions
    )


# ==========================================
# ERROR HANDLERS
# ==========================================

@app.errorhandler(403)
def forbidden(error):

    return (
        "<h2>403 - Access Denied</h2>"
        "<p>You do not have permission to access this page.</p>"
        '<a href="/">Go to Home</a>',
        403
    )


@app.errorhandler(404)
def page_not_found(error):

    return (
        "<h2>404 - Page Not Found</h2>"
        "<p>The requested page could not be found.</p>"
        '<a href="/">Go to Home</a>',
        404
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    create_database()

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
