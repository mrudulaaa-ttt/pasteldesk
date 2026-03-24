from __future__ import annotations

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTextEdit

from ui.base_page import BasePage, DATA_DIR


NOTES_FILE = DATA_DIR / "notes.txt"


class NotesWindow(BasePage):
    def __init__(self, back_callback=None) -> None:
        super().__init__("Notes", "mascot_shy.jpg", "", back_callback=back_callback)

        title = QLabel("Jot things down before they slip away.")
        title.setObjectName("sectionTitle")
        self.content_layout.addWidget(title)

        actions = QHBoxLayout()
        save_button = QPushButton("Save Now")
        save_button.setObjectName("primaryButton")
        save_button.clicked.connect(self.save_notes)
        actions.addWidget(save_button)

        self.status_label = QLabel("Saved locally")
        self.status_label.setObjectName("softLabel")
        actions.addWidget(self.status_label)
        actions.addStretch(1)
        self.content_layout.addLayout(actions)

        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Write your notes here...")
        self.editor.setPlainText(self.load_notes())
        self.editor.textChanged.connect(self.queue_autosave)
        self.content_layout.addWidget(self.editor, 1)

        self.autosave_timer = QTimer(self)
        self.autosave_timer.setSingleShot(True)
        self.autosave_timer.setInterval(700)
        self.autosave_timer.timeout.connect(self.save_notes)

    def load_notes(self) -> str:
        return NOTES_FILE.read_text(encoding="utf-8") if NOTES_FILE.exists() else ""

    def queue_autosave(self) -> None:
        self.status_label.setText("Typing...")
        self.autosave_timer.start()

    def save_notes(self) -> None:
        NOTES_FILE.write_text(self.editor.toPlainText(), encoding="utf-8")
        self.status_label.setText("Auto-saved")
