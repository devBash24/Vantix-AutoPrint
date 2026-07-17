from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QStyle

from app.resources import asset_path


_ICON_CACHE: dict[str, QIcon] = {}


def icon_for_document_path(path: Path) -> QIcon:
    icon_filename = icon_filename_for_extension(path.suffix.lower())
    cached = _ICON_CACHE.get(icon_filename)
    if cached is not None:
        return cached

    icon_path = asset_path(icon_filename)
    if icon_path.is_file():
        icon = QIcon(str(icon_path))
    else:
        style = QApplication.style()
        if style is not None:
            icon = style.standardIcon(QStyle.StandardPixmap.SP_FileIcon)
        else:
            icon = QIcon()

    _ICON_CACHE[icon_filename] = icon
    return icon


def icon_filename_for_extension(extension: str) -> str:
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
