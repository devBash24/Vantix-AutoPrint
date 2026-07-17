from __future__ import annotations

import logging
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import QMarginsF, QSizeF, Qt
from PySide6.QtGui import QImageReader, QPainter, QPageSize, QPdfWriter

from domain.models import DocumentItem, DocumentType
from services.backend_registry import PrintBackendRegistry
from services.backends.base import PrintBackendError


PDF_FILE_FORMAT = 17
logger = logging.getLogger("vantix.services.document_processor")


@dataclass(slots=True)
class ProcessResult:
    success: bool
    reason: str | None = None
    printed_path: Path | None = None
    cleanup_errors: list[str] = field(default_factory=list)


class WordConversionError(PrintBackendError):
    pass


class ImageConversionError(PrintBackendError):
    pass


class WordPdfConverter:
    def __init__(self) -> None:
        self._word_app = None

    def convert(self, input_path: Path, output_path: Path) -> Path:
        document = None
        word_app = self._ensure_word()

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            logger.debug("Opening Word document for conversion: %s", input_path)
            document = word_app.Documents.Open(str(input_path), ReadOnly=True)
            logger.debug("Saving converted PDF to: %s", output_path)
            document.SaveAs(str(output_path), FileFormat=PDF_FILE_FORMAT)
            return output_path
        except FileNotFoundError as exc:
            logger.error("Word conversion source file not found: %s", input_path)
            raise WordConversionError(f"{input_path.name}: file not found.") from exc
        except Exception as exc:  # noqa: BLE001
            logger.error("Word conversion failed for %s: %s", input_path, exc)
            raise self._normalize_conversion_error(input_path, exc) from exc
        finally:
            if document is not None:
                try:
                    logger.debug("Closing Word document after conversion: %s", input_path)
                    document.Close(False)
                except Exception:  # noqa: BLE001
                    logger.warning("Failed to close Word document cleanly: %s", input_path)
                    pass
                document = None

    def close(self) -> None:
        if self._word_app is None:
            return

        try:
            logger.debug("Quitting reusable Word application instance.")
            self._word_app.Quit()
        except Exception:  # noqa: BLE001
            logger.warning("Failed to quit Word application cleanly.")
            pass
        finally:
            self._word_app = None
            self._co_uninitialize()

    def _ensure_word(self):
        if self._word_app is not None:
            logger.debug("Reusing existing Word application instance.")
            return self._word_app

        try:
            import pythoncom
            import win32com.client
        except ImportError as exc:
            raise WordConversionError(
                "Microsoft Word automation is unavailable. Install pywin32 and Microsoft Word."
            ) from exc

        try:
            pythoncom.CoInitialize()
            logger.debug("Creating new hidden Word application instance.")
            self._word_app = win32com.client.DispatchEx("Word.Application")
            self._word_app.Visible = False
            self._word_app.DisplayAlerts = 0
            return self._word_app
        except Exception as exc:  # noqa: BLE001
            self._word_app = None
            self._co_uninitialize()
            logger.error("Microsoft Word could not be started: %s", exc)
            raise WordConversionError(
                "Microsoft Word is not installed or could not be started."
            ) from exc

    def _co_uninitialize(self) -> None:
        try:
            import pythoncom
        except ImportError:
            return

        try:
            pythoncom.CoUninitialize()
        except Exception:  # noqa: BLE001
            logger.warning("Failed to uninitialize COM cleanly.")
            pass

    def _normalize_conversion_error(self, input_path: Path, exc: Exception) -> WordConversionError:
        message = str(exc).lower()
        if "cannot access" in message or "in use" in message or "permission" in message:
            return WordConversionError(f"{input_path.name}: file is locked or could not be opened.")
        if "command failed" in message or "saveas" in message:
            return WordConversionError(f"{input_path.name}: PDF conversion failed.")
        return WordConversionError(f"{input_path.name}: PDF conversion failed.")

    def check_available(self) -> tuple[bool, str | None]:
        try:
            self._ensure_word()
        except WordConversionError as exc:
            return False, str(exc)
        return True, None


