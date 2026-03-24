from __future__ import annotations

import json
from datetime import date, datetime

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.base_page import BasePage, DATA_DIR, rounded_icon, rounded_pixmap


MOOD_FILE = DATA_DIR / "moods.json"
MOODS = [
    {
        "name": "Joyful",
        "slug": "joyful",
        "mascot": "mascot_happy.jpg",
        "color": "#F6C7D7",
        "tip": "Ride the good energy by finishing one meaningful task and sharing a small win with yourself.",
    },
    {
        "name": "Calm",
        "slug": "calm",
        "mascot": "mascot_calm.jpg",
        "color": "#CFE8D6",
        "tip": "This is a great moment for deep work. Pick one priority and protect your quiet pace.",
    },
    {
        "name": "Focused",
        "slug": "focused",
        "mascot": "mascot_proud.jpg",
        "color": "#C9D7F8",
        "tip": "Lean into the momentum. Try a pomodoro block and keep distractions outside the next 25 minutes.",
    },
    {
        "name": "Sleepy",
        "slug": "sleepy",
        "mascot": "mascot_sleep.jpg",
        "color": "#DCCEF4",
        "tip": "Shrink the workload. Choose a tiny task, sip some water, and let slow progress still count.",
    },
    {
        "name": "Overwhelmed",
        "slug": "overwhelmed",
        "mascot": "mascot_tired.jpg",
        "color": "#F6D3B8",
        "tip": "Pause and simplify. Write down the next single step only, then ignore everything else for ten minutes.",
    },
    {
        "name": "Sad",
        "slug": "sad",
        "mascot": "mascot_cry.jpg",
        "color": "#BFD5E8",
        "tip": "Be gentle with the day. Keep expectations light and focus on comfort, care, and one easy win.",
    },
]
MOOD_MAP = {mood["name"]: mood for mood in MOODS}


