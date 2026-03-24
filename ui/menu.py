from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from features.mood import MoodWindow
from features.notes import NotesWindow
from features.pomodoro import PomodoroWindow
from features.todo import TodoWindow
from ui.base_page import BasePage, rounded_pixmap


class MenuWindow(BasePage):
    def __init__(self, home_window: "PastelDeskHome") -> None:
        super().__init__("PastelDesk Menu", "mascot_proud.jpg", "🌸", back_callback=self.go_home)
        self.home_window = home_window
        self.todo_window: TodoWindow | None = None
        self.mood_window: MoodWindow | None = None
        self.pomodoro_window: PomodoroWindow | None = None
        self.notes_window: NotesWindow | None = None

        prompt = QLabel("Pick a focus lane for today.")
        prompt.setObjectName("sectionTitle")
        self.content_layout.addWidget(prompt)

        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(14)

        items = [
            ("📋  To-Do", "Plan your day and tick off tasks.", self.open_todo, "Open To-Do"),
            ("🌸  Mood", "Capture how you feel each day.", self.open_mood, "Open Mood"),
            ("⏳  Pomodoro", "Keep your focus sessions gentle and steady.", self.open_pomodoro, "Open Pomodoro"),
            ("✏️  Notes", "Write down ideas and let them auto-save.", self.open_notes, "Open Notes"),
        ]

        for index, (title, description, action, button_text) in enumerate(items):
            card = QFrame()
            card.setObjectName("menuTile")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 18, 20, 18)
            card_layout.setSpacing(8)

            heading = QLabel(title)
            heading.setObjectName("tileTitle")
            card_layout.addWidget(heading)

            body = QLabel(description)
            body.setObjectName("tileBody")
            body.setWordWrap(True)
            card_layout.addWidget(body, 1)

            button = QPushButton(button_text)
            button.setObjectName("primaryButton")
            button.clicked.connect(action)
            card_layout.addWidget(button)

            grid.addWidget(card, index // 2, index % 2)

        self.content_layout.addLayout(grid)

    def go_home(self) -> None:
        self.home_window.show()
        self.close()

    def open_todo(self) -> None:
        if self.todo_window is None:
            self.todo_window = TodoWindow(back_callback=self._show_menu_again)
        self.todo_window.show()
        self.todo_window.raise_()
        self.todo_window.activateWindow()
        self.hide()

    def open_mood(self) -> None:
        if self.mood_window is None:
            self.mood_window = MoodWindow(back_callback=self._show_menu_again)
        self.mood_window.show()
        self.mood_window.raise_()
        self.mood_window.activateWindow()
        self.hide()

    def open_pomodoro(self) -> None:
        if self.pomodoro_window is None:
            self.pomodoro_window = PomodoroWindow(back_callback=self._show_menu_again)
        self.pomodoro_window.show()
        self.pomodoro_window.raise_()
        self.pomodoro_window.activateWindow()
        self.hide()

    def open_notes(self) -> None:
        if self.notes_window is None:
            self.notes_window = NotesWindow(back_callback=self._show_menu_again)
        self.notes_window.show()
        self.notes_window.raise_()
        self.notes_window.activateWindow()
        self.hide()

    def _show_menu_again(self) -> None:
        self.show()
        self.raise_()
        self.activateWindow()


class PastelDeskHome(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PastelDesk 🐰")
        self.setMinimumSize(900, 600)
        self.resize(900, 600)
        self.menu_window: MenuWindow | None = None

        central = QWidget()
        central.setObjectName("windowRoot")
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(28, 24, 28, 20)
        outer.setSpacing(16)

        hero = QFrame()
        hero.setObjectName("heroCard")
        layout = QHBoxLayout(hero)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(28)

        left = QVBoxLayout()
        left.setSpacing(12)

        eyebrow = QLabel("✦  YOUR GENTLE PRODUCTIVITY CORNER  ✦")
        eyebrow.setObjectName("eyebrow")
        left.addWidget(eyebrow)

        title = QLabel("Meet PastelDesk, your gentle little work companion.")
        title.setObjectName("homeTitle")
        title.setWordWrap(True)
        left.addWidget(title)

        subtitle = QLabel(
            "Track tasks, log moods, run focus timers, and keep notes in one calm desktop app."
        )
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        left.addWidget(subtitle)

        actions = QHBoxLayout()
        actions.setSpacing(12)

        start_button = QPushButton("Start")
        start_button.setObjectName("primaryButton")
        start_button.clicked.connect(self.open_menu)
        actions.addWidget(start_button, 0, Qt.AlignmentFlag.AlignLeft)

        peek_button = QPushButton("Open Notes")
        peek_button.setObjectName("secondaryButton")
        peek_button.clicked.connect(self.open_notes_directly)
        actions.addWidget(peek_button, 0, Qt.AlignmentFlag.AlignLeft)
        actions.addStretch(1)

        left.addLayout(actions)
        left.addStretch(1)
        layout.addLayout(left, 1)

        mascot = QLabel()
        mascot.setObjectName("heroMascot")
        mascot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mascot.setMinimumSize(250, 250)
        mascot.setPixmap(rounded_pixmap("mascot_happy.jpg", 230, 230, 44))
        layout.addWidget(mascot, 0, Qt.AlignmentFlag.AlignCenter)

        outer.addWidget(hero, 1)

        vibe_panel = QFrame()
        vibe_panel.setObjectName("infoStrip")
        vibe_layout = QVBoxLayout(vibe_panel)
        vibe_layout.setContentsMargins(24, 18, 24, 18)
        vibe_layout.setSpacing(14)

        vibe_header = QHBoxLayout()
        vibe_header.setSpacing(12)

        vibe_title = QLabel("Tiny Desk Magic")
        vibe_title.setObjectName("sectionTitle")
        vibe_header.addWidget(vibe_title)

        vibe_note = QLabel("Pick a lane, collect a little win, and let the mascot root for you.")
        vibe_note.setObjectName("pageSubtitle")
        vibe_note.setWordWrap(True)
        vibe_header.addWidget(vibe_note, 1)
        vibe_layout.addLayout(vibe_header)

        sparkle_row = QGridLayout()
        sparkle_row.setHorizontalSpacing(14)
        sparkle_row.setVerticalSpacing(14)

        sparkles = [
            ("Warm-Up", "Open Mood first and name the vibe before the day starts sprinting."),
            ("Lucky Move", "Run one pomodoro and treat the first finished task like a tiny level-up."),
            ("Soft Ending", "Leave yourself one note before closing the app so tomorrow starts lighter."),
        ]

        for index, (title_text, body_text) in enumerate(sparkles):
            sparkle_card = QFrame()
            sparkle_card.setObjectName("sparkleCard")
            sparkle_layout = QVBoxLayout(sparkle_card)
            sparkle_layout.setContentsMargins(16, 14, 16, 14)
            sparkle_layout.setSpacing(6)

            sparkle_title = QLabel(title_text)
            sparkle_title.setObjectName("sparkleTitle")
            sparkle_layout.addWidget(sparkle_title)

            sparkle_body = QLabel(body_text)
            sparkle_body.setObjectName("sparkleBody")
            sparkle_body.setWordWrap(True)
            sparkle_layout.addWidget(sparkle_body)

            sparkle_row.addWidget(sparkle_card, 0, index)

        vibe_layout.addLayout(sparkle_row)
        outer.addWidget(vibe_panel)

    def open_menu(self) -> None:
        if self.menu_window is None:
            self.menu_window = MenuWindow(self)
        self.menu_window.show()
        self.menu_window.raise_()
        self.menu_window.activateWindow()
        self.hide()

    def open_notes_directly(self) -> None:
        if self.menu_window is None:
            self.menu_window = MenuWindow(self)
        self.menu_window.open_notes()
