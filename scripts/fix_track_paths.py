from pathlib import Path

from soundtrace.database import Database


def main():
    """Исправляет пути к трём музыкальным файлам."""

    project_path = Path(__file__).resolve().parents[1]
    library_path = project_path / "data" / "library"

    # Название композиции: правильное имя файла.
    file_names = {
        "Madness": "Muse - Madness.mp3",
        "The 2nd Law: Isolated System": (
            "Muse - The 2nd Law Isolated System.mp3"
        ),
        "The 2nd Law: Unsustainable": (
            "Muse - The 2nd Law Unsustainable.mp3"
        ),
    }

    database = Database()

    try:
        for title, file_name in file_names.items():
            file_path = library_path / file_name

            if not file_path.is_file():
                print(f"Файл не найден: {file_path}")
                continue

            database.cursor.execute(
                "UPDATE tracks SET file_path = ? WHERE title = ?",
                (str(file_path), title),
            )

            print(f"Путь исправлен: {title}")

        database.connection.commit()

    finally:
        database.close()


if __name__ == "__main__":
    main()