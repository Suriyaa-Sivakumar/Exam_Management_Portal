# Examination Management Portal (EMP)
## Complete Project Documentation

**Course:** Modern Application Development I (MAD-I)  
**Program:** IIT Madras BS Degree Programme in Data Science and Applications  
**Project Type:** Web Application  
**Project Name:** Examination Management Portal (EMP)

---

# 1. Introduction

## 1.1 About the Project

The Examination Management Portal (EMP) is a web-based application developed to simplify the management of examinations in an educational institution.

In a traditional examination management process, administrators, examiners and students may need to coordinate examination schedules, examiner assignments, student registrations, examination slots and evaluation results through separate processes.

Managing these activities manually can lead to difficulties such as scheduling conflicts, duplicate bookings, inefficient communication and difficulty maintaining examination records.

The Examination Management Portal provides a common platform where these activities can be managed.

The application has three main user roles:

1. Administrator
2. Examiner
3. Student

Each role has access to specific functionalities based on its responsibilities.

## 1.2 Project Objectives

The main objectives are:

- To develop a web-based examination management system.
- To provide separate access for administrators, examiners and students.
- To allow administrators to manage courses and examinations.
- To provide a system for examiner registration and approval.
- To allow administrators to assign examiners to examinations.
- To allow examiners to create and manage examination slots.
- To allow students to book available examination slots.
- To prevent duplicate active bookings and slot overbooking.
- To provide rubric-based examination evaluation.
- To store and display examination results.
- To maintain examination and booking records in a database.

## 1.3 Scope

The application focuses on managing the examination process from examination creation to result publication.

The main workflow is:

**Administrator creates examination → Examiner is assigned → Examiner creates slots → Student books a slot → Examiner evaluates student → Result is published.**

The system is intended for academic demonstration and learning purposes.

---

# 2. Users and Their Responsibilities

The application has three primary user roles.

## 2.1 Administrator

The administrator is responsible for managing the overall examination process.

Main responsibilities:

- Log in to the administrator account.
- Access the administrator dashboard.
- Create and manage courses.
- Create and manage examinations.
- Configure examination evaluation rubrics.
- Review examiner registrations.
- Approve or reject examiner accounts.
- Assign examiners to examinations.
- View examination bookings.

The administrator controls the setup and organization of examinations.

## 2.2 Examiner

An examiner is responsible for conducting and evaluating assigned examinations.

Main responsibilities:

- Register for an examiner account.
- Provide examiner profile information.
- Wait for administrator approval.
- Log in after approval.
- View assigned examinations.
- Create examination slots.
- Edit or manage examination slots.
- View students who have booked their slots.
- Evaluate students using the examination rubric.
- Enter marks and remarks.
- Publish results.

Examiner access is subject to administrator approval.

## 2.3 Student

A student uses the portal to explore and participate in available examinations.

Main responsibilities:

- Register for a student account.
- Log in to the application.
- View the student dashboard.
- Browse available examinations.
- View examination information.
- Check available examination slots.
- Book an examination slot.
- Cancel a booking where permitted.
- View booking history.
- View published examination results.

---

# 3. Technology Stack

The application uses a simple web development technology stack.

## 3.1 Python

Python is used for the backend logic of the application.

It handles:

- User authentication.
- Form processing.
- Application workflows.
- Database operations.
- Examination management.
- Slot management.
- Booking operations.
- Evaluation and result handling.

## 3.2 Flask

Flask is the Python web framework used to build the application.

It handles:

- URL routing.
- HTTP requests and responses.
- Rendering HTML templates.
- Processing submitted forms.
- Managing application sessions.
- Connecting the frontend with backend functionality.

Flask is lightweight and suitable for developing a small web application.

## 3.3 SQLite

SQLite is used as the database management system.

It stores application information in a local database file.

The application accesses SQLite through Python's built-in `sqlite3` module.

The database stores information such as:

- User accounts.
- Examiner profiles.
- Courses.
- Examinations.
- Evaluation rubrics.
- Examiner assignments.
- Examination slots.
- Student bookings.
- Evaluations.
- Evaluation scores.

## 3.4 HTML

HTML is used to create the structure of the application's web pages.

Examples include:

- Login pages.
- Registration pages.
- Dashboards.
- Examination listings.
- Booking pages.
- Evaluation forms.
- Result pages.

## 3.5 CSS

CSS is used to control the visual appearance of the application.

It provides:

- Page layouts.
- Colours.
- Spacing.
- Typography.
- Form styling.
- Navigation styling.
- Dashboard presentation.

## 3.6 Jinja2

Jinja2 is the template engine used with Flask.

It allows dynamic data to be displayed inside HTML templates.

For example, examination details retrieved from the database can be displayed dynamically on a page.

---

# 4. System Architecture

The application follows a simple client-server structure.

## 4.1 Architecture Overview

The system has three main parts:

1. Frontend
2. Backend
3. Database

### Frontend

The frontend consists of HTML templates styled using CSS.

Users interact with the application through a web browser.

### Backend

The backend is implemented using Python and Flask.

It receives user requests, processes the required operations and communicates with the database.

### Database

SQLite stores the application's information.

The backend retrieves information from and saves information to the database.

## 4.2 Application Flow

The general application flow is:

1. A user opens the application in a browser.
2. The user accesses a page or submits a form.
3. The request is received by the Flask application.
4. Flask processes the request.
5. If database information is required, the backend executes the appropriate SQL query.
6. SQLite returns the requested information or confirms the database operation.
7. Flask renders the appropriate HTML template or redirects the user.
8. The browser displays the response.

## 4.3 Architecture Diagram

```text
+------------------------------+
|          User                |
|   Admin / Examiner / Student |
+---------------+--------------+
                |
                v
+------------------------------+
|         Web Browser          |
|          HTML / CSS          |
+---------------+--------------+
                |
                v
+------------------------------+
|        Flask Backend         |
|                              |
| - URL Routing                |
| - Authentication             |
| - Form Processing            |
| - Application Logic          |
| - Role-based Access          |
+---------------+--------------+
                |
                v
+------------------------------+
|       database.py            |
|     Python sqlite3 Module    |
+---------------+--------------+
                |
                v
+------------------------------+
|        SQLite Database       |
|                              |
| - Users                      |
| - Courses                    |
| - Examinations                |
| - Slots                      |
| - Bookings                   |
| - Evaluations                |
+------------------------------+
```

---

# 5. Project Directory Structure

The main project files and their responsibilities are described below.

| File or Directory | Responsibility |
|---|---|
| `app.py` | Main Flask application containing application routes and backend functionality. |
| `database.py` | Database connection and database-related helper functionality. |
| `schema.sql` | SQL statements defining the database structure. |
| `init_db.py` | Database initialisation and related setup operations. |
| `create_admin.py` | Utility for creating an administrator account. |
| `database/` | Stores the SQLite database file. |
| `database/emp.db` | Main application database. |
| `templates/` | Contains HTML templates rendered by Flask. |
| `static/` | Contains CSS and other static frontend files. |
| `tests/` | Contains automated application tests. |
| `tests/test_portal.py` | Main test file for portal functionality. |
| `README.md` | Project introduction and setup instructions. |
| `PROJECT_DOCUMENTATION.md` | Detailed technical and functional documentation. |
| `VIVA_PREPARATION.md` | Viva preparation material. |

The exact directory may contain additional supporting files.

---

# 6. Database Design

## 6.1 Database Overview

The application uses SQLite to store its information.

The database file is:

```text
database/emp.db
```

The database schema is maintained in:

```text
schema.sql
```

The application uses ten main database tables.

## 6.2 Database Tables

### 1. users

Stores the basic account information of users.

It supports the three main roles:

- Admin
- Examiner
- Student

Typical information includes:

