"""Automated tests for TaskManager. Run: python -m unittest discover -s tests -v"""
import tempfile
import unittest
from pathlib import Path
from task_manager import TaskManager


class TaskManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "tasks.json"
        self.manager = TaskManager(self.data_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_sample(self, **overrides):
        data = {
            "title": "Complete assignment",
            "category": "Study",
            "priority": "High",
            "due_date": "2026-12-10",
            "status": "Pending",
            "description": "Python capstone work"
        }
        data.update(overrides)
        return self.manager.add_task(**data)

    def test_add_task_and_save(self):
        task = self.add_sample()
        self.assertEqual(task["task_id"], 1)
        self.assertTrue(self.data_file.exists())

    def test_load_saved_task(self):
        self.add_sample()
        another_manager = TaskManager(self.data_file)
        self.assertEqual(len(another_manager.tasks), 1)

    def test_reject_empty_title(self):
        with self.assertRaises(ValueError):
            self.add_sample(title="   ")

    def test_reject_invalid_priority(self):
        with self.assertRaises(ValueError):
            self.add_sample(priority="Urgent")

    def test_reject_invalid_date(self):
        with self.assertRaises(ValueError):
            self.add_sample(due_date="31-12-2026")

    def test_update_task(self):
        task = self.add_sample()
        updated = self.manager.update_task(task["task_id"], status="Completed")
        self.assertEqual(updated["status"], "Completed")
        self.assertTrue(updated["completed_at"])

    def test_delete_task(self):
        task = self.add_sample()
        self.manager.delete_task(task["task_id"])
        self.assertEqual(len(self.manager.tasks), 0)

    def test_search_task(self):
        self.add_sample()
        self.assertEqual(len(self.manager.search_tasks(keyword="assignment")), 1)
        self.assertEqual(len(self.manager.search_tasks(keyword="not found")), 0)

    def test_unknown_task_raises_error(self):
        with self.assertRaises(LookupError):
            self.manager.update_task(999, status="Completed")

    def test_empty_statistics(self):
        stats = self.manager.get_statistics()
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["completion_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
