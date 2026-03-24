import sys
from pathlib import Path

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from ui.menu import PastelDeskHome


def load_stylesheet() -> str:
    theme_path = Path(__file__).resolve().parent / "theme" / "theme.qss"
    return theme_path.read_text(encoding="utf-8") if theme_path.exists() else ""


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("PastelDesk")
    app.setFont(QFont("Segoe UI", 11))
    app.setStyleSheet(load_stylesheet())

    window = PastelDeskHome()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
