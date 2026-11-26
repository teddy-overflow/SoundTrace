from soundtrace.database import Database


def test_create_tables(tmp_path):
    """Проверяет создание таблицы tracks."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    db.cursor.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'tracks'"
    )

    result = db.cursor.fetchone()

    db.close()

    assert result is not None


def test_add_track(tmp_path):
    """Проверяет добавление трека и защиту от дубликатов."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    result1 = db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "TEST_FINGERPRINT"
    )

    result2 = db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "TEST_FINGERPRINT"
    )

    db.close()

    assert result1[0] is True
    assert result2[0] is False


def test_get_all_tracks(tmp_path):
    """Проверяет получение всех треков из базы данных."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "FINGERPRINT_1"
    )

    db.add_track(
        "Starlight",
        "Muse",
        240.0,
        "data/library/Muse - Starlight.mp3",
        "FINGERPRINT_2"
    )

    tracks = db.get_all_tracks()

    db.close()

    assert len(tracks) == 2
    assert tracks[0][1] == "Supremacy"
    assert tracks[1][1] == "Starlight"


def test_get_track_by_id(tmp_path):
    """Проверяет получение трека по его идентификатору."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "FINGERPRINT_1"
    )

    track = db.get_track_by_id(1)

    db.close()

    assert track is not None
    assert track[1] == "Supremacy"
    assert track[2] == "Muse"


def test_search_tracks_by_artist(tmp_path):
    """Проверяет поиск треков по исполнителю."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "FINGERPRINT_1"
    )

    db.add_track(
        "Starlight",
        "Muse",
        240.0,
        "data/library/Muse - Starlight.mp3",
        "FINGERPRINT_2"
    )

    db.add_track(
        "Numb",
        "Linkin Park",
        185.0,
        "data/library/Linkin Park - Numb.mp3",
        "FINGERPRINT_3"
    )

    tracks = db.search_tracks_by_artist("Muse")

    db.close()

    assert len(tracks) == 2
    assert tracks[0][2] == "Muse"
    assert tracks[1][2] == "Muse"


def test_search_tracks_by_title(tmp_path):
    """Проверяет поиск треков по названию."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "FINGERPRINT_1"
    )

    db.add_track(
        "Starlight",
        "Muse",
        240.0,
        "data/library/Muse - Starlight.mp3",
        "FINGERPRINT_2"
    )

    db.add_track(
        "Numb",
        "Linkin Park",
        185.0,
        "data/library/Linkin Park - Numb.mp3",
        "FINGERPRINT_3"
    )

    tracks = db.search_tracks_by_title("Supremacy")

    db.close()

    assert len(tracks) == 1
    assert tracks[0][1] == "Supremacy"


def test_delete_track(tmp_path):
    """Проверяет удаление трека из базы данных."""

    db_path = tmp_path / "test.db"
    db = Database(db_path)

    db.create_tables()

    db.add_track(
        "Supremacy",
        "Muse",
        295.0,
        "data/library/Muse - Supremacy.mp3",
        "FINGERPRINT_1"
    )

    db.delete_track(1)

    tracks = db.get_all_tracks()

    db.close()

    assert len(tracks) == 0