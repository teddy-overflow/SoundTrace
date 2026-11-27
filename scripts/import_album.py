from pathlib import Path

from soundtrace.services.track_importer import TrackImporter


# Папка, в которой находятся музыкальные файлы альбома.
SOURCE_FOLDER = Path(
    r"C:\Users\teddy\OneDrive\Desktop\Muse - The 2nd Law"
)


def main():
    """Импортирует все композиции альбома Muse — The 2nd Law."""

    # Создаём импортёр.
    importer = TrackImporter()

    # Счётчики успешно импортированных и пропущенных файлов.
    imported_count = 0
    failed_count = 0

    try:
        # Получаем все MP3-файлы из исходной папки.
        audio_files = sorted(SOURCE_FOLDER.glob("*.mp3"))

        # Перебираем найденные файлы.
        for source_file in audio_files:

            # Получаем название композиции из имени файла.
            title = source_file.stem.removeprefix("Muse - ")

            # Заменяем подчёркивания на двоеточия.
            title = title.replace("_", ":")

            # Импортируем композицию в библиотеку.
            success, message = importer.import_track(
                str(source_file),
                title,
                "Muse",
            )

            # Выводим результат импорта.
            print(f"{source_file.name}: {message}")

            if success:
                imported_count += 1
            else:
                failed_count += 1

        # Выводим итоговую статистику.
        print("\nИмпорт завершён!")
        print(f"Успешно импортировано: {imported_count}")
        print(f"Не удалось импортировать: {failed_count}")

    finally:
        # Закрываем соединение с базой данных.
        importer.database.close()


if __name__ == "__main__":
    main()