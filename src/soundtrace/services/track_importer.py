from pathlib import Path
import shutil
from soundtrace.services.audio_validator import AudioValidator
from soundtrace.services.fingerprint_generator import FingerprintGenerator
from soundtrace.database import Database


class TrackImporter:
    """Импортирует музыкальные файлы в библиотеку SoundTrace."""

    def __init__(self):
        # Определяем путь к папке с музыкальной библиотекой.
        self.library_path = (
            Path(__file__).resolve().parents[3]
            / "data"
            / "library"
        )

        # Создаём папку, если её ещё нет.
        self.library_path.mkdir(parents=True, exist_ok=True)

        # Создаём объекты уже готовых компонентов.
        self.validator = AudioValidator()
        self.fingerprint_generator = FingerprintGenerator()
        self.database = Database()

    def import_track(self, file_path: str, title: str, artist: str):
        """Импортирует музыкальный файл в библиотеку SoundTrace."""

        # Проверяем аудиофайл перед обработкой.
        is_valid, message = self.validator.validate(file_path)

        if not is_valid:
            return False, message

        # Получаем имя исходного файла.
        source_path = Path(file_path)

        # Формируем путь для копии в музыкальной библиотеке.
        destination_path = self.library_path / source_path.name

        # Проверяем, нет ли в библиотеке файла с таким именем.
        if destination_path.exists():
            return False, "Файл с таким именем уже существует в библиотеке."

        # Копируем аудиофайл в библиотеку.
        shutil.copy2(source_path, destination_path)

        # Генерируем raw-отпечаток скопированного аудиофайла.
        duration, fingerprint = self.fingerprint_generator.generate_raw(
            str(destination_path)
        )

        # Преобразуем список чисел в строку для хранения в SQLite.
        fingerprint_string = ",".join(map(str, fingerprint))

        # Сохраняем информацию о композиции в базе данных.
        success, message = self.database.add_track(
            title=title,
            artist=artist,
            duration=duration,
            file_path=str(destination_path),
            fingerprint=fingerprint_string,
        )

        # Если не удалось сохранить трек в базе данных,
        # удаляем скопированный файл из библиотеки.
        if not success:
            destination_path.unlink()
            return False, message

        return True, message