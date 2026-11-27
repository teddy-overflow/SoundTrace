
import math
import wave
from unittest.mock import Mock, patch

from soundtrace.services.fingerprint_generator import FingerprintGenerator


def create_test_audio(file_path):
    """Создаёт WAV-файл с искусственным звуковым сигналом."""

    sample_rate = 44100
    duration = 10
    frequency = 440

    with wave.open(str(file_path), "wb") as audio_file:
        audio_file.setnchannels(1)
        audio_file.setsampwidth(2)
        audio_file.setframerate(sample_rate)

        audio_data = bytearray()

        for i in range(sample_rate * duration):
            sample = int(
                32767 * math.sin(
                    2 * math.pi * frequency * i / sample_rate
                )
            )

            audio_data.extend(
                sample.to_bytes(2, byteorder="little", signed=True)
            )

        audio_file.writeframes(audio_data)


def test_generate_returns_fingerprint(tmp_path):
    """Проверяет создание обычного акустического отпечатка."""

    audio_file = tmp_path / "test.wav"
    create_test_audio(audio_file)

    generator = FingerprintGenerator()
    duration, fingerprint = generator.generate(str(audio_file))

    assert duration > 0
    assert isinstance(fingerprint, str)
    assert len(fingerprint) > 0


def test_generate_raw_returns_fingerprint(tmp_path):
    """Проверяет создание несжатого акустического отпечатка."""

    audio_file = tmp_path / "test_raw.wav"
    create_test_audio(audio_file)

    generator = FingerprintGenerator()
    duration, fingerprint = generator.generate_raw(str(audio_file))

    assert duration > 0
    assert isinstance(fingerprint, list)
    assert len(fingerprint) > 0
    assert all(isinstance(value, int) for value in fingerprint)


def test_generate_raw_uses_600_seconds_limit(tmp_path):
    """Проверяет, что fpcalc обрабатывает аудио длительностью до 600 секунд."""

    generator = FingerprintGenerator()
    audio_file = tmp_path / "test_long.wav"

    # Подменяем запуск fpcalc, чтобы не запускать настоящую программу.
    mock_result = Mock()
    mock_result.stdout = (
        "DURATION=300.0\n"
        "FINGERPRINT=123,456,789\n"
    )

    with patch(
        "soundtrace.services.fingerprint_generator.subprocess.run",
        return_value=mock_result,
    ) as mock_run:

        duration, fingerprint = generator.generate_raw(str(audio_file))

    # Проверяем результат обработки.
    assert duration == 300.0
    assert fingerprint == [123, 456, 789]

    # Проверяем, что fpcalc получил ограничение в 600 секунд.
    command = mock_run.call_args.args[0]

    assert "-length" in command
    assert command[command.index("-length") + 1] == "600"
    assert "-raw" in command
