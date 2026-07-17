from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from domain.models import DocumentItem, QueueStatus
from ui.file_icons import icon_for_document_path


class QueueTableModel(QAbstractTableModel):
    HEADERS = ["File", "Result"]

    def __init__(self) -> None:
        super().__init__()
        self._documents: list[DocumentItem] = []

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self._documents)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self.HEADERS)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        document = self._documents[index.row()]
        if role == Qt.ItemDataRole.DisplayRole:
            if index.column() == 0:
                return document.display_name
            if index.column() == 1:
                return self._result_text(document)
        if role == Qt.ItemDataRole.DecorationRole and index.column() == 0:
            return icon_for_document_path(document.path)
        if role == Qt.ItemDataRole.ToolTipRole:
            if index.column() == 0:
                return str(document.path)
            if index.column() == 1:
                return self._result_text(document)
        return None

    def headerData(self, section: int, orientation, role: int = Qt.ItemDataRole.DisplayRole):  # noqa: N802
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.HEADERS[section]
        return None

    def set_documents(self, documents: list[DocumentItem]) -> None:
        self.beginResetModel()
        self._documents = list(documents)
        self.endResetModel()

    def _result_text(self, document: DocumentItem) -> str:
        message = document.status_message.strip()
        if not message:
            return document.status.value

        if document.status is QueueStatus.COMPLETED:
            return f"Completed: {message}"
        if document.status is QueueStatus.FAILED:
            return f"Failed: {message}"
        if document.status is QueueStatus.SKIPPED:
            return f"Skipped: {message}"
        if document.status is QueueStatus.PRINTING:
            return f"Printing: {message}"
        if document.status is QueueStatus.PENDING:
            return f"Pending: {message}"
        if document.status is QueueStatus.STAGED:
            return f"Staged: {message}"
        return f"{document.status.value}: {message}"
