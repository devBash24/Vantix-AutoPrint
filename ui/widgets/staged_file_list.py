from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QStyle

from app.resources import asset_path
from domain.models import DocumentItem


class StagedFileList(QListWidget):
    def __init__(self, style: QStyle, parent=None) -> None:
        super().__init__(parent)
        self._style = style
        self._icon_cache: dict[str, QIcon] = {}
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

    def _icon_for(self, document: DocumentItem) -> QIcon:
        extension = document.path.suffix.lower()
        icon_filename = self._filename_for_extension(extension)
        if icon_filename not in self._icon_cache:
            icon_path = asset_path(icon_filename)
            if icon_path.is_file():
                self._icon_cache[icon_filename] = QIcon(str(icon_path))
            else:
                self._icon_cache[icon_filename] = self._style.standardIcon(QStyle.StandardPixmap.SP_FileIcon)
        return self._icon_cache[icon_filename]

    def _filename_for_extension(self, extension: str) -> str:
        extension_map = {
            ".pdf": "pdf.png",
            ".jpg": "jpg.png",
            ".jpeg": "jpg.png",
            ".png": "png-file-.png",
            ".tif": "tiff.png",
            ".tiff": "tiff.png",
            ".doc": "doc.png",
            ".docx": "doc.png",
            ".csv": "csv.png",
            ".xls": "xlsx.png",
            ".xlsx": "xlsx.png",
        }
        return extension_map.get(extension, "unknown.png")
