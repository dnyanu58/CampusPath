
import sqlite3
from werkzeug.security import generate_password_hash
from getpass import getpass

DATABASE_NAME = "campuspath.db"


def create_admin():
    print("\n================================")
    print("       CAMPUSPATH ADMIN")
    print("================================")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email or not password:
        print("All fields are required.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    try:
        connection = sqlite3.connect(DATABASE_NAME)
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                email,
                generate_password_hash(password),
                "admin"
            )
        )

        connection.commit()

        print("\nAdmin account created successfully!")

    except sqlite3.IntegrityError:
        print("\nThis email is already registered.")

    except sqlite3.Error as error:
        print("\nDatabase error:", error)

    finally:
        if "connection" in locals():
            connection.close()


if __name__ == "__main__":
    create_admin()
