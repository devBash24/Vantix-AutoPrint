import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from domain.models import DocumentItem, DocumentType
from services.backends.base import PrintBackendError
from services.document_processor import DocumentProcessorService, ImageConversionError, WordConversionError


class _StubBackend:
    def __init__(self) -> None:
        self.calls: list[tuple[Path, str | None]] = []

    def print_document(self, file_path: Path, printer_name: str | None = None) -> None:
        self.calls.append((file_path, printer_name))


class _StubRegistry:
    def __init__(self) -> None:
        self.pdf_backend = _StubBackend()
        self.image_backend = _StubBackend()

    def get_backend(self, document_type: DocumentType):
        if document_type is DocumentType.PDF:
            return self.pdf_backend
        if document_type is DocumentType.IMAGE:
            return self.image_backend
        raise PrintBackendError(f"No backend registered for {document_type.value}.")


class _RecordingConverter:
    def __init__(self, output_path: Path | None = None, error: Exception | None = None) -> None:
        self.output_path = output_path
        self.error = error
        self.convert_calls: list[tuple[Path, Path]] = []
        self.close_calls = 0

    def convert(self, input_path: Path, output_path: Path) -> Path:
        self.convert_calls.append((input_path, output_path))
        if self.error is not None:
            raise self.error
        if self.output_path is not None:
            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self.output_path.write_text("pdf", encoding="utf-8")
            return self.output_path
        output_path.write_text("pdf", encoding="utf-8")
        return output_path

    def close(self) -> None:
        self.close_calls += 1


class _RecordingImageConverter:
    def __init__(self, output_path: Path | None = None, error: Exception | None = None) -> None:
        self.output_path = output_path
        self.error = error
        self.convert_calls: list[tuple[Path, Path]] = []

    def convert(self, input_path: Path, output_path: Path) -> Path:
        self.convert_calls.append((input_path, output_path))
        if self.error is not None:
            raise self.error
        if self.output_path is not None:
            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self.output_path.write_text("pdf", encoding="utf-8")
            return self.output_path
        output_path.write_text("pdf", encoding="utf-8")
        return output_path


class DocumentProcessorServiceTests(unittest.TestCase):
    def test_pdf_documents_print_directly(self) -> None:
        registry = _StubRegistry()
        processor = DocumentProcessorService(registry)
        document = DocumentItem(
            path=Path("invoice.pdf"),
            display_name="invoice.pdf",
            document_type=DocumentType.PDF,
        )

        processor.start_run()
        with self.assertLogs("vantix.services.document_processor", level="DEBUG") as captured:
            result = processor.process_document(document, "Office Printer")
        processor.finish_run()

        self.assertTrue(result.success)
        self.assertEqual(registry.pdf_backend.calls, [(Path("invoice.pdf"), "Office Printer")])
        self.assertTrue(any("Processing native PDF document" in message for message in captured.output))

    def test_word_documents_convert_then_print_and_delete_temp_pdf_at_run_end(self) -> None:
        registry = _StubRegistry()
        processor = DocumentProcessorService(registry)

        with TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "contract.docx"
            source.write_text("source", encoding="utf-8")
            converted = Path(temp_dir) / "converted.pdf"

            converter = _RecordingConverter(output_path=converted)
            processor._word_converter = converter
            processor.start_run()

            document = DocumentItem(
                path=source,
                display_name=source.name,
                document_type=DocumentType.WORD,
            )
            with self.assertLogs("vantix.services.document_processor", level="DEBUG") as captured:
                result = processor.process_document(document, "Office Printer")
            self.assertTrue(converted.exists())
            cleanup_errors = processor.finish_run()

        self.assertTrue(result.success)
        self.assertEqual(len(converter.convert_calls), 1)
        self.assertEqual(registry.pdf_backend.calls, [(converted, "Office Printer")])
        self.assertFalse(converted.exists())
        self.assertEqual(result.cleanup_errors, [])
        self.assertEqual(cleanup_errors, [])
        self.assertEqual(converter.close_calls, 2)
        self.assertTrue(any("Processing Word document through PDF conversion pipeline" in message for message in captured.output))

    def test_image_documents_convert_then_print_and_delete_temp_pdf_at_run_end(self) -> None:
        registry = _StubRegistry()
        processor = DocumentProcessorService(registry)

        with TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "photo.png"
            source.write_text("source", encoding="utf-8")
            converted = Path(temp_dir) / "photo.pdf"

            converter = _RecordingImageConverter(output_path=converted)
            processor._image_converter = converter
            processor.start_run()

            document = DocumentItem(
                path=source,
                display_name=source.name,
                document_type=DocumentType.IMAGE,
            )
            with self.assertLogs("vantix.services.document_processor", level="DEBUG") as captured:
                result = processor.process_document(document, "Office Printer")
            self.assertTrue(converted.exists())
            cleanup_errors = processor.finish_run()

        self.assertTrue(result.success)
        self.assertEqual(len(converter.convert_calls), 1)
        self.assertEqual(registry.pdf_backend.calls, [(converted, "Office Printer")])
        self.assertEqual(registry.image_backend.calls, [])
        self.assertFalse(converted.exists())
        self.assertEqual(result.cleanup_errors, [])
        self.assertEqual(cleanup_errors, [])
        self.assertTrue(any("Processing image document through PDF conversion pipeline" in message for message in captured.output))

    def test_word_documents_fail_cleanly_when_word_is_unavailable(self) -> None:
        registry = _StubRegistry()
        processor = DocumentProcessorService(registry)
        processor._word_converter = _RecordingConverter(error=WordConversionError("Word unavailable"))
        processor.start_run()

        document = DocumentItem(
            path=Path("locked.docx"),
            display_name="locked.docx",
            document_type=DocumentType.WORD,
        )
        with self.assertLogs("vantix.services.document_processor", level="ERROR") as captured:
            result = processor.process_document(document, "Office Printer")
        processor.finish_run()

        self.assertFalse(result.success)
        self.assertEqual(result.reason, "Word unavailable")
        self.assertEqual(registry.pdf_backend.calls, [])
        self.assertTrue(any("Document processing failed" in message for message in captured.output))

    def test_image_documents_fail_cleanly_when_conversion_fails(self) -> None:
        registry = _StubRegistry()
        processor = DocumentProcessorService(registry)
        processor._image_converter = _RecordingImageConverter(error=ImageConversionError("Image unavailable"))
        processor.start_run()

        document = DocumentItem(
            path=Path("broken.png"),
            display_name="broken.png",
            document_type=DocumentType.IMAGE,
        )
        with self.assertLogs("vantix.services.document_processor", level="ERROR") as captured:
            result = processor.process_document(document, "Office Printer")
        processor.finish_run()

        self.assertFalse(result.success)
        self.assertEqual(result.reason, "Image unavailable")
        self.assertEqual(registry.pdf_backend.calls, [])
        self.assertTrue(any("Document processing failed" in message for message in captured.output))
