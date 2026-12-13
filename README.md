# Examination Management Portal (EMP)

A web-based Examination Management Portal developed as part of the **Modern Application Development I (MAD-I)** project for the IIT Madras BS Degree Program in Data Science and Applications.

The application provides a platform for administrators, examiners and students to manage examinations, examiner assignments, examination slots, bookings and evaluation results.

## 1. Project Overview

The Examination Management Portal simplifies the process of organising and conducting examinations.

It provides three types of user accounts:

- **Admin:** Manages courses, examinations, examiners, examiner assignments and examination-related activities.
- **Examiner:** Manages assigned examination slots, views booked students and evaluates student performance.
- **Student:** Explores available examinations, books examination slots, views booking history and checks published results.

The application uses a Flask backend and an SQLite database to store and manage application data.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Web Framework | Flask |
| Database | SQLite |
| Database Access | Python `sqlite3` |
| Frontend | HTML, CSS |
| Template Engine | Jinja2 |
| Development Environment | PyCharm |

## 3. Main Features

### Admin

- Admin login and dashboard.
- Manage courses.
- Create and manage examinations.
- Define examination evaluation rubrics.
- Review and approve examiner registrations.
- Assign examiners to examinations.
- View examination bookings.

### Examiner

- Examiner registration and login.
- Examiner approval by the administrator.
- View assigned examinations.
- Create and manage examination time slots.
- View students who have booked examination slots.
- Evaluate students using examination rubrics.
- Save marks and remarks.
- Publish examination results.

### Student

- Student registration and login.
- Student dashboard.
- Browse available examinations.
- View examination details.
- View available examination slots.
- Book examination slots.
- Cancel bookings where permitted.
- View booking history.
- View published examination results.

## 4. Database

The application uses SQLite for persistent data storage.

The database contains the following main tables:

| Table | Purpose |
|---|---|
| `users` | Stores user accounts and roles. |
| `examiner_profiles` | Stores examiner profile information and approval status. |
| `courses` | Stores course information. |
| `examinations` | Stores examination details. |
| `examination_rubrics` | Stores evaluation criteria and maximum marks. |
| `examiner_examinations` | Stores examiner-to-examination assignments. |
| `examination_slots` | Stores examination date, time and slot information. |
| `bookings` | Stores student examination bookings. |
| `evaluations` | Stores overall examination evaluation information. |
| `evaluation_scores` | Stores marks awarded for individual rubric criteria. |

The database schema is maintained in `schema.sql`.

## 5. Project Structure

The project contains the following main files and directories:

```text
Exam-Portal-MAD1-25f2009210/
│
├── app.py
├── database.py
├── schema.sql
├── init_db.py
├── create_admin.py
│
├── database/
│   └── emp.db
│
├── templates/
│   └── HTML templates
│
├── static/
│   └── CSS and static files
│
├── tests/
│   └── test_portal.py
│
├── README.md
└── PROJECT_DOCUMENTATION.md


```

Additional documentation and supporting files may also be present in the project directory.

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later recommended.
- pip package manager.
- A web browser.
- An IDE such as PyCharm or Visual Studio Code.

### Step 1: Open the Project

Extract the project folder and open it in your preferred Python IDE.

### Step 2: Create a Virtual Environment

Run the following command in the project terminal:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

Install Flask:

```bash
pip install Flask
```

If the project contains a `requirements.txt` file, install all listed dependencies using:

```bash
pip install -r requirements.txt
```

### Step 4: Initialize the Database

Run:

```bash
python init_db.py
```

This initialises the database using the project schema and its database initialisation logic.

If the project already contains application data, take a backup before running database maintenance or migration operations.

### Step 5: Create an Administrator Account

Run:

```bash
python create_admin.py
```

Follow the instructions displayed in the terminal.

### Step 6: Start the Application

Run:

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## 7. How to Use the Application

1. Start the Flask application.
2. Open the application in a web browser.
3. Log in using an existing account or register as a student or examiner.
4. An administrator must approve examiner registrations before examiner access is permitted.
5. The administrator creates courses and examinations, defines rubrics and assigns examiners.
6. Examiners create examination slots for their assigned examinations.
7. Students browse examinations and book available slots.
8. Examiners evaluate students and enter marks using the configured rubrics.
9. Published results become available to students.

The actions available to a user depend on their assigned role.


## 8. Important Notes

- The application uses SQLite, so the database is stored locally as a file.
- The database file is separate from the Python source code.
- User accounts and application records are stored in the database.
- If the database file is not included in a project copy, initialize a new database before using the application.
- Do not share administrator passwords or private demonstration credentials in a public repository.
- Back up the database before performing database migrations or manual changes.

## 9. Academic Information

**Project:** Examination Management Portal (EMP)  
**Course:** Modern Application Development I (MAD-I)  
**Program:** IIT Madras BS Degree Program in Data Science and Applications  
**Project Repository:** [GitHub Repository](https://github.com/25f2009210-SURIYAA-SIVAKUMAR/Exam-Portal-MAD1-25f2009210)

---

*This project was developed for academic learning and demonstration purposes as part of the MAD-I course.*