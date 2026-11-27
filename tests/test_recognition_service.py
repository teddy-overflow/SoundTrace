
from soundtrace.services.recognition_service import RecognitionService


def test_recognize_track(tmp_path):
    """Проверяет успешное распознавание музыкальной композиции."""

    # Создаём тестовый аудиофайл.
    audio_file = tmp_path / "test.mp3"
    audio_file.write_bytes(b"test audio data")

    # Создаём сервис распознавания.
    service = RecognitionService()

    # Подменяем проверку аудиофайла.
    service.validator.validate = lambda file_path: (
        True, "Файл прошёл проверку."
    )

    # Подменяем генерацию отпечатка.
    service.fingerprint_generator.generate_raw = (
        lambda file_path: (180.0, [10, 20, 30])
    )

    # Подменяем получение композиций из базы данных.
    service.database.get_all_tracks = lambda: [
        (1, "Test Track", "Test Artist", 180.0, "test.mp3", "10,20,30")
    ]

    # Выполняем распознавание.
    result, message = service.recognize(str(audio_file))

    # Проверяем результат.
    assert result["title"] == "Test Track"
    assert result["artist"] == "Test Artist"
    assert result["score"] == 1.0
    assert message == "Композиция успешно распознана."

    service.close()


def test_recognize_invalid_file():
    """Проверяет отказ при выборе неподдерживаемого файла."""

    service = RecognitionService()

    # Подменяем проверку аудиофайла.
    service.validator.validate = lambda file_path: (
        False, "Неподдерживаемый формат аудиофайла."
    )

    # Выполняем распознавание.
    result, message = service.recognize("test.txt")

    # Проверяем результат.
    assert result is None
    assert message == "Неподдерживаемый формат аудиофайла."

    service.close()


def test_recognize_empty_database(tmp_path):
    """Проверяет отказ при пустой музыкальной библиотеке."""

    # Создаём тестовый аудиофайл.
    audio_file = tmp_path / "test.mp3"
    audio_file.write_bytes(b"test audio data")

    service = RecognitionService()

    # Подменяем проверку аудиофайла.
    service.validator.validate = lambda file_path: (
        True, "Файл прошёл проверку."
    )

    # Подменяем генерацию отпечатка.
    service.fingerprint_generator.generate_raw = (
        lambda file_path: (180.0, [10, 20, 30])
    )

    # Возвращаем пустую базу данных.
    service.database.get_all_tracks = lambda: []

    # Выполняем распознавание.
    result, message = service.recognize(str(audio_file))

    # Проверяем результат.
    assert result is None
    assert message == "В музыкальной библиотеке нет композиций."

    service.close()


def test_recognize_no_match(tmp_path):
    """Проверяет отказ при отсутствии подходящего совпадения."""

    # Создаём тестовый аудиофайл.
    audio_file = tmp_path / "test.mp3"
    audio_file.write_bytes(b"test audio data")

    service = RecognitionService()

    # Подменяем проверку аудиофайла.
    service.validator.validate = lambda file_path: (
        True, "Файл прошёл проверку."
    )

    # Подменяем генерацию отпечатка.
    service.fingerprint_generator.generate_raw = (
        lambda file_path: (180.0, [10, 20, 30])
    )

    # Добавляем композицию с совершенно другим отпечатком.
    service.database.get_all_tracks = lambda: [
        (1, "Unknown Track", "Unknown Artist", 180.0, "unknown.mp3", "1000,2000,3000")
    ]

    # Выполняем распознавание.
    result, message = service.recognize(str(audio_file))

    # Проверяем результат.
    assert result is None
    assert message == "Композиция не найдена."

    service.close()
