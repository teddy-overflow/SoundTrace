
from pathlib import Path

from PySide6.QtCore import (
    Qt,
    QVariantAnimation,
    QEasingCurve,
)
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QFrame,
    QProgressBar,
    QSizePolicy,
)

from soundtrace.ui.recognition_worker import RecognitionWorker


class AnimatedButton(QPushButton):
    """Кнопка с плавным изменением цвета при наведении."""

    def __init__(
        self,
        text,
        normal_color,
        hover_color,
        parent=None,
    ):
        super().__init__(text, parent)

        self.normal_color = QColor(normal_color)
        self.hover_color = QColor(hover_color)
        self.current_color = self.normal_color

        self.setMinimumHeight(48)

        self.animation = QVariantAnimation(self)
        self.animation.setDuration(180)
        self.animation.setEasingCurve(
            QEasingCurve.Type.OutCubic
        )

        self.animation.valueChanged.connect(
            self.update_color
        )

        self.update_color(self.normal_color)

    def update_color(self, color):
        """Обновляет цвет кнопки."""

        self.current_color = QColor(color)

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.current_color.name()};
                color: white;
                border: none;
                border-radius: 10px;
                padding: 14px;
                font-size: 14px;
                font-weight: bold;
            }}

            QPushButton:disabled {{
                background-color: #273449;
                color: #64748B;
            }}
        """)

    def animate_to(self, target_color):
        """Запускает анимацию изменения цвета."""

        if not self.isEnabled():
            return

        self.animation.stop()
        self.animation.setStartValue(self.current_color)
        self.animation.setEndValue(target_color)
        self.animation.start()

    def enterEvent(self, event):
        self.animate_to(self.hover_color)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.animate_to(self.normal_color)
        super().leaveEvent(event)


class RecognitionPage(QWidget):
    """Страница распознавания музыкальных композиций."""

    def __init__(self):
        super().__init__()

        self.selected_file = None
        self.worker = None

        self.setup_ui()

    def setup_ui(self):
        """Создаёт элементы интерфейса."""

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(45, 30, 45, 25)
        main_layout.setSpacing(18)

        # Заголовок приложения.
        title = QLabel("SoundTrace")
        title.setObjectName("logo")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("MUSIC RECOGNITION")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Карточка выбора аудиофайла.
        file_panel = QFrame()
        file_panel.setObjectName("panel")

        file_layout = QVBoxLayout(file_panel)
        file_layout.setContentsMargins(24, 20, 24, 20)
        file_layout.setSpacing(12)

        file_title = QLabel("ВЫБРАННЫЙ АУДИОФАЙЛ")
        file_title.setObjectName("sectionTitle")

        self.file_name_label = QLabel("Файл не выбран")
        self.file_name_label.setObjectName("fileName")
        self.file_name_label.setWordWrap(True)
        self.file_name_label.setMinimumHeight(26)

        self.select_button = AnimatedButton(
            "Выбрать аудиофайл",
            "#334155",
            "#475569",
        )
        self.select_button.clicked.connect(self.select_file)

        file_layout.addWidget(file_title)
        file_layout.addWidget(self.file_name_label)
        file_layout.addWidget(self.select_button)

        main_layout.addWidget(file_panel)

        # Кнопка запуска распознавания.
        self.recognize_button = AnimatedButton(
            "Распознать композицию",
            "#2563EB",
            "#3B82F6",
        )
        self.recognize_button.setMinimumHeight(56)
        self.recognize_button.setEnabled(False)
        self.recognize_button.clicked.connect(
            self.recognize_track
        )

        main_layout.addWidget(self.recognize_button)

        # Карточка результата.
        self.result_panel = QFrame()
        self.result_panel.setObjectName("panel")

        result_layout = QVBoxLayout(self.result_panel)
        result_layout.setContentsMargins(24, 20, 24, 22)
        result_layout.setSpacing(12)

        result_title = QLabel("РЕЗУЛЬТАТ РАСПОЗНАВАНИЯ")
        result_title.setObjectName("sectionTitle")

        self.status_label = QLabel("ОЖИДАНИЕ")
        self.status_label.setObjectName("statusWaiting")

        # Название и исполнитель находятся в отдельной группе.
        track_info_layout = QVBoxLayout()
        track_info_layout.setContentsMargins(0, 4, 0, 4)
        track_info_layout.setSpacing(5)

        self.track_title_label = QLabel(
            "Пока ничего не распознано"
        )
        self.track_title_label.setObjectName("trackTitle")
        self.track_title_label.setWordWrap(True)
        self.track_title_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )
        self.track_title_label.setMinimumHeight(38)

        self.artist_label = QLabel(
            "Выберите аудиофайл для начала работы"
        )
        self.artist_label.setObjectName("artistName")
        self.artist_label.setWordWrap(True)
        self.artist_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )
        self.artist_label.setMinimumHeight(26)

        track_info_layout.addWidget(self.track_title_label)
        track_info_layout.addWidget(self.artist_label)

        # Процент сходства.
        score_layout = QHBoxLayout()

        score_description = QLabel("Сходство отпечатков")
        score_description.setObjectName("subtitle")

        self.score_label = QLabel("--")
        self.score_label.setObjectName("score")

        score_layout.addWidget(score_description)
        score_layout.addStretch()
        score_layout.addWidget(self.score_label)

        self.score_bar = QProgressBar()
        self.score_bar.setRange(0, 100)
        self.score_bar.setValue(0)
        self.score_bar.setTextVisible(False)

        self.message_label = QLabel(
            "После распознавания здесь появится результат."
        )
        self.message_label.setObjectName("message")
        self.message_label.setWordWrap(True)

        result_layout.addWidget(result_title)
        result_layout.addWidget(self.status_label)
        result_layout.addLayout(track_info_layout)
        result_layout.addSpacing(5)
        result_layout.addLayout(score_layout)
        result_layout.addWidget(self.score_bar)
        result_layout.addWidget(self.message_label)

        main_layout.addWidget(self.result_panel)

        main_layout.addStretch()

        # Подпись внизу.
        footer = QLabel("SoundTrace © 2026")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(footer)

    def select_file(self):
        """Открывает диалог выбора аудиофайла."""

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите аудиофайл",
            "",
            "Аудиофайлы (*.mp3 *.wav *.flac *.ogg *.m4a)",
        )

        if not file_path:
            return

        self.selected_file = file_path

        # Показываем имя выбранного файла.
        self.file_name_label.setText(
            Path(file_path).name
        )

        # Меняем текст кнопки.
        self.select_button.setText(
            "Изменить аудиофайл"
        )

        self.recognize_button.setEnabled(True)

        # Сбрасываем предыдущий результат.
        self.status_label.setText(
            "ГОТОВ К РАСПОЗНАВАНИЮ"
        )
        self.status_label.setObjectName("statusWaiting")
        self.refresh_status_style()

        self.track_title_label.setText(
            "Ожидание результата"
        )
        self.artist_label.setText(
            "Нажмите кнопку распознавания"
        )

        self.score_label.setText("--")
        self.score_bar.setValue(0)

        self.message_label.setText(
            "Выбранный файл готов к обработке."
        )

    def recognize_track(self):
        """Запускает распознавание в отдельном потоке."""

        if not self.selected_file:
            return

        self.recognize_button.setEnabled(False)
        self.select_button.setEnabled(False)

        self.status_label.setText(
            "ИДЁТ РАСПОЗНАВАНИЕ"
        )
        self.status_label.setObjectName("statusWaiting")
        self.refresh_status_style()

        self.track_title_label.setText(
            "Анализ аудио..."
        )
        self.artist_label.setText(
            "Пожалуйста, подождите"
        )

        self.score_label.setText("--")
        self.score_bar.setValue(0)

        self.message_label.setText(
            "Создаём акустический отпечаток и сравниваем "
            "его с музыкальной библиотекой."
        )

        # Создаём рабочий поток.
        self.worker = RecognitionWorker(self.selected_file)

        # Подключаем получение результата.
        self.worker.finished_signal.connect(
            self.handle_recognition_result
        )

        # Запускаем распознавание.
        self.worker.start()

    def handle_recognition_result(self, result, message):
        """Обрабатывает результат из рабочего потока."""

        if result is not None:
            self.show_result(result)

        elif message == "Композиция не найдена.":
            self.show_not_found(message)

        else:
            self.show_error(message)

        # Возвращаем доступность кнопок.
        self.recognize_button.setEnabled(True)
        self.select_button.setEnabled(True)

    def show_error(self, message):
        """Отображает ошибку при распознавании."""

        self.status_label.setText("ОШИБКА РАСПОЗНАВАНИЯ")
        self.status_label.setObjectName("statusError")
        self.refresh_status_style()

        self.track_title_label.setText(
            "Не удалось выполнить распознавание"
        )
        self.artist_label.setText("")

        self.score_label.setText("--")
        self.score_bar.setValue(0)

        self.message_label.setText(message)

    def show_result(self, result):
        """Отображает информацию о найденной композиции."""

        title = result["title"]
        artist = result["artist"]
        score = result["score"]

        percentage = max(0, min(100, round(score * 100)))

        self.status_label.setText(
            "✓  КОМПОЗИЦИЯ НАЙДЕНА"
        )
        self.status_label.setObjectName("statusSuccess")
        self.refresh_status_style()

        self.track_title_label.setText(title)
        self.artist_label.setText(artist)

        self.score_label.setText(
            f"{percentage}%"
        )
        self.score_bar.setValue(percentage)

        self.message_label.setText(
            "Акустический отпечаток сопоставлен "
            "с композицией из музыкальной библиотеки."
        )

    def show_not_found(self, message):
        """Отображает сообщение, если композиция не найдена."""

        self.status_label.setText(
            "КОМПОЗИЦИЯ НЕ НАЙДЕНА"
        )
        self.status_label.setObjectName("statusError")
        self.refresh_status_style()

        self.track_title_label.setText(
            "Совпадений не обнаружено"
        )
        self.artist_label.setText("")

        self.score_label.setText("--")
        self.score_bar.setValue(0)

        self.message_label.setText(message)

    def refresh_status_style(self):
        """Обновляет стиль надписи состояния."""

        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.update()

    def close_service(self):
        """Ожидает завершения распознавания при закрытии приложения."""

        if self.worker is not None and self.worker.isRunning():
            self.worker.wait()
