# Task & Productivity Tracking System

**Student:** Swastik  
**University:** K.R. Mangalam University  
**Programme:** B.Tech CSE (Data Science), 1st Semester  
**Roll No.:** 2601420005  
**Subject:** Python Programming  
**Theme:** Dark


## Project overview
A Python desktop application for creating, updating, deleting, searching and tracking tasks. It stores records in JSON, analyzes productivity with Pandas and creates charts with Matplotlib.

## Features
- Add, edit, delete and search tasks
- Categories: Study, Personal, Work, Health, Other
- Priorities: High, Medium, Low
- Statuses: Pending, In Progress, Completed
- Due date validation (`YYYY-MM-DD`)
- Persistent JSON storage
- Dashboard statistics and productivity charts
- Automated unit tests

## Requirements
- Windows 10/11 (or another OS with Python and Tkinter)
- Python 3.10 or newer
- VS Code recommended

## Setup on Windows
Open a terminal in this folder:

```powershell
py --version
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the application

```powershell
python main.py
```

## Run automated tests

```powershell
python -m unittest discover -s tests -v
```

## Data and charts
- Task records are stored in `tasks.json`.
- Generated charts are saved in `charts/`.
- Screenshots for the report can be saved in `screenshots/`.

## Date format
Enter due dates as `YYYY-MM-DD`, for example `2026-12-10`.

## Important note
The productivity trend chart uses the completion timestamp recorded when a task is marked Completed. If no task has been completed, the chart displays a helpful message.

## Project phases
1. Design and planning
2. Task implementation and JSON file storage
3. Productivity analysis and visualization
4. Testing and exception handling
5. Final report and demonstration
