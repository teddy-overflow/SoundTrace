from soundtrace.services.track_importer import TrackImporter
from soundtrace.database import Database


def test_import_track(tmp_path):
    """Проверяет успешный импорт музыкального файла."""

    # Создаём временный аудиофайл.
    source_file = tmp_path / "test.mp3"
    source_file.write_bytes(b"test audio data")

    # Создаём импортёр.
    importer = TrackImporter()

    # Перенаправляем библиотеку в тестовую папку.
    importer.library_path = tmp_path / "library"
    importer.library_path.mkdir()

    # Используем отдельную временную базу данных.
    importer.database.close()
    importer.database = Database(str(tmp_path / "test.db"))
    importer.database.create_tables()

    # Подменяем генерацию отпечатка тестовыми данными.
    importer.fingerprint_generator.generate_raw = (
        lambda file_path: (180.0, [10, 20, 30])
    )

    # Импортируем тестовый музыкальный файл.
    success, message = importer.import_track(
        str(source_file),
        "Test Track",
        "Test Artist",
    )

    # Проверяем, что импорт прошёл успешно.
    assert success is True
    assert message == "Трек успешно добавлен."

    # Проверяем, что файл появился в библиотеке.
    imported_file = importer.library_path / "test.mp3"
    assert imported_file.exists()

    # Проверяем, что в базе данных появилась запись.
    tracks = importer.database.get_all_tracks()
    assert len(tracks) == 1

def test_import_invalid_file(tmp_path):
    """Проверяет отказ при импорте неподдерживаемого формата."""

    # Создаём файл неподдерживаемого формата.
    source_file = tmp_path / "test.txt"
    source_file.write_text("test data")

    # Создаём импортёр.
    importer = TrackImporter()

    # Используем временную базу данных.
    importer.database.close()
    importer.database = Database(str(tmp_path / "test.db"))
    importer.database.create_tables()

    # Используем временную папку библиотеки.
    importer.library_path = tmp_path / "library"
    importer.library_path.mkdir()

    # Пытаемся импортировать файл.
    success, message = importer.import_track(
        str(source_file),
        "Test Track",
        "Test Artist",
    )

    # Проверяем, что импорт отклонён.
    assert success is False
    assert message == "Неподдерживаемый формат аудиофайла."

def test_import_existing_file(tmp_path):
    """Проверяет отказ при совпадении имени файла."""

    # Создаём исходный аудиофайл.
    source_file = tmp_path / "test.mp3"
    source_file.write_bytes(b"new audio data")

    # Создаём импортёр.
    importer = TrackImporter()

    # Используем временную базу данных.
    importer.database.close()
    importer.database = Database(str(tmp_path / "test.db"))
    importer.database.create_tables()

    # Настраиваем временную библиотеку.
    importer.library_path = tmp_path / "library"
    importer.library_path.mkdir()

    # Создаём файл с таким же именем в библиотеке.
    existing_file = importer.library_path / "test.mp3"
    existing_file.write_bytes(b"old audio data")

    # Пытаемся импортировать файл.
    success, message = importer.import_track(
        str(source_file),
        "Test Track",
        "Test Artist",
    )

    # Проверяем отказ и сохранность старого файла.
    assert success is False
    assert message == "Файл с таким именем уже существует в библиотеке."
    assert existing_file.read_bytes() == b"old audio data"

def test_import_duplicate_fingerprint(tmp_path):
    """Проверяет удаление файла при дублировании отпечатка."""

    # Создаём два разных аудиофайла.
    first_file = tmp_path / "first.mp3"
    second_file = tmp_path / "second.mp3"

    first_file.write_bytes(b"first audio data")
    second_file.write_bytes(b"second audio data")

    # Создаём импортёр.
    importer = TrackImporter()

    # Настраиваем временную библиотеку.
    importer.library_path = tmp_path / "library"
    importer.library_path.mkdir()

    # Настраиваем временную базу данных.
    importer.database.close()
    importer.database = Database(str(tmp_path / "test.db"))
    importer.database.create_tables()

    # Используем одинаковый отпечаток для обоих файлов.
    importer.fingerprint_generator.generate_raw = (
        lambda file_path: (180.0, [10, 20, 30])
    )

    # Импортируем первый файл.
    first_result = importer.import_track(
        str(first_file), "First Track", "Test Artist"
    )

    # Пытаемся импортировать второй файл.
    second_result = importer.import_track(
        str(second_file), "Second Track", "Test Artist"
    )

    # Проверяем результаты импорта.
    assert first_result[0] is True
    assert second_result[0] is False

    # Проверяем, что второй файл удалён из библиотеки.
    assert (importer.library_path / "first.mp3").exists()
    assert not (importer.library_path / "second.mp3").exists()

    # В базе данных должна остаться только одна композиция.
    assert len(importer.database.get_all_tracks()) == 1