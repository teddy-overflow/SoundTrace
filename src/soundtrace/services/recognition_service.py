from soundtrace.services.audio_validator import AudioValidator
from soundtrace.services.fingerprint_generator import FingerprintGenerator
from soundtrace.services.fingerprint_matcher import FingerprintMatcher
from soundtrace.database import Database


class RecognitionService:
    """Распознаёт музыкальные композиции по акустическим отпечаткам."""

    def __init__(self):
        # Создаём объекты необходимых компонентов.
        self.validator = AudioValidator()
        self.fingerprint_generator = FingerprintGenerator()
        self.matcher = FingerprintMatcher()
        self.database = Database()

    def recognize(self, file_path: str):
        """Распознаёт музыкальную композицию по аудиофайлу."""

        # Проверяем аудиофайл перед обработкой.
        is_valid, message = self.validator.validate(file_path)

        if not is_valid:
            return None, message

        # Создаём raw-отпечаток аудиофайла.
        try:
            duration, query_fingerprint = (
                self.fingerprint_generator.generate_raw(file_path)
            )

        except Exception as error:
            return None, f"Не удалось создать отпечаток: {error}"

        # Получаем все композиции из базы данных.
        tracks = self.database.get_all_tracks()

        # Если база данных пуста, распознавание невозможно.
        if not tracks:
            return None, "В музыкальной библиотеке нет композиций."

        # Переменные для хранения лучшего совпадения.
        best_match = None
        best_score = 0.0

        # Перебираем все композиции из базы данных.
        for track in tracks:

            # Получаем данные композиции.
            track_id, title, artist, track_duration, file_path, fingerprint_string = track

            # Преобразуем строку отпечатка обратно в список чисел.
            try:
                reference_fingerprint = [
                    int(value) for value in fingerprint_string.split(",")
                ]
            except ValueError:
                continue

            # Сравниваем отпечатки.
            score = self.matcher.compare(
                query_fingerprint,
                reference_fingerprint,
            )

            # Сохраняем лучшее совпадение.
            if score > best_score:
                best_score = score
                best_match = track

        # Проверяем, достаточно ли высокое сходство.
        if best_score < 0.5:
            return None, "Композиция не найдена."

        # Получаем название и исполнителя найденной композиции.
        _, title, artist, _, _, _ = best_match

        return {
            "title": title,
            "artist": artist,
            "score": best_score,
        }, "Композиция успешно распознана."

    def close(self):
        """Закрывает соединение с базой данных."""
        self.database.close()