class ImagePdfConverter:
    def convert(self, input_path: Path, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        logger.debug("Loading image for PDF conversion: %s", input_path)

        reader = QImageReader(str(input_path))
        reader.setAutoTransform(True)
        image = reader.read()
        if image.isNull():
            error_message = reader.errorString() or "unknown image read error"
            logger.error("Image conversion failed for %s: %s", input_path, error_message)
            raise ImageConversionError(f"{input_path.name}: image conversion failed.")

        writer = QPdfWriter(str(output_path))
        writer.setResolution(72)
        writer.setPageMargins(QMarginsF(0, 0, 0, 0))
        writer.setPageSize(
            QPageSize(
                QSizeF(float(image.width()), float(image.height())),
                QPageSize.Unit.Point,
                f"VantixImage-{input_path.stem}",
            )
        )

        painter = QPainter()
        if not painter.begin(writer):
            logger.error("Unable to open PDF writer for converted image: %s", output_path)
            raise ImageConversionError(f"{input_path.name}: image conversion failed.")

        try:
            target_rect = writer.pageLayout().paintRectPixels(writer.resolution())
            scaled = image.scaled(
                target_rect.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            x_offset = target_rect.x() + max(0, (target_rect.width() - scaled.width()) // 2)
            y_offset = target_rect.y() + max(0, (target_rect.height() - scaled.height()) // 2)
            logger.debug("Saving converted image PDF to: %s", output_path)
            painter.drawImage(x_offset, y_offset, scaled)
        finally:
            painter.end()

        return output_path


class DocumentProcessorService:
    """
    Example usage:
        processor = DocumentProcessorService(PrintBackendRegistry())
        processor.start_run()
        try:
            result = processor.process_document(document, printer_name="Office Printer")
        finally:
            processor.finish_run()
    """

    def __init__(self, backend_registry: PrintBackendRegistry) -> None:
        self._backend_registry = backend_registry
        self._word_converter = WordPdfConverter()
        self._image_converter = ImagePdfConverter()
        self._run_id: str | None = None
        self._temp_dir: Path | None = None
        self._pending_cleanup: set[Path] = set()
        self._temp_name_counts: dict[str, int] = {}

    def start_run(self) -> None:
        self.finish_run()
        self._run_id = uuid4().hex
        self._temp_dir = Path(tempfile.mkdtemp(prefix=f"vantix-autoprint-{self._run_id[:8]}-"))
        logger.debug("Started processing run id=%s temp_dir=%s", self._run_id, self._temp_dir)

    def finish_run(self) -> list[str]:
        cleanup_errors: list[str] = []

        for temp_path in list(self._pending_cleanup):
            error = self._delete_temp_file(temp_path)
            if error:
                cleanup_errors.append(error)

        if self._temp_dir and self._temp_dir.exists():
            try:
                logger.debug("Removing temp directory for run id=%s path=%s", self._run_id, self._temp_dir)
                shutil.rmtree(self._temp_dir)
            except OSError as exc:
                logger.warning("Temporary directory cleanup failed for %s: %s", self._temp_dir, exc)
                cleanup_errors.append(f"Temporary directory cleanup failed: {exc}")

        self._pending_cleanup.clear()
        self._temp_name_counts.clear()
        self._temp_dir = None
        self._run_id = None
        self._word_converter.close()
        logger.debug("Finished processing run with %d cleanup warning(s).", len(cleanup_errors))
        return cleanup_errors

    def convert_docx_to_pdf(self, input_path: Path) -> Path:
        if self._temp_dir is None or self._run_id is None:
            self.start_run()

        output_path = self._build_temp_pdf_path(input_path)
        logger.debug("Converting Word document to temporary PDF: input=%s output=%s", input_path, output_path)
        return self._word_converter.convert(input_path, output_path)

    def convert_image_to_pdf(self, input_path: Path) -> Path:
        if self._temp_dir is None or self._run_id is None:
            self.start_run()

        output_path = self._build_temp_pdf_path(input_path)
        logger.debug("Converting image to temporary PDF: input=%s output=%s", input_path, output_path)
        return self._image_converter.convert(input_path, output_path)

    def print_pdf(self, file_path: Path, printer_name: str | None) -> None:
        logger.debug("Dispatching PDF print for %s printer=%s", file_path, printer_name or "<default>")
        pdf_backend = self._backend_registry.get_backend(DocumentType.PDF)
        pdf_backend.print_document(file_path, printer_name)

    def is_word_conversion_available(self) -> tuple[bool, str | None]:
        return self._word_converter.check_available()

    def process_document(self, document: DocumentItem, printer_name: str | None) -> ProcessResult:
        try:
            if document.document_type is DocumentType.PDF:
                logger.debug("Processing native PDF document: %s", document.path)
                self.print_pdf(document.path, printer_name)
                return ProcessResult(success=True, printed_path=document.path)

            if document.document_type is DocumentType.IMAGE:
                logger.debug("Processing image document through PDF conversion pipeline: %s", document.path)
                converted_pdf = self.convert_image_to_pdf(document.path)
                self._pending_cleanup.add(converted_pdf)
                self.print_pdf(converted_pdf, printer_name)

                return ProcessResult(
                    success=True,
                    printed_path=converted_pdf,
                )

            if document.document_type is DocumentType.WORD:
                logger.debug("Processing Word document through PDF conversion pipeline: %s", document.path)
                converted_pdf = self.convert_docx_to_pdf(document.path)
                self._pending_cleanup.add(converted_pdf)
                self.print_pdf(converted_pdf, printer_name)

                return ProcessResult(
                    success=True,
                    printed_path=converted_pdf,
                )

            logger.error("No processor available for document type %s", document.document_type.value)
            return ProcessResult(
                success=False,
                reason=f"No processor available for {document.document_type.value}.",
            )
        except PrintBackendError as exc:
            logger.error("Document processing failed for %s: %s", document.path, exc)
            return ProcessResult(success=False, reason=str(exc))

    def _build_temp_pdf_path(self, input_path: Path) -> Path:
        stem = "".join(character if character.isalnum() else "_" for character in input_path.stem).strip("_")
        stem = stem or "document"
        count = self._temp_name_counts.get(stem, 0) + 1
        self._temp_name_counts[stem] = count
        return self._temp_dir.joinpath(f"{self._run_id}-{stem}-{count}.pdf")

    def _delete_temp_file(self, temp_path: Path) -> str | None:
        try:
            temp_path.unlink(missing_ok=True)
            self._pending_cleanup.discard(temp_path)
            logger.debug("Deleted temporary PDF: %s", temp_path)
            return None
        except OSError as exc:
            logger.warning("Failed to delete temporary PDF %s: %s", temp_path, exc)
            return f"Temporary file cleanup failed for {temp_path.name}: {exc}"
