import os
import subprocess
from pathlib import Path

import acoustid


class FingerprintGenerator:
    """Создаёт акустические отпечатки аудиофайлов."""

    def __init__(self):
        # Определяем путь к fpcalc.exe относительно корня проекта.
        self.fpcalc_path = (
            Path(__file__).resolve().parents[3]
            / "tools"
            / "fpcalc.exe"
        )

        # Проверяем, что программа Chromaprint действительно находится по этому пути.
        if not self.fpcalc_path.is_file():
            raise FileNotFoundError(
                f"Не удалось найти fpcalc.exe: {self.fpcalc_path}"
            )

        # Сообщаем pyacoustid, где находится исполняемый файл Chromaprint.
        os.environ["FPCALC"] = str(self.fpcalc_path)

    def generate(self, file_path: str) -> tuple[float, str]:
        """Создаёт обычный отпечаток аудиофайла."""

        duration, fingerprint = acoustid.fingerprint_file(
            file_path,
            force_fpcalc=True,
        )

        if isinstance(fingerprint, bytes):
            fingerprint = fingerprint.decode("utf-8")

        return duration, fingerprint

    def generate_raw(self, file_path: str) -> tuple[float, list[int]]:
        """Создаёт несжатый отпечаток и возвращает его в виде списка чисел."""

        # Запускаем fpcalc.exe и получаем результат его работы.
        result = subprocess.run(
            [str(self.fpcalc_path), "-length", "600", "-raw", file_path],
            capture_output=True,
            text=True,
            check=True,
        )

        # Разделяем результат на отдельные строки.
        output_lines = result.stdout.strip().splitlines()

        # Извлекаем длительность аудиофайла.
        duration = float(
            next(line.split("=", 1)[1] for line in output_lines
                 if line.startswith("DURATION="))
        )

        # Извлекаем последовательность чисел отпечатка.
        fingerprint_string = next(
            line.split("=", 1)[1] for line in output_lines
            if line.startswith("FINGERPRINT=")
        )

        # Преобразуем строку с числами в список целых чисел.
        fingerprint = [
            int(value) for value in fingerprint_string.split(",")
        ]

        return duration, fingerprint