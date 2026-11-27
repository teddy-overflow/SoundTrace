from PySide6.QtCore import QThread, Signal

from soundtrace.services.recognition_service import RecognitionService


class RecognitionWorker(QThread):
    """Выполняет распознавание музыки в отдельном потоке."""

    # Сигнал с результатом распознавания.
    finished_signal = Signal(object, str)

    def __init__(self, file_path):
        super().__init__()

        self.file_path = file_path

    def run(self):
        """Запускает распознавание в рабочем потоке."""

        service = None

        try:
            # Создаём сервис внутри рабочего потока.
            service = RecognitionService()

            # Выполняем распознавание.
            result, message = service.recognize(
                self.file_path
            )

            # Передаём результат главному потоку.
            self.finished_signal.emit(result, message)

        except Exception as error:
            self.finished_signal.emit(
                None,
                f"Ошибка распознавания: {error}",
            )

        finally:
            # Закрываем соединение с базой данных.
            if service is not None:
                service.close()