from PySide6.QtWidgets import QMainWindow

from soundtrace.ui.styles import APP_STYLES
from soundtrace.ui.pages.recognition_page import RecognitionPage


class MainWindow(QMainWindow):
    """Главное окно приложения SoundTrace."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("SoundTrace")
        self.resize(900, 750)
        self.setMinimumSize(680, 650)

        # Создаём страницу распознавания.
        self.recognition_page = RecognitionPage()

        # Устанавливаем её в главное окно.
        self.setCentralWidget(self.recognition_page)

        # Применяем оформление.
        self.setStyleSheet(APP_STYLES)

    def closeEvent(self, event):
        """Корректно закрывает приложение."""

        self.recognition_page.close_service()
        event.accept()