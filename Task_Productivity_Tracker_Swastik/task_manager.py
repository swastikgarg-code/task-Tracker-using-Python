"""
Task data management for the Task & Productivity Tracking System.
Stores records in a JSON file and provides validated CRUD operations.
"""
import json
from datetime import datetime
from pathlib import Path


class TaskManager:
    """Create, read, update, delete, search and save task records."""

    CATEGORIES = ["Study", "Personal", "Work", "Health", "Other"]
    PRIORITIES = ["High", "Medium", "Low"]
    STATUSES = ["Pending", "In Progress", "Completed"]
    DATE_FORMAT = "%Y-%m-%d"

    def __init__(self, file_path="tasks.json"):
        self.file_path = Path(file_path)
        self.tasks = []
        self.load_tasks()

    @staticmethod
    def _now():
        return datetime.now().isoformat(timespec="seconds")

    @classmethod
    def validate_date(cls, date_text):
        """Return True only for a real date written as YYYY-MM-DD."""
        try:
            datetime.strptime(date_text, cls.DATE_FORMAT)
            return True
        except (ValueError, TypeError):
            return False

    @classmethod
    def validate_task_data(cls, title, category, priority, due_date, status):
        title = str(title).strip()
        if not title:
            raise ValueError("Task name cannot be empty.")
        if category not in cls.CATEGORIES:
            raise ValueError("Please select a valid category.")
        if priority not in cls.PRIORITIES:
            raise ValueError("Please select High, Medium or Low priority.")
        if status not in cls.STATUSES:
            raise ValueError("Please select a valid task status.")
        if not cls.validate_date(str(due_date).strip()):
            raise ValueError("Due date must be a valid date in YYYY-MM-DD format.")

    def load_tasks(self):
        """Load tasks from JSON. A missing file starts with an empty list."""
        if not self.file_path.exists():
            self.tasks = []
            self.save_tasks()
            return

        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("The JSON file must contain a list of tasks.")
            self.tasks = data
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"The task file contains invalid JSON: {exc}. "
                "Correct or restore the file before continuing."
            ) from exc

    def save_tasks(self):
        """Save records safely using a temporary file."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.file_path.with_suffix(self.file_path.suffix + ".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(self.tasks, file, indent=4, ensure_ascii=False)
        temporary_path.replace(self.file_path)

    def add_task(self, title, category, priority, due_date,
                 status="Pending", description=""):
        self.validate_task_data(title, category, priority, due_date, status)
        new_id = max((int(task.get("task_id", 0)) for task in self.tasks), default=0) + 1
        now = self._now()
        task = {
            "task_id": new_id,
            "title": str(title).strip(),
            "category": category,
            "priority": priority,
            "due_date": str(due_date).strip(),
            "status": status,
            "description": str(description).strip(),
            "created_at": now,
            "completed_at": now if status == "Completed" else ""
        }
        self.tasks.append(task)
        self.save_tasks()
        return task

    def update_task(self, task_id, **updates):
        """Update selected fields of an existing task."""
        task = self.get_task(task_id)
        if task is None:
            raise LookupError(f"Task ID {task_id} was not found.")

        allowed = {"title", "category", "priority", "due_date", "status", "description"}
        unknown = set(updates) - allowed
        if unknown:
            raise ValueError(f"Unsupported field(s): {', '.join(sorted(unknown))}")

        values = {key: updates.get(key, task[key]) for key in
                  ("title", "category", "priority", "due_date", "status")}
        self.validate_task_data(**values)

        for key, value in updates.items():
            task[key] = str(value).strip() if isinstance(value, str) else value

        if task["status"] == "Completed" and not task.get("completed_at"):
            task["completed_at"] = self._now()
        elif task["status"] != "Completed":
            task["completed_at"] = ""

        self.save_tasks()
        return task

    def delete_task(self, task_id):
        task = self.get_task(task_id)
        if task is None:
            raise LookupError(f"Task ID {task_id} was not found.")
        self.tasks.remove(task)
        self.save_tasks()
        return task

    def get_task(self, task_id):
        try:
            wanted_id = int(task_id)
        except (TypeError, ValueError):
            return None
        return next((task for task in self.tasks
                     if int(task.get("task_id", -1)) == wanted_id), None)

    def search_tasks(self, keyword="", category="All", priority="All", status="All"):
        """Search title/description and apply optional filters."""
        keyword = str(keyword).strip().lower()
        results = []
        for task in self.tasks:
            searchable = f"{task.get('title', '')} {task.get('description', '')}".lower()
            if keyword and keyword not in searchable:
                continue
            if category != "All" and task.get("category") != category:
                continue
            if priority != "All" and task.get("priority") != priority:
                continue
            if status != "All" and task.get("status") != status:
                continue
            results.append(task)
        return results

    def get_statistics(self):
        total = len(self.tasks)
        completed = sum(task.get("status") == "Completed" for task in self.tasks)
        pending = sum(task.get("status") == "Pending" for task in self.tasks)
        in_progress = sum(task.get("status") == "In Progress" for task in self.tasks)
        high_priority = sum(task.get("priority") == "High" for task in self.tasks)
        rate = (completed / total * 100) if total else 0.0
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "in_progress": in_progress,
            "high_priority": high_priority,
            "completion_rate": round(rate, 1)
        }
