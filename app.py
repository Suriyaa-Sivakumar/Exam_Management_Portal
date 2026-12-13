
from datetime import datetime
import os
import secrets
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

from database import get_db_connection, initialize_database


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# Make sure the database is initialized
initialize_database()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

# Simple session-based CSRF protection for HTML forms.
@app.before_request
def protect_post_requests():
    if request.method == "POST":
        submitted_token = request.form.get("csrf_token", "")
        saved_token = session.get("_csrf_token", "")
        if not saved_token or not secrets.compare_digest(submitted_token, saved_token):
            return "Invalid or missing form security token. Please reload the page.", 400


@app.context_processor
def add_template_values():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(32)
    return {"csrf_token": session["_csrf_token"]}


def get_current_time():
    return datetime.now().strftime("%Y-%m-%dT%H:%M")


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


def role_required(required_role):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in first.")
                return redirect(url_for("login"))

            if session.get("role") != required_role:
                flash("You are not allowed to access this page.")
                return redirect(url_for("dashboard"))

            return function(*args, **kwargs)

        return wrapper

    return decorator


# --------------------------------------------------
# HOME, REGISTRATION AND LOGIN
# --------------------------------------------------

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "").strip()

        qualification = request.form.get("qualification", "").strip()
        specialization = request.form.get("specialization", "").strip()
        experience = request.form.get("experience_years", "0").strip()

        if not full_name or not email or not password:
            flash("Please fill in all required fields.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.")
            return redirect(url_for("register"))

        if role not in ["student", "examiner"]:
            flash("Invalid registration role.")
            return redirect(url_for("register"))

        if role == "examiner":
            if not qualification or not specialization:
                flash("Examiner qualification and specialization are required.")
                return redirect(url_for("register"))

            try:
                experience = int(experience)
                if experience < 0:
                    raise ValueError
            except ValueError:
                flash("Enter a valid experience value.")
                return redirect(url_for("register"))

        connection = get_db_connection()

        try:
            existing_user = connection.execute(
                "SELECT user_id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:
                flash("An account with this email already exists.")
                return redirect(url_for("register"))

            password_hash = generate_password_hash(password)

            cursor = connection.execute(
                """
                INSERT INTO users
                (full_name, email, password_hash, role, created_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (full_name, email, password_hash, role)
            )

            user_id = cursor.lastrowid

            if role == "examiner":
                connection.execute(
                    """
                    INSERT INTO examiner_profiles
                    (examiner_id, qualification, specialization,
                     experience_years, approval_status)
                    VALUES (?, ?, ?, ?, 'pending')
                    """,
                    (user_id, qualification, specialization, experience)
                )

            connection.commit()

            if role == "examiner":
                flash("Registration successful. Wait for Admin approval before logging in.")
            else:
                flash("Student registration successful. You can now log in.")

            return redirect(url_for("login"))

        except Exception as error:
            connection.rollback()
            flash("Registration failed. Please check the details and try again.")

        finally:
            connection.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):

            if not user["is_active"]:
                connection.close()
                flash("Your account is inactive.")
                return redirect(url_for("login"))

            if user["role"] == "examiner":
                profile = connection.execute(
                    """
                    SELECT approval_status
                    FROM examiner_profiles
                    WHERE examiner_id = ?
                    """,
                    (user["user_id"],)
                ).fetchone()

                if not profile or profile["approval_status"] != "approved":
                    connection.close()
                    flash("Your Examiner account is awaiting Admin approval.")
                    return redirect(url_for("login"))

            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role"]

            connection.close()

            flash("Login successful.")
            return redirect(url_for("dashboard"))

        connection.close()
        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))


# --------------------------------------------------
# GENERAL DASHBOARD REDIRECTION
# --------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    role = session.get("role")

    if role == "admin":
        return redirect(url_for("admin_dashboard"))

    if role == "examiner":
        return redirect(url_for("examiner_dashboard"))

    if role == "student":
        return redirect(url_for("student_dashboard"))

    session.clear()
    return redirect(url_for("login"))


# --------------------------------------------------
# ADMIN ROUTES
# --------------------------------------------------

@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    connection = get_db_connection()

    counts = {
        "students": connection.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'student'"
        ).fetchone()[0],

        "examiners": connection.execute(
            "SELECT COUNT(*) FROM examiner_profiles WHERE approval_status = 'approved'"
        ).fetchone()[0],

        "pending_examiners": connection.execute(
            "SELECT COUNT(*) FROM examiner_profiles WHERE approval_status = 'pending'"
        ).fetchone()[0],

        "courses": connection.execute(
            "SELECT COUNT(*) FROM courses"
        ).fetchone()[0],

        "exams": connection.execute(
            "SELECT COUNT(*) FROM examinations"
        ).fetchone()[0],

        "bookings": connection.execute(
            "SELECT COUNT(*) FROM bookings WHERE status = 'booked'"
        ).fetchone()[0]
    }

    connection.close()

    return render_template("dashboard_admin.html", counts=counts)


@app.route("/admin/courses", methods=["GET", "POST"])
@role_required("admin")
def admin_courses():
    connection = get_db_connection()

    if request.method == "POST":
        course_code = request.form.get("course_code", "").strip().upper()
        course_name = request.form.get("course_name", "").strip()
        description = request.form.get("description", "").strip()

        if not course_code or not course_name:
            flash("Course code and course name are required.")
        else:
            try:
                connection.execute(
                    """
                    INSERT INTO courses (course_code, course_name, description)
                    VALUES (?, ?, ?)
                    """,
                    (course_code, course_name, description)
                )

                connection.commit()
                flash("Course added successfully.")

            except Exception:
                connection.rollback()
                flash("Could not add course. Check whether the course code already exists.")

    courses = connection.execute(
        "SELECT * FROM courses ORDER BY course_id DESC"
    ).fetchall()

    connection.close()

    return render_template("courses.html", courses=courses)


@app.route("/admin/courses/<int:course_id>/toggle", methods=["POST"])
@role_required("admin")
def toggle_course(course_id):
    connection = get_db_connection()

    course = connection.execute(
        "SELECT * FROM courses WHERE course_id = ?",
        (course_id,)
    ).fetchone()

    if course:
        new_status = 0 if course["is_active"] else 1

        connection.execute(
            "UPDATE courses SET is_active = ? WHERE course_id = ?",
            (new_status, course_id)
        )

        connection.commit()
        flash("Course status updated.")

    connection.close()

    return redirect(url_for("admin_courses"))


@app.route("/admin/exams", methods=["GET", "POST"])
@role_required("admin")
def admin_exams():
    connection = get_db_connection()

    if request.method == "POST":
        course_id = request.form.get("course_id")
        exam_name = request.form.get("exam_name", "").strip()
        exam_type = request.form.get("exam_type", "").strip()
        description = request.form.get("description", "").strip()

        try:
            duration = int(request.form.get("duration_minutes", "0"))
            total_marks = int(request.form.get("total_marks", "0"))
        except ValueError:
            duration = 0
            total_marks = 0

        slot_start = request.form.get("slot_creation_start", "")
        slot_end = request.form.get("slot_creation_end", "")
        booking_start = request.form.get("booking_start", "")
        booking_end = request.form.get("booking_end", "")
        exam_start = request.form.get("exam_start", "")
        exam_end = request.form.get("exam_end", "")

        if not course_id or not exam_name or not exam_type:
            flash("Please complete the required examination details.")

        elif duration <= 0 or total_marks <= 0:
            flash("Duration and total marks must be positive numbers.")

        elif not all([slot_start, slot_end, booking_start, booking_end, exam_start, exam_end]):
            flash("Please provide all examination date and time fields.")

        elif not (slot_start < slot_end <= booking_start < booking_end <= exam_start < exam_end):
            flash("Use this order: slot creation, booking, then examination. Each window must have a valid start and end.")

        else:
            try:
                connection.execute(
                    """
                    INSERT INTO examinations
                    (course_id, exam_name, exam_type, description,
                     duration_minutes, total_marks, status,
                     slot_creation_start, slot_creation_end,
                     booking_start, booking_end, exam_start, exam_end)
                    VALUES (?, ?, ?, ?, ?, ?, 'draft', ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        course_id, exam_name, exam_type, description,
                        duration, total_marks, slot_start, slot_end,
                        booking_start, booking_end, exam_start, exam_end
                    )
                )

                connection.commit()
                flash("Examination created successfully.")

            except Exception as error:
                connection.rollback()
                flash("Could not create examination: " + str(error))

    courses = connection.execute(
        "SELECT * FROM courses WHERE is_active = 1 ORDER BY course_name"
    ).fetchall()

    exams = connection.execute(
        """
        SELECT examinations.*, courses.course_code, courses.course_name
        FROM examinations
        JOIN courses ON examinations.course_id = courses.course_id
        ORDER BY examinations.exam_id DESC
        """
    ).fetchall()

    connection.close()

    return render_template("exams.html", courses=courses, exams=exams)


@app.route("/admin/exams/<int:exam_id>", methods=["GET", "POST"])
@role_required("admin")
def admin_exam_details(exam_id):
    connection = get_db_connection()

    exam = connection.execute(
        """
        SELECT examinations.*, courses.course_name, courses.course_code
        FROM examinations
        JOIN courses ON examinations.course_id = courses.course_id
        WHERE examinations.exam_id = ?
        """,
        (exam_id,)
    ).fetchone()

    if not exam:
        connection.close()
        flash("Examination not found.")
        return redirect(url_for("admin_exams"))

    if request.method == "POST":
        action = request.form.get("action", "")

        if action == "add_rubric":
            criterion_name = request.form.get("criterion_name", "").strip()
            criterion_description = request.form.get("criterion_description", "").strip()

            try:
                max_marks = float(request.form.get("max_marks", "0"))
            except ValueError:
                max_marks = 0

            existing_total = connection.execute(
                """
                SELECT COALESCE(SUM(max_marks), 0)
                FROM examination_rubrics
                WHERE exam_id = ?
                """,
                (exam_id,)
            ).fetchone()[0]

            if not criterion_name or max_marks <= 0:
                flash("Enter a valid criterion and maximum marks.")

            elif existing_total + max_marks > exam["total_marks"]:
                flash("Rubric marks cannot exceed the examination total marks.")

            else:
                connection.execute(
                    """
                    INSERT INTO examination_rubrics
                    (exam_id, criterion_name, criterion_description, max_marks)
                    VALUES (?, ?, ?, ?)
                    """,
                    (exam_id, criterion_name, criterion_description, max_marks)
                )

                connection.commit()
                flash("Rubric criterion added.")

        elif action == "update_status":
            new_status = request.form.get("status", "")
            allowed_statuses = [
                "draft", "slot_creation", "booking_open",
                "closed", "completed"
            ]

            if new_status in allowed_statuses:
                connection.execute(
                    "UPDATE examinations SET status = ? WHERE exam_id = ?",
                    (new_status, exam_id)
                )

                connection.commit()
                flash("Examination status updated.")
            else:
                flash("Invalid examination status.")

    rubrics = connection.execute(
        """
        SELECT * FROM examination_rubrics
        WHERE exam_id = ?
        ORDER BY rubric_id
        """,
        (exam_id,)
    ).fetchall()

    assigned_examiners = connection.execute(
        """
        SELECT users.user_id, users.full_name, users.email
        FROM examiner_examinations
        JOIN users ON examiner_examinations.examiner_id = users.user_id
        WHERE examiner_examinations.exam_id = ?
        """,
        (exam_id,)
    ).fetchall()

    available_examiners = connection.execute(
        """
        SELECT users.user_id, users.full_name, users.email
        FROM users
        JOIN examiner_profiles
            ON users.user_id = examiner_profiles.examiner_id
        WHERE users.role = 'examiner'
        AND users.is_active = 1
        AND examiner_profiles.approval_status = 'approved'
        ORDER BY users.full_name
        """
    ).fetchall()

    connection.close()

    return render_template(
        "exam_details.html",
        exam=exam,
        rubrics=rubrics,
        assigned_examiners=assigned_examiners,
        available_examiners=available_examiners
    )


@app.route("/admin/exams/<int:exam_id>/assign", methods=["POST"])
@role_required("admin")
def assign_examiner(exam_id):
    examiner_id = request.form.get("examiner_id")

    connection = get_db_connection()

    examiner = connection.execute(
        """
        SELECT users.user_id
        FROM users
        JOIN examiner_profiles
            ON users.user_id = examiner_profiles.examiner_id
        WHERE users.user_id = ?
        AND users.role = 'examiner'
        AND users.is_active = 1
        AND examiner_profiles.approval_status = 'approved'
        """,
        (examiner_id,)
    ).fetchone()

    exam = connection.execute(
        "SELECT exam_id FROM examinations WHERE exam_id = ?",
        (exam_id,)
    ).fetchone()

    if not examiner or not exam:
        flash("Invalid examiner or examination.")

    else:
        try:
            connection.execute(
                """
                INSERT INTO examiner_examinations (examiner_id, exam_id)
                VALUES (?, ?)
                """,
                (examiner_id, exam_id)
            )

            connection.commit()
            flash("Examiner assigned successfully.")

        except Exception:
            connection.rollback()
            flash("This examiner may already be assigned to this examination.")

    connection.close()

    return redirect(url_for("admin_exam_details", exam_id=exam_id))


@app.route("/admin/examiners")
@role_required("admin")
def admin_examiners():
    connection = get_db_connection()

    examiners = connection.execute(
        """
        SELECT users.user_id, users.full_name, users.email,
               examiner_profiles.qualification,
               examiner_profiles.specialization,
               examiner_profiles.experience_years,
               examiner_profiles.approval_status
        FROM users
        JOIN examiner_profiles
            ON users.user_id = examiner_profiles.examiner_id
        ORDER BY users.user_id DESC
        """
    ).fetchall()

    connection.close()

    return render_template("examiners.html", examiners=examiners)


@app.route("/admin/examiners/<int:examiner_id>/<action>", methods=["POST"])
@role_required("admin")
def update_examiner_status(examiner_id, action):
    if action not in ["approve", "reject"]:
        flash("Invalid action.")
        return redirect(url_for("admin_examiners"))

    new_status = "approved" if action == "approve" else "rejected"

    connection = get_db_connection()

    connection.execute(
        """
        UPDATE examiner_profiles
        SET approval_status = ?
        WHERE examiner_id = ?
        """,
        (new_status, examiner_id)
    )

    connection.commit()
    connection.close()

    flash("Examiner status updated.")

    return redirect(url_for("admin_examiners"))


@app.route("/admin/bookings")
@role_required("admin")
def admin_bookings():
    connection = get_db_connection()
    search = request.args.get("search", "").strip()

    bookings = connection.execute(
        """
        SELECT bookings.*, users.full_name AS student_name,
               examinations.exam_name,
               courses.course_code,
               examination_slots.start_time,
               examination_slots.end_time,
               examiner.full_name AS examiner_name
        FROM bookings
        JOIN users ON bookings.student_id = users.user_id
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        JOIN courses ON examinations.course_id = courses.course_id
        JOIN users AS examiner
            ON examination_slots.examiner_id = examiner.user_id
        WHERE users.full_name LIKE ?
           OR CAST(bookings.booking_id AS TEXT) LIKE ?
           OR examinations.exam_name LIKE ?
        ORDER BY bookings.booking_id DESC
        """,
        ("%" + search + "%", "%" + search + "%", "%" + search + "%")
    ).fetchall()

    available_slots = connection.execute(
        "SELECT slot_id, exam_id, start_time, end_time FROM examination_slots WHERE status = 'available' ORDER BY start_time"
    ).fetchall()
    approved_examiners = connection.execute(
        "SELECT users.user_id, users.full_name FROM users JOIN examiner_profiles ON users.user_id = examiner_profiles.examiner_id WHERE examiner_profiles.approval_status = 'approved' AND users.is_active = 1 ORDER BY users.full_name"
    ).fetchall()
    connection.close()

    return render_template("bookings.html", bookings=bookings, search=search,
                           available_slots=available_slots,
                           approved_examiners=approved_examiners)


@app.route("/admin/bookings/<int:booking_id>/reschedule", methods=["POST"])
@role_required("admin")
def admin_reschedule_booking(booking_id):
    new_slot_id = request.form.get("slot_id", type=int)
    connection = get_db_connection()

    booking = connection.execute(
        "SELECT * FROM bookings WHERE booking_id = ? AND status = 'booked'",
        (booking_id,)
    ).fetchone()
    new_slot = connection.execute(
        "SELECT * FROM examination_slots WHERE slot_id = ? AND status = 'available'",
        (new_slot_id,)
    ).fetchone() if new_slot_id else None

    if not booking or not new_slot:
        flash("Booking or new slot is not available.")
    else:
        old_exam = connection.execute(
            "SELECT exam_id FROM examination_slots WHERE slot_id = ?",
            (booking["slot_id"],)
        ).fetchone()
        new_exam = connection.execute(
            "SELECT exam_id FROM examination_slots WHERE slot_id = ?",
            (new_slot_id,)
        ).fetchone()
        used = connection.execute(
            "SELECT COUNT(*) FROM bookings WHERE slot_id = ? AND status = 'booked'",
            (new_slot_id,)
        ).fetchone()[0]
        if old_exam["exam_id"] != new_exam["exam_id"]:
            flash("A booking can only be moved to another slot of the same examination.")
        elif used >= new_slot["capacity"]:
            flash("The selected slot is full.")
        else:
            connection.execute(
                "UPDATE bookings SET slot_id = ? WHERE booking_id = ?",
                (new_slot_id, booking_id)
            )
            connection.execute(
                """
                INSERT INTO booking_history
                (booking_id, action, old_slot_id, new_slot_id, changed_by, note, changed_at)
                VALUES (?, 'rescheduled', ?, ?, ?, 'Admin rescheduled booking', CURRENT_TIMESTAMP)
                """,
                (booking_id, booking["slot_id"], new_slot_id, session["user_id"])
            )
            if used + 1 >= new_slot["capacity"]:
                connection.execute(
                    "UPDATE examination_slots SET status = 'full' WHERE slot_id = ?",
                    (new_slot_id,)
                )
            connection.execute(
                "UPDATE examination_slots SET status = 'available' WHERE slot_id = ? AND status = 'full'",
                (booking["slot_id"],)
            )
            connection.commit()
            flash("Booking rescheduled successfully.")

    connection.close()
    return redirect(url_for("admin_bookings"))


@app.route("/admin/slots/<int:slot_id>/reassign", methods=["POST"])
@role_required("admin")
def admin_reassign_slot(slot_id):
    examiner_id = request.form.get("examiner_id", type=int)
    connection = get_db_connection()
    slot = connection.execute(
        "SELECT * FROM examination_slots WHERE slot_id = ?", (slot_id,)
    ).fetchone()
    examiner = connection.execute(
        "SELECT examiner_id FROM examiner_profiles WHERE examiner_id = ? AND approval_status = 'approved'",
        (examiner_id,)
    ).fetchone() if examiner_id else None

    if not slot or not examiner:
        flash("Select a valid approved examiner.")
    else:
        assignment = connection.execute(
            "SELECT assignment_id FROM examiner_examinations WHERE examiner_id = ? AND exam_id = ?",
            (examiner_id, slot["exam_id"])
        ).fetchone()
        if not assignment:
            flash("The examiner must first be assigned to this examination.")
        else:
            # Check whether the new examiner already has an overlapping slot
            overlap = connection.execute(
                """
                SELECT slot_id FROM examination_slots
                WHERE examiner_id = ? AND slot_id != ? AND status != 'cancelled'
                AND start_time < ? AND end_time > ?
                """,
                (examiner_id, slot_id, slot["end_time"], slot["start_time"])
            ).fetchone()

            if overlap:
                flash("This examiner already has an overlapping slot during this time.")
            else:
                connection.execute(
                    "UPDATE examination_slots SET examiner_id = ? WHERE slot_id = ?",
                    (examiner_id, slot_id)
                )
                connection.execute(
                    """
                    INSERT INTO examiner_reassignment_history
                    (slot_id, old_examiner_id, new_examiner_id, changed_by, changed_at)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                    """,
                    (slot_id, slot["examiner_id"], examiner_id, session["user_id"])
                )
                connection.commit()
                flash("Examiner reassigned successfully.")
    connection.close()
    return redirect(url_for("admin_bookings"))


# --------------------------------------------------
# EXAMINER ROUTES
# --------------------------------------------------

@app.route("/examiner/dashboard")
@role_required("examiner")
def examiner_dashboard():
    connection = get_db_connection()

    examiner_id = session["user_id"]

    exams = connection.execute(
        """
        SELECT examinations.*, courses.course_name, courses.course_code
        FROM examiner_examinations
        JOIN examinations
            ON examiner_examinations.exam_id = examinations.exam_id
        JOIN courses ON examinations.course_id = courses.course_id
        WHERE examiner_examinations.examiner_id = ?
        ORDER BY examinations.exam_id DESC
        """,
        (examiner_id,)
    ).fetchall()

    slot_count = connection.execute(
        """
        SELECT COUNT(*) FROM examination_slots
        WHERE examiner_id = ?
        """,
        (examiner_id,)
    ).fetchone()[0]

    booking_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM bookings
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        WHERE examination_slots.examiner_id = ?
        AND bookings.status = 'booked'
        """,
        (examiner_id,)
    ).fetchone()[0]

    connection.close()

    return render_template(
        "dashboard_examiner.html",
        exams=exams,
        slot_count=slot_count,
        booking_count=booking_count
    )


@app.route("/examiner/profile", methods=["GET", "POST"])
@role_required("examiner")
def examiner_profile():
    connection = get_db_connection()

    if request.method == "POST":
        qualification = request.form.get("qualification", "").strip()
        specialization = request.form.get("specialization", "").strip()

        try:
            experience = int(request.form.get("experience_years", "0"))
            if experience < 0:
                raise ValueError
        except ValueError:
            experience = -1

        if experience < 0:
            flash("Enter a valid experience value.")
        else:
            connection.execute(
                """
                UPDATE examiner_profiles
                SET qualification = ?, specialization = ?, experience_years = ?
                WHERE examiner_id = ?
                """,
                (qualification, specialization, experience, session["user_id"])
            )

            connection.commit()
            flash("Profile updated.")

    profile = connection.execute(
        """
        SELECT users.full_name, users.email,
               examiner_profiles.qualification,
               examiner_profiles.specialization,
               examiner_profiles.experience_years,
               examiner_profiles.approval_status
        FROM users
        JOIN examiner_profiles
            ON users.user_id = examiner_profiles.examiner_id
        WHERE users.user_id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    connection.close()

    return render_template("profile.html", profile=profile)


@app.route("/examiner/slots", methods=["GET", "POST"])
@role_required("examiner")
def examiner_slots():
    connection = get_db_connection()

    examiner_id = session["user_id"]
    current_time = get_current_time()

    if request.method == "POST":
        exam_id = request.form.get("exam_id")
        start_time = request.form.get("start_time", "")
        end_time = request.form.get("end_time", "")

        try:
            capacity = int(request.form.get("capacity", "0"))
        except ValueError:
            capacity = 0

        assignment = connection.execute(
            """
            SELECT examinations.*
            FROM examiner_examinations
            JOIN examinations
                ON examiner_examinations.exam_id = examinations.exam_id
            WHERE examiner_examinations.examiner_id = ?
            AND examinations.exam_id = ?
            """,
            (examiner_id, exam_id)
        ).fetchone()

        if not assignment:
            flash("You are not assigned to this examination.")

        elif assignment["status"] != "slot_creation":
            flash("This examination is not currently accepting slots.")

        elif not (
            assignment["slot_creation_start"] <= current_time
            <= assignment["slot_creation_end"]
        ):
            flash("The slot creation window is not open.")

        elif not start_time or not end_time or start_time >= end_time:
            flash("Enter a valid slot start and end time.")

        elif capacity <= 0:
            flash("Slot capacity must be greater than zero.")

        elif start_time < assignment["exam_start"] or end_time > assignment["exam_end"]:
            flash("The slot must fall within the examination period.")

        else:
            overlap = connection.execute(
                """
                SELECT slot_id FROM examination_slots
                WHERE examiner_id = ? AND status != 'cancelled'
                AND start_time < ? AND end_time > ?
                """,
                (examiner_id, end_time, start_time)
            ).fetchone()

            if overlap:
                flash("This slot overlaps another slot assigned to you.")
            else:
                connection.execute(
                    """
                    INSERT INTO examination_slots
                    (exam_id, examiner_id, start_time, end_time, capacity, status)
                    VALUES (?, ?, ?, ?, ?, 'available')
                    """,
                    (exam_id, examiner_id, start_time, end_time, capacity)
                )
                connection.commit()
                flash("Examination slot created.")

    exams = connection.execute(
        """
        SELECT examinations.*
        FROM examiner_examinations
        JOIN examinations
            ON examiner_examinations.exam_id = examinations.exam_id
        WHERE examiner_examinations.examiner_id = ?
        ORDER BY examinations.exam_id DESC
        """,
        (examiner_id,)
    ).fetchall()

    slots = connection.execute(
        """
        SELECT examination_slots.*, examinations.exam_name
        FROM examination_slots
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        WHERE examination_slots.examiner_id = ?
        ORDER BY examination_slots.start_time DESC
        """,
        (examiner_id,)
    ).fetchall()

    connection.close()

    return render_template("slots.html", exams=exams, slots=slots)


@app.route("/examiner/slots/<int:slot_id>/edit", methods=["POST"])
@role_required("examiner")
def edit_examiner_slot(slot_id):
    start_time = request.form.get("start_time", "")
    end_time = request.form.get("end_time", "")
    try:
        capacity = int(request.form.get("capacity", "0"))
    except ValueError:
        capacity = 0

    connection = get_db_connection()
    slot = connection.execute(
        "SELECT examination_slots.*, examinations.booking_start, examinations.exam_start, examinations.exam_end FROM examination_slots JOIN examinations ON examination_slots.exam_id = examinations.exam_id WHERE slot_id = ? AND examiner_id = ?",
        (slot_id, session["user_id"])
    ).fetchone()
    booking_count = connection.execute(
        "SELECT COUNT(*) FROM bookings WHERE slot_id = ? AND status = 'booked'",
        (slot_id,)
    ).fetchone()[0]

    if not slot:
        flash("Slot not found.")
    elif get_current_time() >= slot["booking_start"] or booking_count > 0:
        flash("A slot cannot be edited after booking starts or after it has bookings.")
    elif not start_time or not end_time or start_time >= end_time or capacity <= 0:
        flash("Enter valid slot times and a positive capacity.")
    elif start_time < slot["exam_start"] or end_time > slot["exam_end"]:
        flash("The slot must be within the examination period.")
    elif capacity < booking_count:
        flash("Capacity cannot be lower than the number of existing bookings.")
    else:
        overlap = connection.execute(
            """
            SELECT slot_id FROM examination_slots
            WHERE examiner_id = ? AND slot_id != ? AND status != 'cancelled'
            AND start_time < ? AND end_time > ?
            """,
            (session["user_id"], slot_id, end_time, start_time)
        ).fetchone()
        if overlap:
            flash("This slot overlaps another slot assigned to you.")
        else:
            connection.execute(
                "UPDATE examination_slots SET start_time = ?, end_time = ?, capacity = ?, status = CASE WHEN ? <= (SELECT COUNT(*) FROM bookings WHERE slot_id = ? AND status = 'booked') THEN 'full' ELSE 'available' END WHERE slot_id = ?",
                (start_time, end_time, capacity, capacity, slot_id, slot_id)
            )
            connection.commit()
            flash("Slot updated successfully.")

    connection.close()
    return redirect(url_for("examiner_slots"))


@app.route("/examiner/slots/<int:slot_id>/cancel", methods=["POST"])
@role_required("examiner")
def cancel_examiner_slot(slot_id):
    connection = get_db_connection()

    slot = connection.execute(
        """
        SELECT examination_slots.*, examinations.booking_start
        FROM examination_slots
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        WHERE examination_slots.slot_id = ?
        AND examination_slots.examiner_id = ?
        """,
        (slot_id, session["user_id"])
    ).fetchone()

    if not slot:
        flash("Slot not found.")

    elif get_current_time() >= slot["booking_start"]:
        flash("A slot cannot be cancelled after booking starts.")

    else:
        connection.execute(
            """
            UPDATE examination_slots
            SET status = 'cancelled'
            WHERE slot_id = ?
            """,
            (slot_id,)
        )

        connection.execute(
            """
            UPDATE bookings
            SET status = 'cancelled', cancelled_at = CURRENT_TIMESTAMP
            WHERE slot_id = ? AND status = 'booked'
            """,
            (slot_id,)
        )

        connection.commit()
        flash("Slot cancelled.")

    connection.close()

    return redirect(url_for("examiner_slots"))


@app.route("/examiner/bookings")
@role_required("examiner")
def examiner_bookings():
    connection = get_db_connection()

    bookings = connection.execute(
        """
        SELECT bookings.*, users.full_name AS student_name,
               users.email AS student_email,
               examinations.exam_name,
               examination_slots.start_time,
               examination_slots.end_time
        FROM bookings
        JOIN users ON bookings.student_id = users.user_id
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        WHERE examination_slots.examiner_id = ?
        ORDER BY examination_slots.start_time DESC
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    return render_template("bookings.html", bookings=bookings)


@app.route("/examiner/evaluate/<int:booking_id>", methods=["GET", "POST"])
@role_required("examiner")
def evaluate_student(booking_id):
    connection = get_db_connection()

    booking = connection.execute(
        """
        SELECT bookings.*, users.full_name AS student_name,
               examinations.exam_id, examinations.exam_name,
               examinations.total_marks
        FROM bookings
        JOIN users ON bookings.student_id = users.user_id
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        WHERE bookings.booking_id = ?
        AND examination_slots.examiner_id = ?
        """,
        (booking_id, session["user_id"])
    ).fetchone()

    if not booking:
        connection.close()
        flash("Booking not found or you are not assigned to evaluate it.")
        return redirect(url_for("examiner_bookings"))

    if booking["status"] != "booked":
        connection.close()
        flash("This booking is not available for evaluation.")
        return redirect(url_for("examiner_bookings"))

    existing_evaluation = connection.execute(
        "SELECT * FROM evaluations WHERE booking_id = ?",
        (booking_id,)
    ).fetchone()

    if existing_evaluation and existing_evaluation["is_published"]:
        connection.close()
        flash("This result has already been published.")
        return redirect(url_for("examiner_bookings"))

    rubrics = connection.execute(
        """
        SELECT * FROM examination_rubrics
        WHERE exam_id = ?
        ORDER BY rubric_id
        """,
        (booking["exam_id"],)
    ).fetchall()

    if request.method == "POST":
        if not rubrics:
            flash("The Admin must add evaluation criteria before evaluation.")
        else:
            remarks = request.form.get("remarks", "").strip()
            scores = []
            total_awarded = 0
            valid_scores = True

            for rubric in rubrics:
                try:
                    marks = float(
                        request.form.get("marks_" + str(rubric["rubric_id"]), "0")
                    )
                except ValueError:
                    marks = -1

                if marks < 0 or marks > rubric["max_marks"]:
                    valid_scores = False
                    break

                scores.append((rubric["rubric_id"], marks))
                total_awarded += marks

            if not valid_scores:
                flash("Enter valid marks within each criterion's maximum marks.")

            elif total_awarded > booking["total_marks"]:
                flash("Total marks cannot exceed the examination maximum.")

            else:
                try:
                    if existing_evaluation:
                        evaluation_id = existing_evaluation["evaluation_id"]

                        connection.execute(
                            """
                            UPDATE evaluations
                            SET total_marks_awarded = ?, remarks = ?,
                                submitted_at = CURRENT_TIMESTAMP
                            WHERE evaluation_id = ?
                            """,
                            (total_awarded, remarks, evaluation_id)
                        )

                        connection.execute(
                            "DELETE FROM evaluation_scores WHERE evaluation_id = ?",
                            (evaluation_id,)
                        )

                    else:
                        cursor = connection.execute(
                            """
                            INSERT INTO evaluations
                            (booking_id, examiner_id, total_marks_awarded,
                             remarks, is_published, submitted_at)
                            VALUES (?, ?, ?, ?, 0, CURRENT_TIMESTAMP)
                            """,
                            (booking_id, session["user_id"], total_awarded, remarks)
                        )

                        evaluation_id = cursor.lastrowid

                    for rubric_id, marks in scores:
                        connection.execute(
                            """
                            INSERT INTO evaluation_scores
                            (evaluation_id, rubric_id, marks_awarded)
                            VALUES (?, ?, ?)
                            """,
                            (evaluation_id, rubric_id, marks)
                        )

                    connection.commit()
                    flash("Evaluation saved. The result is not yet visible to the student.")

                    connection.close()
                    return redirect(url_for("examiner_bookings"))

                except Exception as error:
                    connection.rollback()
                    flash("Could not save evaluation: " + str(error))

    existing_scores = {}

    if existing_evaluation:
        score_rows = connection.execute(
            """
            SELECT rubric_id, marks_awarded
            FROM evaluation_scores
            WHERE evaluation_id = ?
            """,
            (existing_evaluation["evaluation_id"],)
        ).fetchall()

        for score in score_rows:
            existing_scores[score["rubric_id"]] = score["marks_awarded"]

    connection.close()

    return render_template(
        "evaluate.html",
        booking=booking,
        rubrics=rubrics,
        existing_evaluation=existing_evaluation,
        existing_scores=existing_scores
    )


@app.route("/examiner/evaluations/<int:evaluation_id>/publish", methods=["POST"])
@role_required("examiner")
def publish_evaluation(evaluation_id):
    connection = get_db_connection()

    evaluation = connection.execute(
        """
        SELECT evaluations.*
        FROM evaluations
        WHERE evaluations.evaluation_id = ?
        AND evaluations.examiner_id = ?
        """,
        (evaluation_id, session["user_id"])
    ).fetchone()

    if not evaluation:
        flash("Evaluation not found.")

    else:
        connection.execute(
            "UPDATE evaluations SET is_published = 1 WHERE evaluation_id = ?",
            (evaluation_id,)
        )

        connection.execute(
            """
            UPDATE bookings
            SET status = 'completed'
            WHERE booking_id = ?
            """,
            (evaluation["booking_id"],)
        )

        connection.commit()
        flash("Result published successfully.")

    connection.close()

    return redirect(url_for("examiner_bookings"))


# --------------------------------------------------
# STUDENT ROUTES
# --------------------------------------------------

@app.route("/student/dashboard")
@role_required("student")
def student_dashboard():
    connection = get_db_connection()

    student_id = session["user_id"]

    booking_count = connection.execute(
        """
        SELECT COUNT(*) FROM bookings
        WHERE student_id = ? AND status = 'booked'
        """,
        (student_id,)
    ).fetchone()[0]

    result_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM evaluations
        JOIN bookings ON evaluations.booking_id = bookings.booking_id
        WHERE bookings.student_id = ?
        AND evaluations.is_published = 1
        """,
        (student_id,)
    ).fetchone()[0]

    connection.close()

    return render_template(
        "dashboard_student.html",
        booking_count=booking_count,
        result_count=result_count
    )


@app.route("/student/exams")
@role_required("student")
def student_exams():
    connection = get_db_connection()

    search = request.args.get("search", "").strip()
    exams = connection.execute(
        """
        SELECT examinations.*, courses.course_code, courses.course_name
        FROM examinations
        JOIN courses ON examinations.course_id = courses.course_id
        WHERE examinations.status IN ('slot_creation', 'booking_open')
        AND courses.is_active = 1
        AND (examinations.exam_name LIKE ? OR courses.course_name LIKE ?
             OR courses.course_code LIKE ?)
        ORDER BY examinations.exam_start
        """,
        ("%" + search + "%", "%" + search + "%", "%" + search + "%")
    ).fetchall()

    connection.close()

    return render_template("exams.html", exams=exams, courses=[], search=search)


@app.route("/student/exams/<int:exam_id>")
@role_required("student")
def student_exam_details(exam_id):
    connection = get_db_connection()

    exam = connection.execute(
        """
        SELECT examinations.*, courses.course_name, courses.course_code
        FROM examinations
        JOIN courses ON examinations.course_id = courses.course_id
        WHERE examinations.exam_id = ?
        """,
        (exam_id,)
    ).fetchone()

    if not exam:
        connection.close()
        flash("Examination not found.")
        return redirect(url_for("student_exams"))

    slots = connection.execute(
        """
        SELECT examination_slots.*, users.full_name AS examiner_name
        FROM examination_slots
        JOIN users ON examination_slots.examiner_id = users.user_id
        WHERE examination_slots.exam_id = ?
        AND examination_slots.status = 'available'
        ORDER BY examination_slots.start_time
        """,
        (exam_id,)
    ).fetchall()

    connection.close()

    return render_template("exam_details.html", exam=exam, slots=slots)


@app.route("/student/book/<int:slot_id>", methods=["POST"])
@role_required("student")
def book_slot(slot_id):
    connection = get_db_connection()

    try:
        # Start a transaction before checking slot availability
        connection.execute("BEGIN IMMEDIATE")

        current_time = get_current_time()

        slot = connection.execute(
            """
            SELECT examination_slots.*, examinations.status AS exam_status,
                   examinations.booking_start, examinations.booking_end
            FROM examination_slots
            JOIN examinations
                ON examination_slots.exam_id = examinations.exam_id
            WHERE examination_slots.slot_id = ?
            """,
            (slot_id,)
        ).fetchone()

        if not slot:
            flash("Slot not found.")

        elif slot["status"] != "available":
            flash("This slot is not available.")

        elif slot["exam_status"] != "booking_open":
            flash("Booking is not open for this examination.")

        elif not (slot["booking_start"] <= current_time <= slot["booking_end"]):
            flash("The booking window is currently closed.")

        else:
            duplicate = connection.execute(
                """
                SELECT bookings.booking_id
                FROM bookings
                JOIN examination_slots
                    ON bookings.slot_id = examination_slots.slot_id
                WHERE bookings.student_id = ?
                AND examination_slots.exam_id = ?
                AND bookings.status = 'booked'
                """,
                (session["user_id"], slot["exam_id"])
            ).fetchone()

            booked_count = connection.execute(
                """
                SELECT COUNT(*) FROM bookings
                WHERE slot_id = ? AND status = 'booked'
                """,
                (slot_id,)
            ).fetchone()[0]

            if duplicate:
                flash("You already have an active booking for this examination.")

            elif booked_count >= slot["capacity"]:
                connection.execute(
                    """
                    UPDATE examination_slots
                    SET status = 'full'
                    WHERE slot_id = ?
                    """,
                    (slot_id,)
                )

                flash("This slot is full.")

            else:
                connection.execute(
                    """
                    INSERT INTO bookings (slot_id, student_id, status, booked_at)
                    VALUES (?, ?, 'booked', CURRENT_TIMESTAMP)
                    """,
                    (slot_id, session["user_id"])
                )

                if booked_count + 1 >= slot["capacity"]:
                    connection.execute(
                        """
                        UPDATE examination_slots
                        SET status = 'full'
                        WHERE slot_id = ?
                        """,
                        (slot_id,)
                    )

                flash("Examination slot booked successfully.")

        connection.commit()

    except Exception as error:
        connection.rollback()
        flash("Booking failed: " + str(error))

    finally:
        connection.close()

    return redirect(url_for("student_bookings"))


@app.route("/student/bookings")
@role_required("student")
def student_bookings():
    connection = get_db_connection()

    bookings = connection.execute(
        """
        SELECT bookings.*, examinations.exam_name,
               courses.course_code,
               examination_slots.start_time,
               examination_slots.end_time,
               examiner.full_name AS examiner_name
        FROM bookings
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        JOIN courses ON examinations.course_id = courses.course_id
        JOIN users AS examiner
            ON examination_slots.examiner_id = examiner.user_id
        WHERE bookings.student_id = ?
        ORDER BY bookings.booking_id DESC
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    return render_template("bookings.html", bookings=bookings)


@app.route("/student/bookings/<int:booking_id>/cancel", methods=["POST"])
@role_required("student")
def cancel_booking(booking_id):
    connection = get_db_connection()

    booking = connection.execute(
        """
        SELECT bookings.*, examination_slots.slot_id,
               examination_slots.capacity, examination_slots.status AS slot_status,
               examinations.booking_end
        FROM bookings
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        WHERE bookings.booking_id = ?
        AND bookings.student_id = ?
        """,
        (booking_id, session["user_id"])
    ).fetchone()

    if not booking:
        flash("Booking not found.")

    elif booking["status"] != "booked":
        flash("This booking cannot be cancelled.")

    elif get_current_time() > booking["booking_end"]:
        flash("The booking cancellation window has closed.")

    else:
        connection.execute(
            """
            UPDATE bookings
            SET status = 'cancelled', cancelled_at = CURRENT_TIMESTAMP
            WHERE booking_id = ?
            """,
            (booking_id,)
        )

        # Make a previously full slot available again
        if booking["slot_status"] == "full":
            connection.execute(
                """
                UPDATE examination_slots
                SET status = 'available'
                WHERE slot_id = ?
                """,
                (booking["slot_id"],)
            )

        connection.commit()
        flash("Booking cancelled successfully.")

    connection.close()

    return redirect(url_for("student_bookings"))


@app.route("/student/results")
@role_required("student")
def student_results():
    connection = get_db_connection()

    results = connection.execute(
        """
        SELECT evaluations.*, examinations.exam_name, examinations.exam_type,
               examinations.total_marks, courses.course_code, courses.course_name,
               examiner.full_name AS examiner_name, examination_slots.start_time,
               examination_slots.end_time
        FROM evaluations
        JOIN bookings ON evaluations.booking_id = bookings.booking_id
        JOIN examination_slots
            ON bookings.slot_id = examination_slots.slot_id
        JOIN examinations
            ON examination_slots.exam_id = examinations.exam_id
        JOIN courses ON examinations.course_id = courses.course_id
        JOIN users AS examiner
            ON evaluations.examiner_id = examiner.user_id
        WHERE bookings.student_id = ?
        AND evaluations.is_published = 1
        ORDER BY evaluations.submitted_at DESC
        """,
        (session["user_id"],)
    ).fetchall()

    # Add criterion-wise marks expected by results.html.
    result_rows = []
    for result in results:
        result_data = dict(result)
        result_data["scores"] = connection.execute(
            """
            SELECT examination_rubrics.criterion_name,
                   examination_rubrics.criterion_description,
                   examination_rubrics.max_marks,
                   evaluation_scores.marks_awarded
            FROM evaluation_scores
            JOIN examination_rubrics
                ON evaluation_scores.rubric_id = examination_rubrics.rubric_id
            WHERE evaluation_scores.evaluation_id = ?
            ORDER BY examination_rubrics.rubric_id
            """,
            (result["evaluation_id"],)
        ).fetchall()
        result_rows.append(result_data)

    connection.close()
    return render_template("results.html", results=result_rows)


# --------------------------------------------------
# RUN THE APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=False)
