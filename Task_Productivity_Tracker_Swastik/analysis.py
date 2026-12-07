"""
Productivityanalysis using Pandas and Matplotlib.
Creates three PNG charts in the project's charts folder.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def build_dataframe(tasks):
    """Convert task dictionaries into a Pandas DataFrame."""
    columns = [
        "task_id", "title", "category", "priority", "due_date",
        "status", "description", "created_at", "completed_at"
    ]
    frame = pd.DataFrame(tasks)
    for column in columns:
        if column not in frame.columns:
            frame[column] = ""
    return frame[columns]


def calculate_metrics(tasks):
    """Calculate summary metrics from task records."""
    frame = build_dataframe(tasks)
    total = len(frame)
    completed = int((frame["status"] == "Completed").sum())
    pending = int((frame["status"] == "Pending").sum())
    in_progress = int((frame["status"] == "In Progress").sum())
    high_priority = int((frame["priority"] == "High").sum())
    completion_rate = round(completed / total * 100, 1) if total else 0.0
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "in_progress": in_progress,
        "high_priority": high_priority,
        "completion_rate": completion_rate
    }


def generate_charts(tasks, output_dir="charts"):
    """Generate completion, priority and productivity-trend charts."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    frame = build_dataframe(tasks)
    paths = {}

    # Chart 1: completed, pending and in-progress tasks.
    status_order = ["Completed", "Pending", "In Progress"]
    status_counts = frame["status"].value_counts().reindex(status_order, fill_value=0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(status_counts.index, status_counts.values)
    ax.set_title("Task Completion Status")
    ax.set_ylabel("Number of Tasks")
    ax.set_xlabel("Status")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    paths["completion"] = output / "completion_chart.png"
    fig.savefig(paths["completion"], dpi=130)
    plt.close(fig)

    # Chart 2: task priority distribution.
    priority_order = ["High", "Medium", "Low"]
    priority_counts = frame["priority"].value_counts().reindex(priority_order, fill_value=0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(priority_counts.index, priority_counts.values)
    ax.set_title("Tasks by Priority")
    ax.set_ylabel("Number of Tasks")
    ax.set_xlabel("Priority")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    paths["priority"] = output / "priority_chart.png"
    fig.savefig(paths["priority"], dpi=130)
    plt.close(fig)

    # Chart 3: number of completed tasks by completion date.
    fig, ax = plt.subplots(figsize=(6, 4))
    completed_frame = frame[frame["status"] == "Completed"].copy()
    if not completed_frame.empty:
        dates = pd.to_datetime(completed_frame["completed_at"], errors="coerce")
        valid = dates.notna()
        if valid.any():
            daily = dates[valid].dt.date.value_counts().sort_index()
            ax.plot([str(day) for day in daily.index], daily.values, marker="o")
            ax.tick_params(axis="x", rotation=30)
        else:
            ax.text(0.5, 0.5, "No completion-date data available",
                    ha="center", va="center", transform=ax.transAxes)
    else:
        ax.text(0.5, 0.5, "No completed tasks yet",
                ha="center", va="center", transform=ax.transAxes)
    ax.set_title("Productivity Trend")
    ax.set_ylabel("Tasks Completed")
    ax.set_xlabel("Completion Date")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    paths["trend"] = output / "productivity_chart.png"
    fig.savefig(paths["trend"], dpi=130)
    plt.close(fig)

    return calculate_metrics(tasks), paths


def create_insight(metrics):
    """Return a short, understandable productivity insight."""
    total = metrics["total"]
    if total == 0:
        return "No tasks have been added yet. Add tasks to begin tracking productivity."
    rate = metrics["completion_rate"]
    if rate >= 80:
        message = "Excellent progress! Most of your tasks have been completed."
    elif rate >= 50:
        message = "Good progress. Keep working on the remaining tasks."
    else:
        message = "There are several unfinished tasks. Review priorities and deadlines."
    return (
        f"{message} You completed {metrics['completed']} out of {total} tasks "
        f"({rate}%). High-priority tasks: {metrics['high_priority']}."
    )
