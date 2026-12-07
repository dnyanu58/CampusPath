# CampusPath – Student Career Guidance and Placement Preparation Portal

## About the Project

CampusPath is a web-based student career guidance and placement preparation platform developed using Python Flask and SQLite.

The application helps students identify their skill gaps, choose career goals, follow personalized learning roadmaps, access study materials, take online tests, and track their learning progress.

## Key Features

### Student Module
- Student registration and secure login
- Student profile management
- Career goal selection
- Automatic skill gap analysis
- Personalized career learning roadmap
- Roadmap progress tracking
- Access to recommended study notes
- Online tests with automatic evaluation
- Test recommendations based on skill gaps
- Performance reports and progress charts

### Admin Module
- Admin login
- Student management
- Study notes management
- Online test management
- Question management
- Test difficulty management
- Recent student overview

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database |
| HTML5 | Web page structure |
| CSS3 | Styling |
| Bootstrap | Responsive interface |
| JavaScript | Interactive features |

## Project Structure

```text
CampusPath/
│
├── app.py
├── database.py
├── skill_analyzer.py
├── roadmap.py
├── create_admin.py
├── main.py
│
├── static/
│   └── style.css
│
├── templates/
│   ├── admin/
│   ├── auth/
│   ├── student/
│   ├── base.html
│   └── dashboard.html
│
└── campuspath.db
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/dnyanu58/CampusPath.git
```

### 2. Open the Project Folder

```bash
cd CampusPath
```

### 3. Install Required Packages

```bash
pip install flask
```

### 4. Configure the Flask Secret Key

For Windows PowerShell:

```powershell
$env:CAMPUSPATH_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Run the Application

```bash
python app.py
```

### 6. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

## Database

CampusPath uses SQLite to store student profiles, career goals, learning roadmaps, study notes, tests, questions, and test attempts.

The database is created automatically when the application starts.

## Project Objective

The main objective of CampusPath is to provide students with a structured and personalized approach to career preparation by identifying skill gaps and recommending learning activities.

## Future Enhancements

- AI-powered career recommendations
- Resume analysis
- Job and internship recommendations
- Additional programming practice tests
- Advanced learning analytics

## Developer

**Project Name:** CampusPath

**GitHub Repository:** https://github.com/dnyanu58/CampusPath

**Developed Using:** Python, Flask, SQLite, HTML, CSS and Bootstrap