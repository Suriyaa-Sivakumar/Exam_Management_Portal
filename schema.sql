-- Examination Management Portal (EMP)
-- Canonical schema aligned with the supplied SQLite database.
-- Tables are created programmatically by database.py / init_db.py.

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'examiner', 'student')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS examiner_profiles (
    examiner_id INTEGER PRIMARY KEY,
    qualification TEXT NOT NULL,
    specialization TEXT NOT NULL,
    experience_years INTEGER NOT NULL DEFAULT 0,
    approval_status TEXT NOT NULL DEFAULT 'pending' CHECK(approval_status IN ('pending', 'approved', 'rejected')),
    FOREIGN KEY (examiner_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code TEXT UNIQUE NOT NULL,
    course_name TEXT NOT NULL,
    description TEXT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS examinations (
    exam_id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id INTEGER NOT NULL,
    exam_name TEXT NOT NULL,
    exam_type TEXT NOT NULL DEFAULT 'Regular',
    description TEXT,
    duration_minutes INTEGER NOT NULL,
    total_marks REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft', 'slot_creation', 'booking_open', 'closed', 'completed')),
    slot_creation_start TEXT NOT NULL,
    slot_creation_end TEXT NOT NULL,
    booking_start TEXT NOT NULL,
    booking_end TEXT NOT NULL,
    exam_start TEXT NOT NULL,
    exam_end TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (course_id) REFERENCES courses (course_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS examination_rubrics (
    rubric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER NOT NULL,
    criterion_name TEXT NOT NULL,
    criterion_description TEXT,
    max_marks REAL NOT NULL,
    FOREIGN KEY (exam_id) REFERENCES examinations (exam_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS examiner_examinations (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    examiner_id INTEGER NOT NULL,
    exam_id INTEGER NOT NULL,
    FOREIGN KEY (examiner_id) REFERENCES users (user_id) ON DELETE CASCADE,
    FOREIGN KEY (exam_id) REFERENCES examinations (exam_id) ON DELETE CASCADE,
    UNIQUE(examiner_id, exam_id)
);

CREATE TABLE IF NOT EXISTS examination_slots (
    slot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER NOT NULL,
    examiner_id INTEGER NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'available' CHECK(status IN ('available', 'full', 'cancelled', 'completed')),
    FOREIGN KEY (exam_id) REFERENCES examinations (exam_id) ON DELETE CASCADE,
    FOREIGN KEY (examiner_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'booked' CHECK(status IN ('booked', 'cancelled', 'completed')),
    booked_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    cancelled_at TEXT,
    FOREIGN KEY (slot_id) REFERENCES examination_slots (slot_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evaluations (
    evaluation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER UNIQUE NOT NULL,
    examiner_id INTEGER NOT NULL,
    total_marks_awarded REAL NOT NULL DEFAULT 0.0,
    remarks TEXT,
    is_published INTEGER NOT NULL DEFAULT 0 CHECK(is_published IN (0, 1)),
    submitted_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (booking_id) REFERENCES bookings (booking_id) ON DELETE CASCADE,
    FOREIGN KEY (examiner_id) REFERENCES users (user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evaluation_scores (
    score_id INTEGER PRIMARY KEY AUTOINCREMENT,
    evaluation_id INTEGER NOT NULL,
    rubric_id INTEGER NOT NULL,
    marks_awarded REAL NOT NULL,
    FOREIGN KEY (evaluation_id) REFERENCES evaluations (evaluation_id) ON DELETE CASCADE,
    FOREIGN KEY (rubric_id) REFERENCES examination_rubrics (rubric_id) ON DELETE CASCADE,
    UNIQUE(evaluation_id, rubric_id)
);

CREATE TABLE IF NOT EXISTS booking_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    old_slot_id INTEGER,
    new_slot_id INTEGER,
    changed_by INTEGER NOT NULL,
    note TEXT,
    changed_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE,
    FOREIGN KEY (old_slot_id) REFERENCES examination_slots(slot_id) ON DELETE SET NULL,
    FOREIGN KEY (new_slot_id) REFERENCES examination_slots(slot_id) ON DELETE SET NULL,
    FOREIGN KEY (changed_by) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS examiner_reassignment_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_id INTEGER NOT NULL,
    old_examiner_id INTEGER NOT NULL,
    new_examiner_id INTEGER NOT NULL,
    changed_by INTEGER NOT NULL,
    changed_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (slot_id) REFERENCES examination_slots(slot_id) ON DELETE CASCADE,
    FOREIGN KEY (old_examiner_id) REFERENCES users(user_id),
    FOREIGN KEY (new_examiner_id) REFERENCES users(user_id),
    FOREIGN KEY (changed_by) REFERENCES users(user_id)
);

-- Indexes for common searches

CREATE INDEX IF NOT EXISTS idx_bookings_slot
ON bookings(slot_id);

CREATE INDEX IF NOT EXISTS idx_bookings_student
ON bookings(student_id);

CREATE INDEX IF NOT EXISTS idx_exams_course
ON examinations(course_id);

CREATE INDEX IF NOT EXISTS idx_slots_exam
ON examination_slots(exam_id);

CREATE INDEX IF NOT EXISTS idx_users_email
ON users(email);
