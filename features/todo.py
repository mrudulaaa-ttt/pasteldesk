from __future__ import annotations

import json
from datetime import date, datetime, timedelta

from PyQt6.QtCore import QDate, QTime, Qt
from PyQt6.QtWidgets import (
    QAbstractSpinBox,
    QCalendarWidget,
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTimeEdit,
    QVBoxLayout,
    QWidget,
)

from ui.base_page import BasePage, DATA_DIR


TODO_FILE = DATA_DIR / "todo.json"


def parse_deadline(deadline: str | None) -> datetime | None:
    if not deadline:
        return None
    try:
        return datetime.fromisoformat(deadline)
    except ValueError:
        try:
            return datetime.fromisoformat(f"{deadline}T23:59:00")
        except ValueError:
            return None


def format_deadline_compact(deadline: datetime) -> str:
    return deadline.strftime("%b %d · %I:%M %p")


class TodoItemWidget(QFrame):
    def __init__(self, task: dict, toggle_callback, delete_callback) -> None:
        super().__init__()
        self.task_id = task["id"]
        self.setObjectName("taskItem")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)

        checkbox = QCheckBox()
        checkbox.setChecked(task.get("completed", False))
        checkbox.stateChanged.connect(
            lambda state: toggle_callback(self.task_id, state == Qt.CheckState.Checked.value)
        )
        layout.addWidget(checkbox)

        text_column = QVBoxLayout()
        text_column.setSpacing(4)

        label = QLabel(task["text"])
        label.setObjectName("taskText")
        label.setWordWrap(True)
        label.setProperty("completed", task.get("completed", False))
        label.style().unpolish(label)
        label.style().polish(label)
        text_column.addWidget(label)

        deadline_value = parse_deadline(task.get("deadline"))
        deadline_label = QLabel(
            f"Deadline: {deadline_value.strftime('%Y-%m-%d %H:%M')}" if deadline_value else "No deadline yet"
        )
        deadline_label.setObjectName("deadlineText")
        deadline_label.setProperty("deadlineState", self._deadline_state(deadline_value))
        deadline_label.style().unpolish(deadline_label)
        deadline_label.style().polish(deadline_label)
        text_column.addWidget(deadline_label)

        layout.addLayout(text_column, 1)

        badge = QLabel()
        badge.setObjectName("deadlineBadge")
        badge.setProperty("deadlineLevel", self._badge_level(deadline_value))
        badge.setText(self._badge_text(deadline_value))
        badge.style().unpolish(badge)
        badge.style().polish(badge)
        layout.addWidget(badge, 0, Qt.AlignmentFlag.AlignVCenter)

        delete_button = QPushButton("Delete")
        delete_button.setObjectName("secondaryButton")
        delete_button.clicked.connect(lambda: delete_callback(self.task_id))
        layout.addWidget(delete_button)

    def _deadline_state(self, deadline: datetime | None) -> str:
        if deadline is None:
            return "none"
        now = datetime.now()
        if deadline < now:
            return "late"
        if deadline.date() == now.date():
            return "today"
        return "upcoming"

    def _badge_level(self, deadline: datetime | None) -> str:
        if deadline is None:
            return "none"

        today = date.today()
        delta_days = (deadline.date() - today).days
        if deadline < datetime.now():
            return "overdue"
        if delta_days == 0:
            return "today"
        if delta_days == 1:
            return "tomorrow"
        if delta_days <= 7:
            return "week"
        return "future"

    def _badge_text(self, deadline: datetime | None) -> str:
        if deadline is None:
            return "📎 No deadline"

        today = date.today()
        delta_days = (deadline.date() - today).days
        if deadline < datetime.now():
            return "⚠ Overdue"
        if delta_days == 0:
            return "🔴 Today"
        if delta_days == 1:
            return "🟡 Tomorrow"
        if delta_days <= 7:
            return f"🔵 {deadline.strftime('%b %d')}"
        return f" {deadline.strftime('%b %d')}"


