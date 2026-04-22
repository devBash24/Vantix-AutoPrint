from pathlib import Path

from services.backends.base import PrintBackend, PrintBackendError


class ImagePrintBackend(PrintBackend):
    def print_document(self, file_path: Path, printer_name: str | None = None) -> None:
        try:
            import win32api
        except ImportError as exc:
            raise PrintBackendError(
                "pywin32 is required for image printing on Windows."
            ) from exc

        operation = "printto" if printer_name else "print"
        parameters = f'"{printer_name}"' if printer_name else None

        try:
            result = win32api.ShellExecute(0, operation, str(file_path), parameters, ".", 0)
        except Exception as exc:  # noqa: BLE001
            raise PrintBackendError(f"Failed to print {file_path.name}.") from exc

        if result <= 32:
            raise PrintBackendError(
                f"Windows could not print {file_path.name} using the current file association."
            )
