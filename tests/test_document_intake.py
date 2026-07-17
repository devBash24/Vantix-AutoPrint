import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from domain.models import DocumentType
from services.document_intake import DocumentIntakeService


class DocumentIntakeServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = DocumentIntakeService()

    def test_detect_type_supports_word_documents(self) -> None:
        self.assertEqual(self.service.detect_type(Path("report.doc")), DocumentType.WORD)
        self.assertEqual(self.service.detect_type(Path("report.docx")), DocumentType.WORD)

    def test_ingest_paths_accepts_docx_files(self) -> None:
        with TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "sample.docx"
            source.write_text("placeholder", encoding="utf-8")

            with self.assertLogs("vantix.services.document_intake", level="DEBUG") as captured:
                result = self.service.ingest_paths([str(source)], [])

        self.assertEqual(len(result.accepted), 1)
        self.assertEqual(result.accepted[0].document_type, DocumentType.WORD)
        self.assertEqual(result.rejected_messages, [])
        self.assertTrue(any("Accepted" in message for message in captured.output))

    def test_ingest_paths_logs_duplicate_rejection(self) -> None:
        with TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "sample.pdf"
            source.write_text("placeholder", encoding="utf-8")
            existing = self.service.ingest_paths([str(source)], []).accepted

            with self.assertLogs("vantix.services.document_intake", level="DEBUG") as captured:
                result = self.service.ingest_paths([str(source)], existing)

        self.assertEqual(result.accepted, [])
        self.assertEqual(result.rejected_messages, ["sample.pdf: duplicate ignored."])
        self.assertTrue(any("Rejected duplicate file" in message for message in captured.output))