- User ID.
- Name.
- Email.
- Password hash.
- User role.
- Account-related information.

Passwords should be stored as hashes rather than plain text.

### 2. examiner_profiles

Stores additional information about examiner accounts.

It supports the examiner registration and approval process.

Information includes examiner profile details and approval status.

### 3. courses

Stores the courses associated with examinations.

A course can have multiple examinations.

Example:

- Course Code: CS101
- Course Name: Introduction to Programming

### 4. examinations

Stores examination information.

Information includes:

- Examination title.
- Associated course.
- Examination type.
- Duration.
- Maximum marks.
- Examination description and other examination details.

### 5. examination_rubrics

Stores the evaluation criteria associated with examinations.

Each examination can have multiple evaluation criteria.

For example, a programming examination may use:

| Evaluation Criterion | Maximum Marks |
|---|---:|
| Problem Understanding | 20 |
| Program Logic | 30 |
| Code Implementation | 30 |
| Output and Explanation | 20 |
| **Total** | **100** |

### 6. examiner_examinations

Stores the relationship between examiners and examinations.

It records which examiners are assigned to which examinations.

This allows an examiner to be assigned to one or more examinations, subject to the application's rules.

### 7. examination_slots

Stores the examination slots created by examiners.

A slot represents an available examination date and time.

Students can book available slots.

### 8. bookings

Stores student examination bookings.

It connects students with examination slots.

It is used to maintain booking information and booking status.

### 9. evaluations

Stores the overall evaluation information for a student's examination.

It connects an examination booking with its evaluation.

### 10. evaluation_scores

Stores marks awarded for individual evaluation rubric criteria.

For example, a student may receive separate marks for problem understanding, program logic, implementation and output.

## 6.3 Database Relationships

The main relationships are:

- A user can have an examiner profile when the user has the examiner role.
- A course can have multiple examinations.
- An examination can have multiple evaluation rubrics.
- An examiner can be assigned to examinations through `examiner_examinations`.
- An examiner can create multiple examination slots.
- A student can make bookings for examination slots.
- A booking can be associated with an evaluation.
- An evaluation can contain multiple evaluation scores.

The database uses primary keys and foreign keys to maintain relationships between records.

---

# 7. Functional Modules

## 7.1 Authentication Module

The authentication module manages user registration and login.

Main operations:

- Register a new user.
- Validate login details.
- Verify stored password hashes.
- Maintain the user's login session.
- Identify the user's role.
- Restrict pages based on login status and role.

The system uses separate access permissions for administrators, examiners and students.

## 7.2 Administrator Module

The administrator module manages examination-related configuration.

Its functions include:

- Managing courses.
- Managing examinations.
- Creating examination rubrics.
- Approving examiner registrations.
- Assigning examiners.
- Viewing bookings.

This module provides the administrative control required to organise examinations.

## 7.3 Examiner Module

The examiner module handles examination slot management and student evaluation.

The examiner must first register and receive administrator approval.

After approval, the examiner can access assigned examinations.

The examiner can then:

1. View assigned examinations.
2. Create available slots.
3. Manage examination slots.
4. View booked students.
5. Evaluate students.
6. Enter marks and remarks.
7. Publish results.

## 7.4 Student Module

The student module provides access to examination participation features.

The student can:

1. Register and log in.
2. Browse examinations.
3. View examination information.
4. View available slots.
5. Book a slot.
6. Cancel a booking where permitted.
7. View booking history.
8. View published results.

## 7.5 Booking Module

The booking module manages student reservations for examination slots.

The application is designed to prevent:

- Duplicate active bookings by a student for the same slot.
- Booking beyond a slot's available capacity.
- Invalid booking operations.

Slot availability must be checked before a booking is accepted.

## 7.6 Evaluation Module

The evaluation module allows examiners to evaluate students using predefined rubrics.

The examiner enters marks for each evaluation criterion.

The application stores:

- Evaluation information.
- Individual criterion scores.
- Marks and remarks.
- Result publication information.

