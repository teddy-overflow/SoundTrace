from pathlib import Path

from soundtrace.services.fingerprint_generator import FingerprintGenerator
from soundtrace.database import Database


def main():
    """Пересоздаёт полные отпечатки всех композиций в базе."""

    generator = FingerprintGenerator()
    database = Database()

    updated_count = 0
    failed_count = 0

    try:
        # Получаем все композиции из базы данных.
        tracks = database.get_all_tracks()

        print(f"Найдено композиций: {len(tracks)}\n")

        for track in tracks:
            track_id, title, artist, duration, file_path, old_fingerprint = track

            print(f"Обрабатываем: {artist} — {title}")

            # Проверяем наличие аудиофайла.
            if not Path(file_path).is_file():
                print("Ошибка: аудиофайл не найден.\n")
                failed_count += 1
                continue

            try:
                # Создаём новый полный отпечаток.
                new_duration, fingerprint = generator.generate_raw(file_path)

                # Преобразуем список чисел в строку.
                fingerprint_string = ",".join(map(str, fingerprint))

                # Обновляем отпечаток и длительность в базе.
                database.cursor.execute(
                    """
                    UPDATE tracks
                    SET duration = ?, fingerprint = ?
                    WHERE id = ?
                    """,
                    (new_duration, fingerprint_string, track_id),
                )

                print(f"Новый размер отпечатка: {len(fingerprint)}")
                print("Успешно обновлён!\n")

                updated_count += 1

            except Exception as error:
                print(f"Ошибка при обработке: {error}\n")
                failed_count += 1

        # Сохраняем изменения в базе данных.
        database.connection.commit()

        print("Обновление завершено!")
        print(f"Успешно обновлено: {updated_count}")
        print(f"Не удалось обновить: {failed_count}")

    finally:
        database.close()


if __name__ == "__main__":
    main()