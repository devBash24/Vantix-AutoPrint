from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from domain.models import DocumentItem


class QueueTableModel(QAbstractTableModel):
    HEADERS = ["File", "Type", "Status", "Message"]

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
                return document.document_type.value
            if index.column() == 2:
                return document.status.value
            if index.column() == 3:
                return document.status_message
        return None

    def headerData(self, section: int, orientation, role: int = Qt.ItemDataRole.DisplayRole):  # noqa: N802
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self.HEADERS[section]
        return None

    def set_documents(self, documents: list[DocumentItem]) -> None:
        self.beginResetModel()
        self._documents = list(documents)
        self.endResetModel()