The student can access the result after it has been published.

---

# 8. Main Application Workflows

## 8.1 Examiner Registration and Approval

1. The examiner opens the registration page.
2. The examiner submits the required details.
3. The application creates the user account and examiner profile.
4. The examiner account remains pending approval.
5. The administrator reviews the registration.
6. The administrator approves or rejects the examiner.
7. An approved examiner can log in and use examiner features.

## 8.2 Course and Examination Creation

1. The administrator logs in.
2. The administrator opens the course management section.
3. The administrator creates a course.
4. The administrator creates an examination under the relevant course.
5. The administrator enters examination details.
6. The administrator configures evaluation rubrics.
7. The examination becomes available for the subsequent assignment and scheduling workflow.

## 8.3 Examiner Assignment

1. The administrator selects an examination.
2. The administrator selects an approved examiner.
3. The application records the assignment.
4. The assigned examination becomes visible to the examiner.

## 8.4 Examination Slot Creation

1. The examiner logs in.
2. The examiner views assigned examinations.
3. The examiner selects an examination.
4. The examiner creates an examination slot.
5. The application validates the slot information.
6. The slot is saved in the database.
7. The slot can be displayed to eligible students.

The application includes checks intended to prevent conflicting slot schedules.

## 8.5 Student Booking

1. The student logs in.
2. The student browses available examinations.
3. The student selects an examination.
4. The student views available slots.
5. The student selects a suitable slot.
6. The application checks the slot's availability and booking rules.
7. If the booking is valid, it is saved in the database.
8. The student can view the booking in booking history.

## 8.6 Student Evaluation

1. The examiner opens the assigned examination.
2. The examiner views the booked students.
3. The examiner selects a student for evaluation.
4. The application displays the configured evaluation criteria.
5. The examiner enters marks for each criterion.
6. The examiner enters remarks where applicable.
7. The evaluation is saved.
8. The examiner publishes the result.
9. The student can view the published result.

---

# 9. Validation and Security

The application includes validation and security-related mechanisms appropriate for its scope.

## 9.1 Password Handling

Passwords are stored using password hashing rather than being stored directly as plain text.

During login, the submitted password is checked against the stored password hash.

## 9.2 Session Management

Flask sessions are used to maintain the login state of users.

The application uses session information to identify logged-in users and control access to role-specific pages.

## 9.3 Role-based Access

The application separates administrator, examiner and student functionality.

Users should only access pages and operations permitted for their role.

## 9.4 Form Protection

The application includes session-based CSRF token handling for protected form submissions.

This helps prevent unauthorised cross-site form submissions.

## 9.5 Database Validation

Database constraints and application-level checks are used to maintain data consistency.

Examples include:

- Checking whether a user account already exists.
- Checking booking availability.
- Preventing duplicate active bookings.
- Checking examination slot conflicts.
- Validating examination and slot information.
- Maintaining relationships between related database records.

---

# 10. Database Initialisation and Migration

## 10.1 Initialisation

The database is initialised using the project's database setup scripts.

The schema is defined in `schema.sql`.

The initialisation process creates the required tables when they do not already exist.

## 10.2 Migration

When the database structure changes during development, an existing database may need to be updated.

Creating a table with `CREATE TABLE IF NOT EXISTS` does not automatically add new columns to an existing table.

Therefore, migration logic is required when an existing database must be updated.

The project includes migration-related handling for the examination database structure.

A backup should be created before performing migration operations.

---

# 11. Installation and Execution

## 11.1 Requirements

- Python 3.10 or later recommended.
- Flask.
- SQLite support through Python's built-in `sqlite3` module.
- A modern web browser.
- PyCharm or another Python IDE.

## 11.2 Setup

Open the project directory in the IDE.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install Flask:

```bash
pip install Flask
```

If a `requirements.txt` file is available, install the dependencies using:

```bash
pip install -r requirements.txt
```

## 11.3 Initialise the Database

