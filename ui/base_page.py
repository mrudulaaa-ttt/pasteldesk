from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PyQt6.QtGui import QIcon, QPainter, QPainterPath, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = PROJECT_ROOT / "assets"
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)


def asset_path(filename: str) -> str:
    return str(ASSETS_DIR / filename)


def rounded_pixmap(filename: str, width: int, height: int, radius: float) -> QPixmap:
    source = QPixmap(asset_path(filename))
    if source.isNull():
        return QPixmap()

    scaled = source.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )

    result = QPixmap(width, height)
    result.fill(Qt.GlobalColor.transparent)

    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    path = QPainterPath()
    path.addRoundedRect(0, 0, width, height, radius, radius)
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, scaled)
    painter.end()
    return result


def rounded_icon(filename: str, width: int, height: int, radius: float) -> QIcon:
    return QIcon(rounded_pixmap(filename, width, height, radius))


class BasePage(QMainWindow):
    def __init__(
        self,
        title_text: str,
        mascot_file: str,
        emoji: str = "",
        back_callback=None,
        window_size: tuple[int, int] = (820, 560),
    ) -> None:
        super().__init__()
        self._back_callback = back_callback
        self.setWindowTitle(f"{title_text} {emoji}".strip())
        self.setMinimumSize(*window_size)
        self.resize(*window_size)

        central = QWidget()
        central.setObjectName("windowRoot")
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(24, 20, 24, 20)
        root_layout.setSpacing(16)

        header = QFrame()
        header.setObjectName("heroCard")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 18, 20, 18)
        header_layout.setSpacing(16)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(8)

        header_row = QHBoxLayout()
        header_row.setSpacing(10)

        self.back_button = QPushButton("← Menu")
        self.back_button.setObjectName("secondaryButton")
        self.back_button.setVisible(back_callback is not None)
        if back_callback is not None:
            self.back_button.clicked.connect(self._handle_back)
        header_row.addWidget(self.back_button, 0, Qt.AlignmentFlag.AlignLeft)
        header_row.addStretch(1)
        text_layout.addLayout(header_row)

        title = QLabel(title_text.upper())
        title.setObjectName("pageTitle")
        text_layout.addWidget(title)

        subtitle = QLabel("A soft productivity corner for small daily wins.")
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        text_layout.addWidget(subtitle)
        text_layout.addStretch(1)

        header_layout.addLayout(text_layout, 1)

        mascot = QLabel()
        mascot.setObjectName("mascotBadge")
        mascot.setFixedSize(120, 120)
        mascot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pixmap = rounded_pixmap(mascot_file, 106, 106, 24)
        if not pixmap.isNull():
            mascot.setPixmap(pixmap)
        header_layout.addWidget(mascot, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        root_layout.addWidget(header)

        self.content_card = QFrame()
        self.content_card.setObjectName("contentCard")
        self.content_layout = QVBoxLayout(self.content_card)
        self.content_layout.setContentsMargins(22, 22, 22, 22)
        self.content_layout.setSpacing(12)
        root_layout.addWidget(self.content_card, 1)

        self._fade_animation: QPropertyAnimation | None = None

    def fade_in(self) -> None:
        self.setWindowOpacity(0.0)
        self._fade_animation = QPropertyAnimation(self, b"windowOpacity", self)
        self._fade_animation.setDuration(220)
        self._fade_animation.setStartValue(0.0)
        self._fade_animation.setEndValue(1.0)
        self._fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._fade_animation.start()

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self.fade_in()

    def _handle_back(self) -> None:
        if self._back_callback is not None:
            self._back_callback()
        self.close()
