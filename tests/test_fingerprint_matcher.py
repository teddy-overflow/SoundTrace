from soundtrace.services.fingerprint_matcher import FingerprintMatcher


def test_compare_identical_fingerprints():
    """Проверяет сравнение одинаковых отпечатков."""

    matcher = FingerprintMatcher()

    fingerprint = [100, 200, 300, 400, 500]

    result = matcher.compare(fingerprint, fingerprint)

    assert result == 1.0


def test_compare_empty_fingerprints():
    """Проверяет сравнение пустых отпечатков."""

    matcher = FingerprintMatcher()

    result = matcher.compare([], [100, 200, 300])

    assert result == 0.0


def test_compare_fingerprint_with_offset():
    """Проверяет поиск короткого отпечатка внутри полного."""

    matcher = FingerprintMatcher()

    query = [100, 200, 300, 400, 500]

    reference = [10, 20, 30, 100, 200, 300, 400, 500, 60]

    result = matcher.compare(query, reference)

    assert result == 1.0

def test_compare_different_fingerprints():
    """Проверяет сравнение совершенно разных отпечатков."""

    matcher = FingerprintMatcher()

    query = [0, 0, 0, 0, 0]

    reference = [
        4294967295,
        4294967295,
        4294967295,
        4294967295,
        4294967295,
    ]

    result = matcher.compare(query, reference)

    assert result == 0.0

def test_compare_fingerprint_with_large_offset():
    """Проверяет поиск фрагмента далеко от начала полной песни."""

    matcher = FingerprintMatcher()

    query = [10, 20, 30, 40, 50]

    reference = (
        [100, 200, 300] * 50
        + query
        + [500, 600, 700] * 50
    )

    result = matcher.compare(query, reference)

    assert result == 1.0