import os
import subprocess
import sys
from pathlib import Path

import acoustid


class FingerprintGenerator:
    """Создаёт акустические отпечатки аудиофайлов."""

    def __init__(self):
        # Определяем путь к fpcalc.exe.
        if getattr(sys, "frozen", False):
            # Если приложение запущено как exe.
            base_path = Path(sys._MEIPASS)
        else:
            # Если приложение запущено обычной командой Python.
            base_path = Path(__file__).resolve().parents[3]

        self.fpcalc_path = (
            base_path / "tools" / "fpcalc.exe"
        )

        # Проверяем наличие Chromaprint.
        if not self.fpcalc_path.is_file():
            raise FileNotFoundError(
                f"Не удалось найти fpcalc.exe: {self.fpcalc_path}"
            )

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
        """Создаёт несжатый отпечаток."""

        result = subprocess.run(
            [str(self.fpcalc_path), "-length", "600", "-raw", file_path],
            capture_output=True,
            text=True,
            check=True,
        )

        output_lines = result.stdout.strip().splitlines()

        duration = float(
            next(
                line.split("=", 1)[1]
                for line in output_lines
                if line.startswith("DURATION=")
            )
        )

        fingerprint_string = next(
            line.split("=", 1)[1]
            for line in output_lines
            if line.startswith("FINGERPRINT=")
        )

        fingerprint = [
            int(value) for value in fingerprint_string.split(",")
        ]

        return duration, fingerprint