class MoodWindow(BasePage):
    def __init__(self, back_callback=None) -> None:
        super().__init__(
            "Mood Tracker",
            "mascot_love.jpg",
            back_callback=back_callback,
            window_size=(920, 720),
        )
        self.entries = self.load_entries()

        title = QLabel("How are you feeling today?")
        title.setObjectName("sectionTitle")
        self.content_layout.addWidget(title)

        mood_grid = QGridLayout()
        mood_grid.setHorizontalSpacing(14)
        mood_grid.setVerticalSpacing(14)

        for index, mood in enumerate(MOODS):
            button = QPushButton(mood["name"])
            button.setObjectName("moodButton")
            button.setProperty("mood", mood["slug"])
            button.setIcon(rounded_icon(mood["mascot"], 58, 58, 12))
            button.setIconSize(QSize(58, 58))
            button.setMinimumHeight(88)
            button.clicked.connect(lambda _checked=False, chosen=mood: self.save_today_mood(chosen))
            mood_grid.addWidget(button, index // 3, index % 3)

        self.content_layout.addLayout(mood_grid)

        info_row = QHBoxLayout()
        info_row.setSpacing(14)

        self.today_card = QFrame()
        self.today_card.setObjectName("moodSummaryCard")
        self.today_card.setMinimumHeight(200)
        today_layout = QVBoxLayout(self.today_card)
        today_layout.setContentsMargins(18, 18, 18, 18)
        today_layout.setSpacing(12)

        today_title = QLabel("Today's Mood")
        today_title.setObjectName("tileTitle")
        today_layout.addWidget(today_title)

        today_body = QHBoxLayout()
        today_body.setSpacing(14)

        self.today_mascot = QLabel()
        self.today_mascot.setObjectName("moodPreviewImage")
        self.today_mascot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.today_mascot.setFixedSize(130, 130)
        today_body.addWidget(self.today_mascot, 0, Qt.AlignmentFlag.AlignTop)

        today_text = QVBoxLayout()
        today_text.setSpacing(8)

        self.today_label = QLabel()
        self.today_label.setObjectName("moodToday")
        self.today_label.setWordWrap(True)
        today_text.addWidget(self.today_label)

        self.today_date_label = QLabel()
        self.today_date_label.setObjectName("softLabel")
        today_text.addWidget(self.today_date_label)

        self.tip_intro_label = QLabel()
        self.tip_intro_label.setObjectName("moodTipHeadline")
        self.tip_intro_label.setWordWrap(True)
        today_text.addWidget(self.tip_intro_label)

        self.tip_label = QLabel()
        self.tip_label.setObjectName("moodTip")
        self.tip_label.setMaximumWidth(340)
        self.tip_label.setWordWrap(True)
        today_text.addWidget(self.tip_label)
        today_text.addStretch(1)

        today_body.addLayout(today_text, 1)
        today_layout.addLayout(today_body)
        info_row.addWidget(self.today_card, 3)

        side_column = QVBoxLayout()
        side_column.setSpacing(14)

        history_card = QFrame()
        history_card.setObjectName("miniCard")
        history_card.setMinimumHeight(160)
        history_layout = QVBoxLayout(history_card)
        history_layout.setContentsMargins(18, 18, 18, 18)
        history_layout.setSpacing(10)

        history_title = QLabel("Recent History")
        history_title.setObjectName("tileTitle")
        history_layout.addWidget(history_title)

        self.history_list = QListWidget()
        self.history_list.setObjectName("historyList")
        self.history_list.setIconSize(QSize(28, 28))
        self.history_list.setMaximumHeight(120)
        history_layout.addWidget(self.history_list, 1)
        side_column.addWidget(history_card, 1)

        info_row.addLayout(side_column, 2)
        info_container = QWidget()
        info_container.setLayout(info_row)

        info_scroll = QScrollArea()
        info_scroll.setWidgetResizable(True)
        info_scroll.setFrameShape(QFrame.Shape.NoFrame)
        info_scroll.setWidget(info_container)
        self.content_layout.addWidget(info_scroll, 1)

        self.refresh_history()

    def load_entries(self) -> list[dict]:
        if not MOOD_FILE.exists():
            return []
        try:
            return json.loads(MOOD_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []

    def save_entries(self) -> None:
        MOOD_FILE.write_text(json.dumps(self.entries, indent=2), encoding="utf-8")

    def save_today_mood(self, mood: dict) -> None:
        timestamp = datetime.now()
        entry = {
            "date": timestamp.date().isoformat(),
            "time": timestamp.strftime("%H:%M"),
            "timestamp": timestamp.isoformat(timespec="seconds"),
            "mood": mood["name"],
            "slug": mood["slug"],
            "mascot": mood["mascot"],
            "tip": mood["tip"],
        }

        self.entries.append(entry)
        self.entries = sorted(self.entries, key=self._entry_sort_key, reverse=True)
        self.save_entries()
        self.refresh_history()

    def refresh_history(self) -> None:
        self.history_list.clear()
        today = date.today().isoformat()
        today_entries = [entry for entry in self.entries if entry.get("date") == today]
        today_entry = max(today_entries, key=self._entry_sort_key) if today_entries else None

        if today_entry is None:
            self.today_card.setProperty("mood", "neutral")
            self._refresh_styles(self.today_card)
            self.today_label.setText("No mood logged today yet.")
            self.today_date_label.setText("Choose the mascot that matches your day.")
            self.tip_intro_label.setText("Gentle tip")
            self.tip_label.setText("A quick mood check-in can make the rest of the day feel easier to manage.")
            self.today_mascot.setPixmap(rounded_pixmap("mascot_love.jpg", 112, 112, 24))
        else:
            mood = MOOD_MAP.get(today_entry["mood"], MOODS[0])
            self.today_card.setProperty("mood", mood["slug"])
            self._refresh_styles(self.today_card)
            self.today_label.setText(today_entry["mood"])
            self.today_date_label.setText(
                f"Logged for {today_entry['date']} at {self._entry_time_text(today_entry)}"
            )
            self.tip_intro_label.setText("Gentle tip")
            self.tip_label.setText(today_entry.get("tip", mood["tip"]))
            self.today_mascot.setPixmap(rounded_pixmap(today_entry["mascot"], 112, 112, 24))

        for entry in self.entries[:10]:
            mood = MOOD_MAP.get(entry["mood"], MOODS[0])
            item = QListWidgetItem(
                rounded_icon(entry["mascot"], 28, 28, 8),
                f"{entry['date']}  {self._entry_time_text(entry)}  {entry['mood']}",
            )
            item.setToolTip(mood["tip"])
            self.history_list.addItem(item)

    def _refresh_styles(self, widget: QFrame) -> None:
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()

    def _entry_sort_key(self, entry: dict) -> datetime:
        timestamp = entry.get("timestamp")
        if timestamp:
            try:
                return datetime.fromisoformat(timestamp)
            except ValueError:
                pass

        date_text = entry.get("date", "1970-01-01")
        time_text = entry.get("time", "00:00")
        try:
            return datetime.fromisoformat(f"{date_text}T{time_text}:00")
        except ValueError:
            return datetime.min

    def _entry_time_text(self, entry: dict) -> str:
        timestamp = entry.get("timestamp")
        if timestamp:
            try:
                return datetime.fromisoformat(timestamp).strftime("%H:%M")
            except ValueError:
                pass
        return entry.get("time", "--:--")
