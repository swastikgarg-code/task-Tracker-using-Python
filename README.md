# Task & Productivity Tracking System

A simple desktop-based Task & Productivity Tracking System developed using Python. This application helps users organize daily tasks, manage priorities, track progress, and analyze productivity through charts.

## Project Information

| Detail | Information |
|---|---|
| Project Name | Task & Productivity Tracking System |
| Student Name | Swastik |
| Roll Number | 2601420005 |
| University | K.R. Mangalam University |
| Course | B.Tech CSE (Data Science) |
| Semester | 1st Semester |
| Subject | Python Programming |
| Faculty | Pankaj Agarwal |
| Programming Language | Python |
| Operating System | Windows 11 |

## Features

- **Task Management:** Add, view, edit and delete tasks.
- **Task Categories:** Organize tasks into different categories.
- **Priority Management:** Set Low, Medium and High priorities.
- **Task Status:** Track pending, in-progress and completed tasks.
- **Search Tasks:** Quickly find tasks.
- **Data Storage:** Save task information using JSON.
- **Productivity Analysis:** Analyze task completion and progress.
- **Data Visualization:** Generate charts using Matplotlib.
- **User Interface:** Simple dark-themed graphical interface using Tkinter.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Tkinter | Graphical User Interface |
| Pandas | Data analysis |
| Matplotlib | Charts and visualization |
| JSON | Data storage |
| pathlib | File and folder handling |
| datetime | Date and time operations |
| unittest | Automated testing |

## Project Folder Structure

```text
Task_Productivity_Tracker/
│
├── main.py
├── task_manager.py
├── analysis.py
├── tasks.json
├── requirements.txt
├── README.md
├── run_app.bat
├── run_tests.bat
│
├── tests/
│   └── test_task_manager.py
│
├── charts/
│
└── screenshots/
```

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Folder

```bash
cd Task_Productivity_Tracker
```

### Step 3: Create a Virtual Environment

```bash
py -m venv .venv
```

### Step 4: Install Required Libraries

```bash
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
.\.venv\Scripts\python.exe main.py
```

## Required Libraries

The project uses the following external Python libraries:

```text
pandas
matplotlib
```

Tkinter, JSON, pathlib, datetime and unittest are included in Python's standard library.

## Running Tests

To execute the unit tests, run:

```bash
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Learning Outcomes

Through this project, I learned:

- Python programming fundamentals.
- GUI development using Tkinter.
- File handling and JSON data storage.
- Modular programming.
- Data analysis using Pandas.
- Data visualization using Matplotlib.
- Exception handling.
- Unit testing.
- Project development and documentation using GitHub.

## Future Improvements

- User login and authentication.
- Task reminders and notifications.
- Calendar integration.
- Export productivity reports to PDF.
- Improved task filtering and sorting.
- Cloud-based data storage.

## Academic Purpose

This project was developed as part of the **Python Programming** subject assignment for the first semester of B.Tech CSE (Data Science) at K.R. Mangalam University.

## Author

**Swastik**  
B.Tech CSE (Data Science) – 1st Semester  
K.R. Mangalam University

---

*Thank you for visiting this project!*
