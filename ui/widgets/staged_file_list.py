from PySide6.QtCore import QSize, Qt
from domain.models import DocumentItem
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QStyle
from ui.file_icons import icon_for_document_path


class StagedFileList(QListWidget):
    def __init__(self, style: QStyle, parent=None) -> None:
        super().__init__(parent)
        self._style = style
        self.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.setAlternatingRowColors(True)
        self.setUniformItemSizes(False)
        self.setIconSize(QSize(36, 36))
        self.setSpacing(8)

    def set_documents(self, documents: list[DocumentItem]) -> None:
        self.clear()
        for document in documents:
            item = QListWidgetItem(self._icon_for(document), document.display_name)
            item.setData(Qt.ItemDataRole.UserRole, document.id)
            item.setToolTip(str(document.path))
            item.setSizeHint(QSize(0, 62))
            self.addItem(item)

    def selected_document_ids(self) -> list[str]:
        return [item.data(Qt.ItemDataRole.UserRole) for item in self.selectedItems()]

    def _icon_for(self, document: DocumentItem):
        return icon_for_document_path(document.path)
