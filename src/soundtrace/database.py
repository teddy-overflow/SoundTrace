import sqlite3
from pathlib import Path


class Database:
    """Управляет подключением к базе данных SQLite."""

    def __init__(self, db_path="data/soundtrace.db"):
        """Создаёт подключение и подготавливает таблицы базы данных."""

        # Преобразуем путь к базе данных в объект Path.
        self.db_path = Path(db_path)

        # Создаём родительскую папку, если её ещё нет.
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Подключаемся к базе данных.
        # Если файла ещё нет, SQLite создаст его автоматически.
        self.connection = sqlite3.connect(self.db_path)

        self.cursor = self.connection.cursor()

        # Автоматически создаём необходимые таблицы.
        self.create_tables()

    def create_tables(self):
        """Создаёт таблицы базы данных, если они ещё не существуют."""

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tracks (
                id INTEGER PRIMARY KEY,
                title TEXT,
                artist TEXT,
                duration REAL,
                file_path TEXT,
                fingerprint TEXT UNIQUE
            )
        """)

        self.connection.commit()

    def add_track(self, title, artist, duration, file_path, fingerprint):
        """Добавляет музыкальный трек в базу данных."""

        try:
            self.cursor.execute("""
                INSERT INTO tracks (
                    title, artist, duration, file_path, fingerprint
                )
                VALUES (?, ?, ?, ?, ?)
            """, (title, artist, duration, file_path, fingerprint))

            self.connection.commit()

            return True, "Трек успешно добавлен."

        except sqlite3.IntegrityError:
            return False, "Такой трек уже есть в базе данных."

    def get_all_tracks(self):
        """Возвращает все музыкальные треки из базы данных."""

        self.cursor.execute("SELECT * FROM tracks")

        return self.cursor.fetchall()

    def get_track_by_id(self, track_id):
        """Возвращает музыкальный трек по его идентификатору."""

        self.cursor.execute(
            "SELECT * FROM tracks WHERE id = ?",
            (track_id,)
        )

        return self.cursor.fetchone()

    def search_tracks_by_artist(self, artist):
        """Ищет музыкальные треки по исполнителю."""

        self.cursor.execute(
            "SELECT * FROM tracks WHERE artist LIKE ?",
            (f"%{artist}%",)
        )

        return self.cursor.fetchall()

    def search_tracks_by_title(self, title):
        """Ищет музыкальные треки по названию."""

        self.cursor.execute(
            "SELECT * FROM tracks WHERE title LIKE ?",
            (f"%{title}%",)
        )

        return self.cursor.fetchall()

    def delete_track(self, track_id):
        """Удаляет музыкальный трек по его идентификатору."""

        self.cursor.execute(
            "DELETE FROM tracks WHERE id = ?",
            (track_id,)
        )

        self.connection.commit()

    def close(self):
        """Закрывает соединение с базой данных."""

        self.connection.close()