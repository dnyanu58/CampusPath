
import sqlite3
from pathlib import Path

DATABASE_NAME = Path(__file__).resolve().parent / "campuspath.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_database():

    connection = get_connection()
    cursor = connection.cursor()

    # 1. Users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student', 'admin')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Student Profiles
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_profiles (
            profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            course TEXT,
            specialization TEXT,
            passing_year INTEGER,
            college_name TEXT,
            python_level TEXT DEFAULT 'beginner',
            sql_level TEXT DEFAULT 'beginner',
            aptitude_level TEXT DEFAULT 'beginner',
            communication_level TEXT DEFAULT 'beginner',
            FOREIGN KEY(user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
        )
    """)

    # 3. Career Goals
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS career_goals (
            goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            target_role TEXT NOT NULL,
            target_company TEXT,
            preferred_domain TEXT,
            goal_description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
        )
    """)

    # 4. Skill Assessments
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skill_assessments (
            assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            skill_level TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            assessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
        )
    """)

    # 5. Roadmap Items
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roadmap_items (
            roadmap_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            description TEXT,
            week_number INTEGER,
            priority TEXT,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY(user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
        )
    """)

    # 6. Notes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            note_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 7. Tests
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tests (
            test_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT,
            total_marks INTEGER DEFAULT 0
        )
    """)

    # 8. Questions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            question_id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_id INTEGER NOT NULL,
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            FOREIGN KEY(test_id) REFERENCES tests(test_id)
            ON DELETE CASCADE
        )
    """)

    # 9. Test Attempts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test_attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            test_id INTEGER NOT NULL,
            obtained_marks INTEGER DEFAULT 0,
            total_marks INTEGER DEFAULT 0,
            attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
            ON DELETE CASCADE,
            FOREIGN KEY(test_id) REFERENCES tests(test_id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()

    print("CampusPath database created successfully!")


if __name__ == "__main__":
    create_database()
