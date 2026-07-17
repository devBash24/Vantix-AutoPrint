import unittest
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from domain.models import DocumentItem, DocumentType, QueueStatus
from ui.models import QueueTableModel


class QueueTableModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.model = QueueTableModel()

    def test_headers_are_file_and_result(self) -> None:
        self.assertEqual(self.model.columnCount(), 2)
        self.assertEqual(self.model.headerData(0, Qt.Orientation.Horizontal), "File")
        self.assertEqual(self.model.headerData(1, Qt.Orientation.Horizontal), "Result")

    def test_file_column_returns_name_icon_and_full_path_tooltip(self) -> None:
        document = DocumentItem(
            path=Path(r"C:\Users\bashj\Downloads\sample.png"),
            display_name="sample.png",
            document_type=DocumentType.IMAGE,
        )
        self.model.set_documents([document])

        index = self.model.index(0, 0)

        self.assertEqual(self.model.data(index, Qt.ItemDataRole.DisplayRole), "sample.png")
        self.assertIsInstance(self.model.data(index, Qt.ItemDataRole.DecorationRole), QIcon)
        self.assertEqual(self.model.data(index, Qt.ItemDataRole.ToolTipRole), str(document.path))

    def test_result_column_merges_failed_status_and_message(self) -> None:
        document = DocumentItem(
            path=Path("broken.docx"),
            display_name="broken.docx",
            document_type=DocumentType.WORD,
            status=QueueStatus.FAILED,
            status_message="Microsoft Word is not installed or could not be started.",
        )
        self.model.set_documents([document])

        index = self.model.index(0, 1)
        expected = "Failed: Microsoft Word is not installed or could not be started."

        self.assertEqual(self.model.data(index, Qt.ItemDataRole.DisplayRole), expected)
        self.assertEqual(self.model.data(index, Qt.ItemDataRole.ToolTipRole), expected)

    def test_result_column_merges_completed_status_and_message(self) -> None:
        document = DocumentItem(
            path=Path("invoice.pdf"),
            display_name="invoice.pdf",
            document_type=DocumentType.PDF,
            status=QueueStatus.COMPLETED,
            status_message="Sent to printer",
        )
        self.model.set_documents([document])

        index = self.model.index(0, 1)
        self.assertEqual(
            self.model.data(index, Qt.ItemDataRole.DisplayRole),
            "Completed: Sent to printer",
        )
