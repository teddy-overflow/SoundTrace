from soundtrace.services.fingerprint_generator import FingerprintGenerator
from soundtrace.services.fingerprint_matcher import FingerprintMatcher
from soundtrace.database import Database


# Фрагмент Madness, который не удалось распознать.
FILE_PATH = (
    r"C:\Users\teddy\Downloads\Muse_-_Madness_47894814 "
    r"(mp3cut.net) (3).mp3"
)


def main():
    """Показывает оценки сходства фрагмента со всеми треками."""

    generator = FingerprintGenerator()
    matcher = FingerprintMatcher()
    database = Database()

    try:
        # Создаём отпечаток проверяемого фрагмента.
        duration, query_fingerprint = generator.generate_raw(FILE_PATH)

        print(f"Длительность фрагмента: {duration:.1f} сек.")
        print(f"Размер отпечатка: {len(query_fingerprint)}")
        print("\nРезультаты сравнения:\n")

        results = []

        # Получаем все композиции из базы данных.
        for track in database.get_all_tracks():
            track_id, title, artist, track_duration, path, fingerprint_string = track

            # Пропускаем отпечатки, которые нельзя преобразовать в числа.
            try:
                reference_fingerprint = [
                    int(value) for value in fingerprint_string.split(",")
                ]
            except ValueError:
                continue

            # Сравниваем отпечатки.
            score = matcher.compare(
                query_fingerprint,
                reference_fingerprint,
            )

            # Дополнительно проверяем размеры отпечатков Madness.
            if title == "Madness":
                print("\nПроверка Madness:")
                print(f"Длительность в базе: {track_duration} сек.")
                print(f"Размер отпечатка в базе: {len(reference_fingerprint)}")
                print(f"Размер отпечатка фрагмента: {len(query_fingerprint)}")

            results.append((title, artist, score))

        # Сначала показываем наиболее похожие композиции.
        results.sort(key=lambda item: item[2], reverse=True)

        for title, artist, score in results:
            print(f"{artist} — {title}: {score:.3f}")

    finally:
        database.close()


if __name__ == "__main__":
    main()