```bash
python init_db.py
```

## 11.4 Create an Administrator Account

```bash
python create_admin.py
```

Follow the instructions displayed by the script.

## 11.5 Run the Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

# 12. Testing

Testing is important to ensure that the application behaves correctly.

The project contains automated tests in:

```text
tests/test_portal.py
```

Run the test suite using:

```bash
python -m unittest discover -s tests -v
```

## 12.1 Important Areas to Test

| Area | Expected Behaviour |
|---|---|
| Registration | Valid user details create an account. |
| Login | Valid credentials allow access. |
| Invalid Login | Incorrect credentials are rejected. |
| Role Access | Users cannot access unauthorised role-specific pages. |
| Examiner Approval | Pending examiners cannot use approved examiner features. |
| Course Management | Administrators can manage courses. |
| Examination Management | Administrators can create and manage examinations. |
| Examiner Assignment | Approved examiners can be assigned to examinations. |
| Slot Management | Examiners can manage valid examination slots. |
| Slot Conflict | Conflicting slot schedules are rejected. |
| Student Booking | Students can book available slots. |
| Duplicate Booking | Duplicate active bookings are prevented. |
| Slot Capacity | Bookings cannot exceed the available capacity. |
| Evaluation | Examiners can enter evaluation scores. |
| Result Publication | Published results become visible to students. |

Automated test results should be taken from the actual test execution log rather than assumed from the presence of a test file.

## 12.2 Manual Testing

Manual testing should include the complete application workflow:

1. Create an administrator account.
2. Register an examiner.
3. Approve the examiner.
4. Register a student.
5. Create a course.
6. Create an examination.
7. Configure the evaluation rubric.
8. Assign the examiner.
9. Create examination slots.
10. Log in as the student.
11. Book an available slot.
12. Log in as the examiner.
13. Evaluate the student.
14. Publish the result.
15. Log in as the student and verify the result.

Testing should be performed using a separate database or a backed-up copy when possible.

---

# 13. Limitations

The project is designed as an academic web application and has some limitations.

- It uses a local SQLite database rather than a central database server.
- It is intended for local academic demonstration and is not configured as a production deployment.
- It does not represent a complete enterprise-level examination management system.
- Its functionality is limited to the modules implemented in the project.
- It does not include a dedicated mobile application.
- It does not include a large-scale distributed deployment.

These limitations are acceptable within the intended academic project scope.

---

# 14. Future Enhancements

Possible future improvements include:

- Email notifications for booking confirmations and examination updates.
- Improved examination analytics.
- Exporting examination reports.
- More advanced examination scheduling.
- Additional student performance reports.
- Improved administrative dashboards.
- Deployment on a hosted server.
- Additional security and backup mechanisms.

These are possible future enhancements and are not necessarily part of the current implementation.

---

# 15. Conclusion

The Examination Management Portal provides a structured way to manage examination-related activities through a single web application.

It brings together administrators, examiners and students through role-based functionality.

The application supports course and examination management, examiner approval and assignment, examination slot creation, student booking, rubric-based evaluation and result publication.

The project demonstrates the practical use of Python, Flask, SQLite, HTML, CSS and Jinja2 in developing a database-driven web application.

It also provides practical experience in web development, database design, SQL operations, form handling, authentication, session management and application testing.

---

# 16. Academic Project Information

| Field | Details |
|---|---|
| Project Name | Examination Management Portal (EMP) |
| Course | Modern Application Development I (MAD-I) |
| Institution | Indian Institute of Technology Madras |
| Programme | BS Degree Programme in Data Science and Applications |
| Backend | Python and Flask |
| Database | SQLite |
| Frontend | HTML and CSS |
| Template Engine | Jinja2 |
| Repository | [Exam-Portal-MAD1-25f2009210](https://github.com/25f2009210-SURIYAA-SIVAKUMAR/Exam-Portal-MAD1-25f2009210) |

---

*End of Project Documentation.*