class DeadlineDialog(QDialog):
    def __init__(self, parent: QWidget | None = None, initial_deadline: datetime | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Choose deadline")
        self.setObjectName("deadlineDialog")
        self.setModal(True)
        self.setMinimumWidth(360)
        self.selected_deadline: datetime | None = initial_deadline

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("Pick a gentle deadline")
        title.setObjectName("tileTitle")
        layout.addWidget(title)

        self.calendar = QCalendarWidget()
        self.calendar.setObjectName("deadlineCalendar")
        self.calendar.setGridVisible(False)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendar.setMinimumDate(QDate.currentDate())
        self.calendar.setMinimumHeight(250)
        layout.addWidget(self.calendar)

        self.time_edit = QTimeEdit()
        self.time_edit.setObjectName("deadlineTime")
        self.time_edit.setDisplayFormat("hh:mm AP")
        self.time_edit.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.time_edit.setTime(QTime.currentTime())
        layout.addWidget(self.time_edit)

        footer = QHBoxLayout()
        footer.setContentsMargins(0, 4, 0, 0)
        footer.addStretch(1)

        confirm_button = QPushButton("Confirm")
        confirm_button.setObjectName("primaryButton")
        confirm_button.setMinimumWidth(120)
        confirm_button.clicked.connect(self._confirm)
        footer.addWidget(confirm_button)
        layout.addLayout(footer)

        if initial_deadline is not None:
            self.calendar.setSelectedDate(QDate(initial_deadline.year, initial_deadline.month, initial_deadline.day))
            self.time_edit.setTime(QTime(initial_deadline.hour, initial_deadline.minute))
        else:
            self.calendar.setSelectedDate(QDate.currentDate())

    def _confirm(self) -> None:
        chosen_date = self.calendar.selectedDate()
        chosen_time = self.time_edit.time()
        selected = datetime(
            chosen_date.year(),
            chosen_date.month(),
            chosen_date.day(),
            chosen_time.hour(),
            chosen_time.minute(),
        )
        if selected < datetime.now():
            selected = datetime.now() + timedelta(minutes=1)
        self.selected_deadline = selected.replace(second=0, microsecond=0)
        self.accept()


class TodoWindow(BasePage):
    def __init__(self, back_callback=None) -> None:
        super().__init__("To-Do", "mascot_alert.jpg", "", back_callback=back_callback)
        self.tasks = self.load_tasks()
        self.selected_deadline: datetime | None = None

        title = QLabel("Plan the next few steps, not the whole universe.")
        title.setObjectName("sectionTitle")
        self.content_layout.addWidget(title)

        input_row = QHBoxLayout()
        input_row.setSpacing(10)
        input_row.setContentsMargins(0, 4, 0, 4)

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Add a task you want to finish today")
        self.task_input.returnPressed.connect(self.add_task)
        input_row.addWidget(self.task_input, 1)

        self.deadline_button = QPushButton(" Set deadline (optional)")
        self.deadline_button.setObjectName("secondaryButton")
        self.deadline_button.clicked.connect(self.open_deadline_dialog)
        input_row.addWidget(self.deadline_button)

        self.clear_deadline_button = QPushButton("✕")
        self.clear_deadline_button.setObjectName("clearDeadlineButton")
        self.clear_deadline_button.setVisible(False)
        self.clear_deadline_button.clicked.connect(self.clear_deadline)
        input_row.addWidget(self.clear_deadline_button)

        add_button = QPushButton("Add Task")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.add_task)
        input_row.addWidget(add_button)
        self.content_layout.addLayout(input_row)

        self.deadline_hint = QLabel("Set a date only if the task really needs one.")
        self.deadline_hint.setObjectName("softLabel")
        self.content_layout.addWidget(self.deadline_hint)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 1)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("0 of 0 done")
        self.content_layout.addWidget(self.progress_bar)

        self.next_deadline_label = QLabel()
        self.next_deadline_label.setObjectName("softLabel")
        self.content_layout.addWidget(self.next_deadline_label)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self.list_container = QWidget()
        self.list_container.setStyleSheet("background: transparent;")
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(8)
        self.list_layout.addStretch(1)

        self.scroll_area.setWidget(self.list_container)
        self.content_layout.addWidget(self.scroll_area, 1)

        self.empty_label = QLabel("No tasks yet. Add one to get moving gently.")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setObjectName("emptyState")
        self.content_layout.addWidget(self.empty_label)

        self.refresh_list()

    def load_tasks(self) -> list[dict]:
        if not TODO_FILE.exists():
            return []
        try:
            return json.loads(TODO_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []

    def save_tasks(self) -> None:
        TODO_FILE.write_text(json.dumps(self.tasks, indent=2), encoding="utf-8")

    def open_deadline_dialog(self) -> None:
        dialog = DeadlineDialog(self, self.selected_deadline)
        if dialog.exec():
            self.selected_deadline = dialog.selected_deadline
            self._refresh_deadline_button()

    def clear_deadline(self) -> None:
        self.selected_deadline = None
        self._refresh_deadline_button()

    def _refresh_deadline_button(self) -> None:
        if self.selected_deadline is None:
            self.deadline_button.setText(" Set deadline (optional)")
            self.clear_deadline_button.setVisible(False)
            return

        self.deadline_button.setText(f" {format_deadline_compact(self.selected_deadline)}")
        self.clear_deadline_button.setVisible(True)

    def add_task(self) -> None:
        text = self.task_input.text().strip()
        if not text:
            return

        self.tasks.append(
            {
                "id": max((task["id"] for task in self.tasks), default=0) + 1,
                "text": text,
                "completed": False,
                "deadline": self.selected_deadline.isoformat(timespec="seconds") if self.selected_deadline else None,
            }
        )
        self.task_input.clear()
        self.clear_deadline()
        self.save_tasks()
        self.refresh_list()

    def toggle_task(self, task_id: int, completed: bool) -> None:
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = completed
                break
        self.save_tasks()
        self.refresh_list()

    def delete_task(self, task_id: int) -> None:
        self.tasks = [task for task in self.tasks if task["id"] != task_id]
        self.save_tasks()
        self.refresh_list()

    def refresh_list(self) -> None:
        while self.list_layout.count() > 1:
            item = self.list_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        for task in self.tasks:
            widget = TodoItemWidget(task, self.toggle_task, self.delete_task)
            self.list_layout.insertWidget(self.list_layout.count() - 1, widget)

        done_count = sum(1 for task in self.tasks if task.get("completed"))
        total_count = len(self.tasks)
        self.progress_bar.setRange(0, max(total_count, 1))
        self.progress_bar.setValue(done_count)
        self.progress_bar.setFormat(f"{done_count} of {total_count} done")

        next_deadline_text = self._next_deadline_text()
        self.next_deadline_label.setVisible(bool(next_deadline_text))
        self.next_deadline_label.setText(next_deadline_text)

        has_tasks = total_count > 0
        self.scroll_area.setVisible(has_tasks)
        self.empty_label.setVisible(not has_tasks)

    def _next_deadline_text(self) -> str:
        now = datetime.now()
        tasks_with_deadlines = [
            task
            for task in self.tasks
            if (
                task.get("deadline")
                and not task.get("completed")
                and parse_deadline(task.get("deadline")) is not None
                and (parse_deadline(task.get("deadline")) or now) >= now
            )
        ]
        if not tasks_with_deadlines:
            return ""

        soonest = min(tasks_with_deadlines, key=lambda task: parse_deadline(task["deadline"]) or datetime.max)
        deadline = parse_deadline(soonest["deadline"])
        if deadline is None:
            return ""
        formatted_date = format_deadline_compact(deadline)
        return f"Next up: {soonest['text'][:30]} — {formatted_date}"
