import sys

from PySide6.QtWidgets import QApplication

from soundtrace.ui.main_window import MainWindow


def main():
    """Запускает приложение SoundTrace."""

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()