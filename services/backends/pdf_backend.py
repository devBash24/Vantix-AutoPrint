import shutil
import subprocess
from pathlib import Path

from app.resources import project_path
from services.backends.base import PrintBackend, PrintBackendError


class PdfPrintBackend(PrintBackend):
    def print_document(self, file_path: Path, printer_name: str | None = None) -> None:
        sumatra_path = self._find_sumatra()
        if not sumatra_path:
            raise PrintBackendError(
                "SumatraPDF was not found. Install it system-wide or place "
                "SumatraPDF.exe in a local tools folder."
            )

        command = [sumatra_path, "-silent"]
        if printer_name:
            command.extend(["-print-to", printer_name])
        else:
            command.append("-print-to-default")
        command.append(str(file_path))

        try:
            subprocess.run(
                command,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except subprocess.CalledProcessError as exc:
            raise PrintBackendError(
                f"Failed to print {file_path.name}. Check printer availability."
            ) from exc

    def _find_sumatra(self) -> str | None:
        bundled_candidates = [
            project_path("tools", "SumatraPDF.exe"),
            project_path("SumatraPDF.exe"),
        ]
        for candidate in bundled_candidates:
            if candidate.exists():
                return str(candidate)

        installed_candidates = [
            Path(r"C:\Program Files\SumatraPDF\SumatraPDF.exe"),
            Path(r"C:\Program Files (x86)\SumatraPDF\SumatraPDF.exe"),
        ]
        for candidate in installed_candidates:
            if candidate.exists():
                return str(candidate)

        return shutil.which("SumatraPDF.exe")
