import logging
import shutil
import subprocess
from pathlib import Path

from app.resources import project_path
from services.backends.base import PrintBackend, PrintBackendError


logger = logging.getLogger("vantix.backends.pdf")
SUMATRA_PRINT_TIMEOUT_SECONDS = 120


class PdfPrintBackend(PrintBackend):
    def print_document(self, file_path: Path, printer_name: str | None = None) -> None:
        sumatra_path = self._find_sumatra()
        if not sumatra_path:
            logger.error("SumatraPDF executable not found while printing %s", file_path)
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
        logger.debug(
            "Printing PDF via Sumatra: file=%s printer=%s executable=%s",
            file_path,
            printer_name or "<default>",
            sumatra_path,
        )

        try:
            subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                timeout=SUMATRA_PRINT_TIMEOUT_SECONDS,
            )
        except subprocess.CalledProcessError as exc:
            details = self._format_command_output(exc.stdout, exc.stderr)
            logger.error("SumatraPDF print command failed for %s: %s", file_path, details or exc)
            raise PrintBackendError(
                f"Failed to print {file_path.name}. {details or 'Check printer availability.'}"
            ) from exc
        except subprocess.TimeoutExpired as exc:
            logger.error("SumatraPDF print command timed out for %s after %ss", file_path, exc.timeout)
            raise PrintBackendError(
                f"Timed out while printing {file_path.name}. Check printer availability."
            ) from exc

    def _format_command_output(self, stdout: str | None, stderr: str | None) -> str:
        output = "\n".join(part.strip() for part in (stdout, stderr) if part and part.strip())
        if not output:
            return ""
        return output.replace("\r\n", "\n").replace("\n", " ")[:500]

    def _find_sumatra(self) -> str | None:
        bundled_candidates = [
            project_path("tools", "SumatraPDF.exe"),
            project_path("SumatraPDF.exe"),
        ]
        for candidate in bundled_candidates:
            if candidate.exists():
                logger.debug("Resolved SumatraPDF executable from bundle path: %s", candidate)
                return str(candidate)

        installed_candidates = [
            Path(r"C:\Program Files\SumatraPDF\SumatraPDF.exe"),
            Path(r"C:\Program Files (x86)\SumatraPDF\SumatraPDF.exe"),
        ]
        for candidate in installed_candidates:
            if candidate.exists():
                logger.debug("Resolved SumatraPDF executable from installed path: %s", candidate)
                return str(candidate)

        discovered = shutil.which("SumatraPDF.exe")
        if discovered:
            logger.debug("Resolved SumatraPDF executable from PATH: %s", discovered)
        return discovered
