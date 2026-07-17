import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from services.backends.base import PrintBackendError
from services.backends.pdf_backend import PdfPrintBackend, SUMATRA_PRINT_TIMEOUT_SECONDS


class PdfPrintBackendTests(unittest.TestCase):
    def test_print_command_uses_timeout_and_captures_output(self) -> None:
        backend = PdfPrintBackend()

        with patch.object(backend, "_find_sumatra", return_value="SumatraPDF.exe"), patch(
            "services.backends.pdf_backend.subprocess.run"
        ) as run:
            backend.print_document(Path("invoice.pdf"), "Office Printer")

        run.assert_called_once_with(
            ["SumatraPDF.exe", "-silent", "-print-to", "Office Printer", "invoice.pdf"],
            check=True,
            capture_output=True,
            text=True,
            timeout=SUMATRA_PRINT_TIMEOUT_SECONDS,
        )

    def test_print_command_surfaces_sumatra_error_output(self) -> None:
        backend = PdfPrintBackend()
        error = subprocess.CalledProcessError(
            returncode=1,
            cmd=["SumatraPDF.exe"],
            stderr="printer offline",
        )

        with patch.object(backend, "_find_sumatra", return_value="SumatraPDF.exe"), patch(
            "services.backends.pdf_backend.subprocess.run",
            side_effect=error,
        ):
            with self.assertLogs("vantix.backends.pdf", level="ERROR"), self.assertRaisesRegex(
                PrintBackendError,
                "printer offline",
            ):
                backend.print_document(Path("invoice.pdf"), "Office Printer")

    def test_print_command_times_out_cleanly(self) -> None:
        backend = PdfPrintBackend()

        with patch.object(backend, "_find_sumatra", return_value="SumatraPDF.exe"), patch(
            "services.backends.pdf_backend.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd=["SumatraPDF.exe"], timeout=120),
        ):
            with self.assertLogs("vantix.backends.pdf", level="ERROR"), self.assertRaisesRegex(
                PrintBackendError,
                "Timed out",
            ):
                backend.print_document(Path("invoice.pdf"), "Office Printer")
