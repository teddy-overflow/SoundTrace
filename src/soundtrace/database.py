
import os
import shutil
import sqlite3
import sys
from pathlib import Path


class Database:
    """Управляет подключением к базе данных SQLite."""

    def __init__(self, db_path=None):
        """Создаёт подключение и подготавливает таблицы базы данных."""

        if db_path is not None:
            # Если путь передан явно, используем его.
            self.db_path = Path(db_path)

        elif getattr(sys, "frozen", False):
            # При запуске EXE используем отдельную папку пользователя.
            app_data = Path(
                os.environ.get(
                    "APPDATA",
                    Path.home() / "AppData" / "Roaming",
                )
            )

            app_folder = app_data / "SoundTrace"
            app_folder.mkdir(parents=True, exist_ok=True)

            self.db_path = app_folder / "soundtrace.db"

            # При первом запуске копируем базу из EXE.
            bundled_db = (
                Path(sys._MEIPASS) / "data" / "soundtrace.db"
            )

            if not self.db_path.exists() and bundled_db.is_file():
                shutil.copy2(bundled_db, self.db_path)

        else:
            # При обычном запуске используем базу проекта.
            project_root = Path(__file__).resolve().parents[2]
            self.db_path = project_root / "data" / "soundtrace.db"

        # Создаём родительскую папку, если её ещё нет.
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Подключаемся к базе данных.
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
