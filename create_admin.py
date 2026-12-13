
from werkzeug.security import generate_password_hash

from database import get_db_connection, initialize_database


# Make sure the database exists
initialize_database()

# Get Admin details
print("Create Admin Account")

full_name = input("Enter Admin name: ").strip()
email = input("Enter Admin email: ").strip().lower()
password = input("Enter Admin password: ")
confirm_password = input("Confirm Admin password: ")

# Check the entered details
if not full_name or not email or not password:
    print("All fields are required.")

elif password != confirm_password:
    print("Passwords do not match.")

else:
    connection = get_db_connection()

    try:
        # Check whether the email already exists
        existing_user = connection.execute(
            "SELECT user_id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_user:
            print("An account with this email already exists.")

        else:
            # Hash the password
            password_hash = generate_password_hash(password)

            # Create the Admin account
            connection.execute(
                """
                INSERT INTO users
                (full_name, email, password_hash, role, created_at)
                VALUES (?, ?, ?, 'admin', CURRENT_TIMESTAMP)
                """,
                (full_name, email, password_hash)
            )

            connection.commit()

            print("Admin account created successfully!")

    except Exception as error:
        print("Error creating Admin account:", error)

    finally:
        connection.close()
