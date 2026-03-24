from __future__ import annotations

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ui.base_page import BasePage


DEFAULT_FOCUS_MINUTES = 25
DEFAULT_BREAK_MINUTES = 5


class PomodoroWindow(BasePage):
    def __init__(self, back_callback=None) -> None:
        super().__init__("Pomodoro", "mascot_music.jpg", "⏳", back_callback=back_callback, window_size=(860, 780))
        self.is_focus_session = True
        self.remaining_seconds = DEFAULT_FOCUS_MINUTES * 60
        self.total_seconds = DEFAULT_FOCUS_MINUTES * 60
        self.sessions_completed = 0

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)

        self.content_layout.setSpacing(4)
        self.content_layout.setContentsMargins(18, 8, 18, 10)

        title = QLabel("Focus in calm bursts and take soft little breaks.")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setContentsMargins(0, 0, 0, 0)
        self.content_layout.addWidget(title, 0, Qt.AlignmentFlag.AlignHCenter)

        self.session_label = QLabel()
        self.session_label.setObjectName("sessionLabel")
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.session_label.setContentsMargins(0, 0, 0, 0)
        self.content_layout.addWidget(self.session_label, 0, Qt.AlignmentFlag.AlignHCenter)

        self.countdown_label = QLabel()
        self.countdown_label.setObjectName("countdownLabel")
        self.countdown_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.countdown_label.setMinimumHeight(38)
        self.countdown_label.setContentsMargins(0, 0, 0, 0)
        self.content_layout.addWidget(self.countdown_label, 0, Qt.AlignmentFlag.AlignHCenter)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        self.content_layout.addWidget(self.progress_bar)

        duration_section = QFrame()
        duration_section.setObjectName("pomodoroDurationSection")
        duration_section.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        duration_section_layout = QVBoxLayout(duration_section)
        duration_section_layout.setContentsMargins(16, 10, 16, 14)
        duration_section_layout.setSpacing(8)

        duration_title = QLabel("Session Lengths")
        duration_title.setObjectName("tileTitle")
        duration_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        duration_section_layout.addWidget(duration_title, 0, Qt.AlignmentFlag.AlignHCenter)

        self.focus_input = QLineEdit(str(DEFAULT_FOCUS_MINUTES))
        self.focus_input.setObjectName("pomodoroDurationInput")
        self.focus_input.setValidator(QIntValidator(1, 180, self))
        self.focus_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.focus_input.setFixedSize(88, 44)
        self.focus_input.editingFinished.connect(self.update_durations)

        self.break_input = QLineEdit(str(DEFAULT_BREAK_MINUTES))
        self.break_input.setObjectName("pomodoroDurationInput")
        self.break_input.setValidator(QIntValidator(1, 60, self))
        self.break_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.break_input.setFixedSize(88, 44)
        self.break_input.editingFinished.connect(self.update_durations)

        duration_row = QWidget()
        duration_layout = QHBoxLayout(duration_row)
        duration_layout.setContentsMargins(0, 2, 0, 0)
        duration_layout.setSpacing(16)
        duration_layout.addWidget(self._build_duration_field("Focus (min)", self.focus_input))
        duration_layout.addWidget(self._build_duration_field("Break (min)", self.break_input))
        duration_row.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)

        duration_section_layout.addWidget(duration_row, 0, Qt.AlignmentFlag.AlignHCenter)

        controls_widget = QWidget()
        controls_widget.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        controls = QHBoxLayout(controls_widget)
        controls.setContentsMargins(0, 4, 0, 0)
        controls.setSpacing(8)

        start_button = QPushButton("Start")
        start_button.setObjectName("primaryButton")
        start_button.setFixedSize(150, 46)
        start_button.clicked.connect(self.start_timer)
        controls.addWidget(start_button)

        pause_button = QPushButton("Pause")
        pause_button.setObjectName("secondaryButton")
        pause_button.setFixedSize(100, 46)
        pause_button.clicked.connect(self.pause_timer)
        controls.addWidget(pause_button)

        reset_button = QPushButton("Reset")
        reset_button.setFixedSize(100, 46)
        reset_button.clicked.connect(self.reset_timer)
        controls.addWidget(reset_button)

        duration_section_layout.addWidget(controls_widget, 0, Qt.AlignmentFlag.AlignHCenter)

        self.streak_label = QLabel()
        self.streak_label.setObjectName("softLabel")
        self.streak_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        duration_section_layout.addWidget(self.streak_label)

        self.content_layout.addWidget(duration_section)

        tip_card = QFrame()
        tip_card.setObjectName("miniCard")
        tip_layout = QVBoxLayout(tip_card)
        tip_layout.setContentsMargins(16, 10, 16, 10)
        tip_layout.setSpacing(4)

        tip_title = QLabel("Flow")
        tip_title.setObjectName("tileTitle")
        tip_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tip_layout.addWidget(tip_title)

        self.tip_body = QLabel()
        self.tip_body.setObjectName("tileBody")
        self.tip_body.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tip_body.setWordWrap(True)
        tip_layout.addWidget(self.tip_body)
        self.content_layout.addWidget(tip_card)

        self.update_tip_text()
        self.update_display()

    def focus_seconds(self) -> int:
        return self._duration_value(self.focus_input, DEFAULT_FOCUS_MINUTES) * 60

    def break_seconds(self) -> int:
        return self._duration_value(self.break_input, DEFAULT_BREAK_MINUTES) * 60

    def current_session_seconds(self) -> int:
        return self.focus_seconds() if self.is_focus_session else self.break_seconds()

    def update_tip_text(self) -> None:
        self.tip_body.setText(
            f"{self._duration_value(self.focus_input, DEFAULT_FOCUS_MINUTES)} min focus -> "
            f"{self._duration_value(self.break_input, DEFAULT_BREAK_MINUTES)} min break -> repeat."
        )

    def update_durations(self) -> None:
        self._normalize_duration_input(self.focus_input, DEFAULT_FOCUS_MINUTES)
        self._normalize_duration_input(self.break_input, DEFAULT_BREAK_MINUTES)
        self.update_tip_text()
        if self.timer.isActive():
            return
        self.remaining_seconds = self.current_session_seconds()
        self.total_seconds = self.remaining_seconds
        self.update_display()

    def _duration_value(self, field: QLineEdit, fallback: int) -> int:
        text = field.text().strip()
        return int(text) if text else fallback

    def _normalize_duration_input(self, field: QLineEdit, fallback: int) -> None:
        if not field.text().strip():
            field.setText(str(fallback))

    def _build_duration_field(self, title: str, field: QLineEdit) -> QWidget:
        container = QWidget()
        container.setFixedWidth(180)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        label = QLabel(title)
        label.setObjectName("pomodoroDurationLabel")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        layout.addWidget(field, 0, Qt.AlignmentFlag.AlignCenter)
        return container

    def start_timer(self) -> None:
        if not self.timer.isActive():
            self.timer.start()

    def pause_timer(self) -> None:
        self.timer.stop()

    def reset_timer(self) -> None:
        self.timer.stop()
        self.remaining_seconds = self.current_session_seconds()
        self.total_seconds = self.remaining_seconds
        self.update_display()

    def tick(self) -> None:
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.update_display()
            return
        if self.is_focus_session:
            self.sessions_completed += 1
        self.is_focus_session = not self.is_focus_session
        self.remaining_seconds = self.current_session_seconds()
        self.total_seconds = self.remaining_seconds
        self.update_display()

    def update_display(self) -> None:
        minutes, seconds = divmod(self.remaining_seconds, 60)
        if self.is_focus_session:
            self.session_label.setText("Focus Session")
            self.session_label.setStyleSheet("color: #4a6040; font-weight: 800;")
            chunk_start, chunk_end = "#b4ddb8", "#88c8a0"
        else:
            self.session_label.setText("Break Time")
            self.session_label.setStyleSheet("color: #a05060; font-weight: 800;")
            chunk_start, chunk_end = "#f4c8d4", "#e59db2"

        self.countdown_label.setText(f"{minutes:02d}:{seconds:02d}")
        self.progress_bar.setRange(0, self.total_seconds)
        self.progress_bar.setValue(self.total_seconds - self.remaining_seconds)
        self.progress_bar.setStyleSheet(
            "QProgressBar {"
            "min-height: 12px;"
            "border: 2px solid #d5b8a8;"
            "border-radius: 6px;"
            "background-color: #fff6f2;"
            "}"
            "QProgressBar::chunk {"
            "border-radius: 6px;"
            f"background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0, stop: 0 {chunk_start}, stop: 1 {chunk_end});"
            "}"
        )

        if self.sessions_completed == 0:
            self.streak_label.setText("Start your first focus block")
        elif self.sessions_completed < 4:
            suffix = "s" if self.sessions_completed > 1 else ""
            self.streak_label.setText(f"{self.sessions_completed} session{suffix} done today - keep going!")
        else:
            self.streak_label.setText(f"{self.sessions_completed} sessions! Take a proper break soon.")
