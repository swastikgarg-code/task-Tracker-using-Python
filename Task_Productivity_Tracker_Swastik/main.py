"""
Task & Productivity Tracker - graphical interface.
Run with: python main.py
"""
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox
from datetime import date, datetime, timedelta
from pathlib import Path

from task_manager import TaskManager
from analysis import generate_charts, create_insight

BASE_DIR = Path(__file__).resolve().parent

# One colour palette shared by the whole application.
PALETTE = {
    "bg": "#0f172a",          # window background
    "panel": "#1e293b",       # cards, table and inputs
    "panel_alt": "#334155",   # buttons and table headings
    "border": "#475569",
    "text": "#f1f5f9",
    "muted": "#94a3b8",
    "accent": "#3b82f6",
    "accent_hover": "#2563eb",
    "selected": "#1d4ed8",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "danger_soft": "#fca5a5",
    "info": "#38bdf8",
    "slate": "#64748b",
}


def pick_font_family(root):
    """Use a clean font that exists on this computer (Windows, macOS or Linux)."""
    installed = set(tkfont.families(root))
    for name in ("Segoe UI", "Helvetica Neue", "Arial"):
        if name in installed:
            return name
    return tkfont.nametofont("TkDefaultFont").actual("family")


def apply_theme(root, family):
    """Give every ttk widget the same colours, fonts and flat look."""
    p = PALETTE
    root.configure(bg=p["bg"])
    root.option_add("*TCombobox*Listbox.background", p["panel"])
    root.option_add("*TCombobox*Listbox.foreground", p["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", p["accent"])
    root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    style = ttk.Style(root)
    try:
        style.theme_use("clam")  # clam accepts custom colours on every platform
    except tk.TclError:
        pass

    def label(name, **options):
        style.configure(name, background=p["bg"], **options)

    style.configure(".", background=p["bg"], foreground=p["text"], font=(family, 10))
    style.configure("TFrame", background=p["bg"])
    label("TLabel", foreground=p["text"])
    label("Title.TLabel", foreground=p["text"], font=(family, 22, "bold"))
    label("Heading.TLabel", foreground=p["text"], font=(family, 16, "bold"))
    label("Subtitle.TLabel", foreground=p["muted"])
    label("Muted.TLabel", foreground=p["muted"])
    label("Field.TLabel", foreground=p["muted"], font=(family, 8, "bold"))
    label("Error.TLabel", foreground=p["danger"])

    # Buttons
    style.configure("TButton", background=p["panel_alt"], foreground=p["text"],
                    bordercolor=p["panel_alt"], lightcolor=p["panel_alt"],
                    darkcolor=p["panel_alt"], padding=(14, 7), font=(family, 10))
    style.map("TButton", background=[("active", p["border"])])

    style.configure("Accent.TButton", background=p["accent"], foreground="#ffffff",
                    bordercolor=p["accent"], lightcolor=p["accent"],
                    darkcolor=p["accent"], padding=(18, 7), font=(family, 10, "bold"))
    style.map("Accent.TButton",
              background=[("active", p["accent_hover"])],
              bordercolor=[("active", p["accent_hover"])],
              lightcolor=[("active", p["accent_hover"])],
              darkcolor=[("active", p["accent_hover"])])

    style.configure("Danger.TButton", background=p["panel_alt"], foreground=p["danger"])
    style.map("Danger.TButton",
              background=[("active", p["danger"])],
              foreground=[("active", "#ffffff")])

    style.configure("Chip.TButton", padding=(10, 3), font=(family, 9))

    # Entries and drop-down boxes
    style.configure("TEntry", fieldbackground=p["panel"], foreground=p["text"],
                    insertcolor=p["text"], bordercolor=p["border"],
                    lightcolor=p["border"], darkcolor=p["border"], padding=(8, 6))
    style.map("TEntry", bordercolor=[("focus", p["accent"])],
              lightcolor=[("focus", p["accent"])], darkcolor=[("focus", p["accent"])])

    style.configure("TCombobox", fieldbackground=p["panel"], background=p["panel_alt"],
                    foreground=p["text"], arrowcolor=p["text"], bordercolor=p["border"],
                    lightcolor=p["border"], darkcolor=p["border"], padding=(8, 6))
    style.map("TCombobox",
              fieldbackground=[("readonly", p["panel"])],
              foreground=[("readonly", p["text"])],
              selectbackground=[("readonly", p["panel"])],
              selectforeground=[("readonly", p["text"])],
              bordercolor=[("focus", p["accent"])],
              lightcolor=[("focus", p["accent"])],
              darkcolor=[("focus", p["accent"])])

    # Table
    style.configure("Treeview", background=p["panel"], fieldbackground=p["panel"],
                    foreground=p["text"], bordercolor=p["panel"],
                    lightcolor=p["panel"], darkcolor=p["panel"],
                    rowheight=38, font=(family, 10))
    style.map("Treeview",
              background=[("selected", p["selected"])],
              foreground=[("selected", "#ffffff")])
    style.configure("Treeview.Heading", background=p["panel_alt"], foreground=p["muted"],
                    bordercolor=p["panel_alt"], lightcolor=p["panel_alt"],
                    darkcolor=p["panel_alt"], relief="flat",
                    font=(family, 9, "bold"), padding=(10, 8))
    style.map("Treeview.Heading", background=[("active", p["border"])])

    style.configure("Vertical.TScrollbar", background=p["panel_alt"],
                    troughcolor=p["panel"], bordercolor=p["panel"],
                    arrowcolor=p["muted"], lightcolor=p["panel_alt"],
                    darkcolor=p["panel_alt"])

    style.configure("Success.Horizontal.TProgressbar", background=p["success"],
                    troughcolor=p["panel_alt"], bordercolor=p["panel"],
                    lightcolor=p["success"], darkcolor=p["success"], thickness=8)


def make_stat_card(parent, family, caption, color, value="0"):
    """A flat card with a coloured top stripe, a small caption and a large number."""
    card = tk.Frame(parent, bg=PALETTE["panel"])
    tk.Frame(card, bg=color, height=4).pack(fill="x")
    body = tk.Frame(card, bg=PALETTE["panel"], padx=18, pady=14)
    body.pack(fill="both", expand=True)
    tk.Label(body, text=caption, bg=PALETTE["panel"], fg=PALETTE["muted"],
             font=(family, 8, "bold"), anchor="w").pack(fill="x")
    var = tk.StringVar(value=value)
    tk.Label(body, textvariable=var, bg=PALETTE["panel"], fg=PALETTE["text"],
             font=(family, 24, "bold"), anchor="w").pack(fill="x", pady=(6, 0))
    return card, body, var


def center_over(window, parent, width, height):
    """Place a window near the middle of its parent."""
    parent.update_idletasks()
    x = parent.winfo_rootx() + max((parent.winfo_width() - width) // 2, 0)
    y = parent.winfo_rooty() + max((parent.winfo_height() - height) // 3, 0)
    window.geometry(f"{width}x{height}+{x}+{y}")


def is_overdue(task):
    """A task is overdue when it is not completed and its due date has passed."""
    if task.get("status") == "Completed":
        return False
    try:
        due = datetime.strptime(task.get("due_date", ""), TaskManager.DATE_FORMAT).date()
    except ValueError:
        return False
    return due < date.today()


class TaskDialog(tk.Toplevel):
    """Window for adding a new task or editing an existing one."""

    def __init__(self, parent, manager, task=None, on_saved=None):
        super().__init__(parent, bg=PALETTE["bg"])
        self.manager = manager
        self.task = task
        self.on_saved = on_saved
        self.family = parent.family
        self.title("Edit Task" if task else "New Task")
        self.resizable(False, False)
        self.transient(parent)

        self.title_var = tk.StringVar(value=task["title"] if task else "")
        self.category_var = tk.StringVar(value=task["category"] if task else "Study")
        self.priority_var = tk.StringVar(value=task["priority"] if task else "Medium")
        self.status_var = tk.StringVar(value=task["status"] if task else "Pending")
        self.date_var = tk.StringVar(value=task["due_date"] if task else "")
        self.error_var = tk.StringVar(value="")

        body = ttk.Frame(self, padding=(26, 22))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1, uniform="field")
        body.columnconfigure(1, weight=1, uniform="field")

        ttk.Label(body, text="Edit task" if task else "New task",
                  style="Heading.TLabel").grid(row=0, column=0, columnspan=2,
                                               sticky="w", pady=(0, 14))

        # Task name (full width)
        ttk.Label(body, text="TASK NAME", style="Field.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="w")
        self.title_entry = ttk.Entry(body, textvariable=self.title_var,
                                     font=(self.family, 11))
        self.title_entry.grid(row=2, column=0, columnspan=2, sticky="ew",
                              pady=(4, 12), ipady=3)

        # Category and priority
        ttk.Label(body, text="CATEGORY", style="Field.TLabel").grid(row=3, column=0, sticky="w")
        ttk.Label(body, text="PRIORITY", style="Field.TLabel").grid(row=3, column=1, sticky="w")
        ttk.Combobox(body, textvariable=self.category_var, values=TaskManager.CATEGORIES,
                     state="readonly").grid(row=4, column=0, sticky="ew",
                                            pady=(4, 12), padx=(0, 8))
        ttk.Combobox(body, textvariable=self.priority_var, values=TaskManager.PRIORITIES,
                     state="readonly").grid(row=4, column=1, sticky="ew",
                                            pady=(4, 12), padx=(8, 0))

        # Status and due date
        ttk.Label(body, text="STATUS", style="Field.TLabel").grid(row=5, column=0, sticky="w")
        ttk.Label(body, text="DUE DATE  (YYYY-MM-DD)", style="Field.TLabel").grid(
            row=5, column=1, sticky="w")
        ttk.Combobox(body, textvariable=self.status_var, values=TaskManager.STATUSES,
                     state="readonly").grid(row=6, column=0, sticky="ew",
                                            pady=(4, 12), padx=(0, 8))
        ttk.Entry(body, textvariable=self.date_var).grid(row=6, column=1, sticky="ew",
                                                         pady=(4, 12), padx=(8, 0), ipady=2)

        quick = ttk.Frame(body)
        quick.grid(row=7, column=1, sticky="w", padx=(8, 0), pady=(0, 12))
        ttk.Button(quick, text="Today", style="Chip.TButton",
                   command=lambda: self._set_date(0)).pack(side="left")
        ttk.Button(quick, text="Tomorrow", style="Chip.TButton",
                   command=lambda: self._set_date(1)).pack(side="left", padx=(6, 0))

        # Description
        ttk.Label(body, text="DESCRIPTION", style="Field.TLabel").grid(
            row=8, column=0, columnspan=2, sticky="w")
        self.description = tk.Text(
            body, height=4, wrap="word", font=(self.family, 10),
            bg=PALETTE["panel"], fg=PALETTE["text"], insertbackground=PALETTE["text"],
            relief="flat", padx=10, pady=8, highlightthickness=1,
            highlightbackground=PALETTE["border"], highlightcolor=PALETTE["accent"])
        self.description.grid(row=9, column=0, columnspan=2, sticky="ew", pady=(4, 8))
        if task:
            self.description.insert("1.0", task.get("description", ""))

        ttk.Label(body, textvariable=self.error_var, style="Error.TLabel",
                  wraplength=460).grid(row=10, column=0, columnspan=2, sticky="w", pady=(4, 0))

        buttons = ttk.Frame(body)
        buttons.grid(row=11, column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="right")
        ttk.Button(buttons, text="Save task", style="Accent.TButton",
                   command=self.save).pack(side="right", padx=(0, 10))

        self.title_entry.bind("<Return>", lambda _event: self.save())
        self.bind("<Escape>", lambda _event: self.destroy())

        self.update_idletasks()
        center_over(self, parent, max(self.winfo_reqwidth(), 500), self.winfo_reqheight())
        self.after(50, self._claim_focus)

    def _claim_focus(self):
        try:
            self.grab_set()
            self.title_entry.focus_set()
        except tk.TclError:
            pass

    def _set_date(self, days_from_today):
        self.date_var.set((date.today() + timedelta(days=days_from_today)).isoformat())

    def save(self):
        values = {
            "title": self.title_var.get(),
            "category": self.category_var.get(),
            "priority": self.priority_var.get(),
            "due_date": self.date_var.get().strip(),
            "status": self.status_var.get(),
            "description": self.description.get("1.0", "end").strip(),
        }
        try:
            if self.task:
                self.manager.update_task(self.task["task_id"], **values)
            else:
                self.manager.add_task(**values)
        except (ValueError, LookupError, OSError) as exc:
            self.error_var.set(str(exc))
            return
        if self.on_saved:
            self.on_saved()
        self.destroy()


class ProductivityApp(tk.Tk):
    """Main window: dashboard cards, task table, search and filters, and actions."""

    def __init__(self):
        super().__init__()
        self.family = pick_font_family(self)
        width = min(1180, self.winfo_screenwidth() - 80)
        height = min(740, self.winfo_screenheight() - 120)
        self.title("Task & Productivity Tracker")
        self.geometry(f"{width}x{height}")
        self.minsize(900, 600)
        self.manager = TaskManager(BASE_DIR / "tasks.json")
        self.filtered_tasks = []
        self._scroll_canvas = None
        apply_theme(self, self.family)
        self._build_interface()
        self.bind("<Control-n>", lambda _event: self.add_task())
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        self.bind_all("<Button-4>", self._on_mousewheel)
        self.bind_all("<Button-5>", self._on_mousewheel)
        self.refresh_all()

    def _build_interface(self):
        p = PALETTE
        family = self.family

        # Header
        header = ttk.Frame(self, padding=(28, 24, 28, 14))
        header.pack(fill="x")
        titles = ttk.Frame(header)
        titles.pack(side="left")
        ttk.Label(titles, text="Task & Productivity Tracker",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(titles, text="Plan tasks  •  Track progress  •  Understand your productivity",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(4, 0))
        ttk.Label(header, text=datetime.now().strftime("%A, %d %B %Y"),
                  style="Subtitle.TLabel").pack(side="right", anchor="n", pady=(10, 0))

        # Dashboard cards
        stats = ttk.Frame(self, padding=(22, 0))
        stats.pack(fill="x")
        self.stat_vars = {}
        cards = [
            ("total", "TOTAL TASKS", p["info"]),
            ("completed", "COMPLETED", p["success"]),
            ("in_progress", "IN PROGRESS", p["warning"]),
            ("pending", "PENDING", p["slate"]),
            ("completion_rate", "COMPLETION", p["accent"]),
        ]
        for column, (key, caption, color) in enumerate(cards):
            stats.columnconfigure(column, weight=1, uniform="stats")
            card, body, value = make_stat_card(stats, family, caption, color)
            card.grid(row=0, column=column, sticky="nsew", padx=6)
            self.stat_vars[key] = value
            if key == "completion_rate":
                self.progress = ttk.Progressbar(body, maximum=100,
                                                style="Success.Horizontal.TProgressbar")
                self.progress.pack(fill="x", pady=(10, 0))

        # Action buttons
        toolbar = ttk.Frame(self, padding=(28, 22, 28, 0))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="+  New Task", style="Accent.TButton",
                   command=self.add_task).pack(side="left")
        ttk.Button(toolbar, text="Edit", command=self.edit_task).pack(side="left", padx=(10, 0))
        ttk.Button(toolbar, text="Mark Done", command=self.mark_completed).pack(
            side="left", padx=(10, 0))
        ttk.Button(toolbar, text="Delete", style="Danger.TButton",
                   command=self.delete_task).pack(side="left", padx=(10, 0))
        ttk.Button(toolbar, text="Analytics", command=self.show_analytics).pack(side="right")

        # Search and filters
        filters = ttk.Frame(self, padding=(28, 16, 28, 0))
        filters.pack(fill="x")
        self.search_var = tk.StringVar()
        self.category_filter = tk.StringVar(value="All")
        self.status_filter = tk.StringVar(value="All")

        ttk.Label(filters, text="Search", style="Muted.TLabel").pack(side="left", padx=(0, 8))
        ttk.Entry(filters, textvariable=self.search_var, width=30).pack(side="left")

        ttk.Label(filters, text="Category", style="Muted.TLabel").pack(side="left", padx=(20, 8))
        category_box = ttk.Combobox(filters, textvariable=self.category_filter,
                                    values=["All"] + TaskManager.CATEGORIES,
                                    state="readonly", width=12)
        category_box.pack(side="left")
        category_box.bind("<<ComboboxSelected>>", lambda _event: self.refresh_table())

        ttk.Label(filters, text="Status", style="Muted.TLabel").pack(side="left", padx=(20, 8))
        status_box = ttk.Combobox(filters, textvariable=self.status_filter,
                                  values=["All"] + TaskManager.STATUSES,
                                  state="readonly", width=14)
        status_box.pack(side="left")
        status_box.bind("<<ComboboxSelected>>", lambda _event: self.refresh_table())

        ttk.Button(filters, text="Clear", command=self.clear_filters).pack(
            side="left", padx=(14, 0))

        # Task table
        table_frame = ttk.Frame(self, padding=(28, 18, 28, 0))
        table_frame.pack(fill="both", expand=True)
        columns = ("title", "category", "priority", "due_date", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                 selectmode="browse")
        headings = [
            ("title", "TASK", 340, True),
            ("category", "CATEGORY", 130, False),
            ("priority", "PRIORITY", 110, False),
            ("due_date", "DUE DATE", 130, False),
            ("status", "STATUS", 150, False),
        ]
        for column, text, width, stretch in headings:
            self.tree.heading(column, text=text, anchor="w")
            self.tree.column(column, width=width, minwidth=90, anchor="w", stretch=stretch)
        self.tree.tag_configure("done", foreground=p["muted"])
        self.tree.tag_configure("overdue", foreground=p["danger_soft"])

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda _event: self.edit_task())
        self.tree.bind("<Return>", lambda _event: self.edit_task())
        self.tree.bind("<Delete>", lambda _event: self.delete_task())
        self.tree.bind("<BackSpace>", lambda _event: self.delete_task())

        # Message shown when the table is empty
        self.empty_label = tk.Label(table_frame, bg=p["panel"], fg=p["muted"],
                                    font=(family, 12), justify="center")

        # Footer
        footer = ttk.Frame(self, padding=(28, 10, 28, 16))
        footer.pack(fill="x")
        self.footer_var = tk.StringVar(value="Ready")
        ttk.Label(footer, textvariable=self.footer_var,
                  style="Muted.TLabel").pack(side="left")
        ttk.Label(footer,
                  text="Red = overdue   •   Grey = completed   •   Double-click to edit   •   Ctrl+N new task",
                  style="Muted.TLabel").pack(side="right")

        self.search_var.trace_add("write", lambda *_args: self.refresh_table())

    # ----- Actions -------------------------------------------------------

    def selected_task(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Select a task", "Please click a task in the list first.",
                                parent=self)
            return None
        return self.manager.get_task(selection[0])

    def add_task(self):
        TaskDialog(self, self.manager, on_saved=self.refresh_all)

    def edit_task(self):
        task = self.selected_task()
        if task:
            TaskDialog(self, self.manager, task=task, on_saved=self.refresh_all)

    def delete_task(self):
        task = self.selected_task()
        if not task:
            return
        if messagebox.askyesno("Delete task",
                               f"Delete '{task['title']}'?\nThis cannot be undone.",
                               parent=self):
            try:
                self.manager.delete_task(task["task_id"])
                self.refresh_all()
            except (LookupError, OSError) as exc:
                messagebox.showerror("Delete failed", str(exc), parent=self)

    def mark_completed(self):
        task = self.selected_task()
        if not task:
            return
        if task["status"] == "Completed":
            self.footer_var.set(f"'{task['title']}' is already completed.")
            return
        try:
            self.manager.update_task(task["task_id"], status="Completed")
            self.refresh_all()
        except (ValueError, LookupError, OSError) as exc:
            messagebox.showerror("Update failed", str(exc), parent=self)

    def clear_filters(self):
        self.search_var.set("")
        self.category_filter.set("All")
        self.status_filter.set("All")
        self.refresh_table()

    # ----- Refreshing the screen -----------------------------------------

    def refresh_all(self):
        self.refresh_stats()
        self.refresh_table()

    def refresh_stats(self):
        stats = self.manager.get_statistics()
        for key, var in self.stat_vars.items():
            value = stats[key]
            var.set(f"{value}%" if key == "completion_rate" else str(value))
        self.progress["value"] = stats["completion_rate"]

    def refresh_table(self):
        selected = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        self.filtered_tasks = self.manager.search_tasks(
            keyword=self.search_var.get(),
            category=self.category_filter.get(),
            status=self.status_filter.get()
        )
        for task in self.filtered_tasks:
            tags = []
            if task["status"] == "Completed":
                tags.append("done")
            elif is_overdue(task):
                tags.append("overdue")
            self.tree.insert("", "end", iid=str(task["task_id"]), tags=tags, values=(
                task["title"], task["category"], task["priority"],
                task["due_date"], task["status"]
            ))
        if selected and self.tree.exists(selected[0]):
            self.tree.selection_set(selected[0])
            self.tree.see(selected[0])
        self._update_empty_state()
        self._update_footer()

    def _update_empty_state(self):
        if self.manager.tasks and self.filtered_tasks:
            self.empty_label.place_forget()
            return
        if self.manager.tasks:
            text = "No tasks match your filters.\nTry clearing them."
        else:
            text = "No tasks yet.\nClick \"+ New Task\" to add your first one."
        self.empty_label.configure(text=text)
        self.empty_label.place(relx=0.5, rely=0.4, anchor="center")
        self.empty_label.lift()

    def _update_footer(self):
        total = len(self.manager.tasks)
        overdue = sum(is_overdue(task) for task in self.manager.tasks)
        text = f"Showing {len(self.filtered_tasks)} of {total} task(s)"
        if overdue:
            text += f"   •   {overdue} overdue"
        self.footer_var.set(text)

    # ----- Analytics window ----------------------------------------------

    def show_analytics(self):
        try:
            metrics, paths = generate_charts(self.manager.tasks, BASE_DIR / "charts")
        except (OSError, ImportError, ValueError) as exc:
            messagebox.showerror("Analytics error", str(exc), parent=self)
            return

        p = PALETTE
        family = self.family
        window = tk.Toplevel(self, bg=p["bg"])
        window.title("Productivity Analytics")
        window.transient(self)
        width = min(980, self.winfo_screenwidth() - 80)
        height = min(760, self.winfo_screenheight() - 120)
        center_over(window, self, width, height)

        header = ttk.Frame(window, padding=(28, 22, 28, 6))
        header.pack(fill="x")
        ttk.Label(header, text="Productivity Analytics",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text=create_insight(metrics), style="Subtitle.TLabel",
                  wraplength=width - 80, justify="left").pack(anchor="w", pady=(6, 0))

        chips = ttk.Frame(window, padding=(22, 12, 22, 4))
        chips.pack(fill="x")
        chip_items = [
            ("TOTAL", metrics["total"], p["info"]),
            ("COMPLETED", metrics["completed"], p["success"]),
            ("IN PROGRESS", metrics["in_progress"], p["warning"]),
            ("PENDING", metrics["pending"], p["slate"]),
            ("COMPLETION", f"{metrics['completion_rate']}%", p["accent"]),
        ]
        for column, (caption, value, color) in enumerate(chip_items):
            chips.columnconfigure(column, weight=1, uniform="chips")
            card, _body, _var = make_stat_card(chips, family, caption, color, str(value))
            card.grid(row=0, column=column, sticky="nsew", padx=6)

        # Scrollable area holding the three charts
        area = ttk.Frame(window, padding=(28, 8, 28, 20))
        area.pack(fill="both", expand=True)
        canvas = tk.Canvas(area, bg=p["bg"], highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(area, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = tk.Frame(canvas, bg=p["bg"])
        content_id = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind("<Configure>",
                     lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
                    lambda event: canvas.itemconfigure(content_id, width=event.width))

        images = []
        for key, title in [("completion", "Task Completion Status"),
                           ("priority", "Tasks by Priority"),
                           ("trend", "Productivity Trend")]:
            card = tk.Frame(content, bg="#ffffff", padx=20, pady=16)
            card.pack(fill="x", pady=(0, 16))
            tk.Label(card, text=title, bg="#ffffff", fg="#0f172a",
                     font=(family, 12, "bold")).pack(anchor="w")
            image = tk.PhotoImage(file=str(paths[key]))
            images.append(image)  # keep references, or Tk drops the images
            tk.Label(card, image=image, bg="#ffffff", bd=0).pack(anchor="w", pady=(10, 0))
        window.chart_images = images

        self._scroll_canvas = canvas

        def forget_canvas(_event, target=canvas):
            if self._scroll_canvas is target:
                self._scroll_canvas = None

        canvas.bind("<Destroy>", forget_canvas)

    def _on_mousewheel(self, event):
        canvas = self._scroll_canvas
        if canvas is None:
            return
        if event.num == 4:
            step = -1
        elif event.num == 5:
            step = 1
        else:
            step = -1 if event.delta > 0 else 1
        canvas.yview_scroll(step, "units")


if __name__ == "__main__":
    try:
        app = ProductivityApp()
        app.mainloop()
    except (OSError, ValueError) as error:
        messagebox.showerror("Application startup error", str(error))
