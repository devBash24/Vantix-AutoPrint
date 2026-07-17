from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QDragEnterEvent, QDropEvent, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy, QVBoxLayout, QWidget

from services.document_intake import SUPPORTED_EXTENSIONS


class DropIllustration(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(152, 152)

    def paintEvent(self, event) -> None:  # noqa: N802
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        printer_path = QPainterPath()
        printer_path.addRoundedRect(28, 70, 96, 42, 10, 10)
        painter.fillPath(printer_path, QColor("#bfdbfe"))
        painter.setPen(QPen(QColor("#60a5fa"), 2))
        painter.drawPath(printer_path)

        tray_path = QPainterPath()
        tray_path.addRoundedRect(40, 100, 72, 28, 6, 6)
        painter.fillPath(tray_path, QColor("#ffffff"))
        painter.setPen(QPen(QColor("#93c5fd"), 2))
        painter.drawPath(tray_path)

        top_path = QPainterPath()
        top_path.addRoundedRect(48, 48, 56, 28, 8, 8)
        painter.fillPath(top_path, QColor("#2563eb"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(top_path)

        paper = QPainterPath()
        paper.moveTo(60, 18)
        paper.lineTo(86, 18)
        paper.lineTo(102, 34)
        paper.lineTo(102, 68)
        paper.quadTo(102, 74, 96, 74)
        paper.lineTo(60, 74)
        paper.quadTo(54, 74, 54, 68)
        paper.lineTo(54, 24)
        paper.quadTo(54, 18, 60, 18)
        painter.fillPath(paper, QColor("#ffffff"))
        painter.setPen(QPen(QColor("#bfdbfe"), 2))
        painter.drawPath(paper)

        painter.setPen(QPen(QColor("#93c5fd"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(66, 40, 80, 40)
        painter.drawLine(66, 50, 88, 50)
        painter.drawLine(66, 60, 84, 60)


class DropZone(QFrame):
    files_dropped = Signal(list)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("dropzone", True)
        self.setProperty("active", False)
        self.setAcceptDrops(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(18)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(DropIllustration(), 0, Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Drag & Drop Documents Here")
        title.setProperty("role", "dropTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("PDF and image files will be staged for printing.")
        subtitle.setProperty("role", "dropSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        hint = QLabel("Supported formats: PDF, DOC, DOCX, JPG, JPEG, PNG, TIF, TIFF, BMP")
        hint.setProperty("role", "muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if self._extract_supported_paths(event):
            self._set_active(True)
            event.acceptProposedAction()
            return
        event.ignore()

    def dragLeaveEvent(self, event) -> None:  # noqa: N802
        self._set_active(False)
        event.accept()

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        self._set_active(False)
        file_paths = self._extract_supported_paths(event)
        if file_paths:
            self.files_dropped.emit(file_paths)
            event.acceptProposedAction()
            return
        event.ignore()

    def _extract_supported_paths(self, event) -> list[str]:
        if not event.mimeData().hasUrls():
            return []

        supported_paths: list[str] = []
        for url in event.mimeData().urls():
            local_path = url.toLocalFile()
            path = Path(local_path)
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
                supported_paths.append(str(path))
        return supported_paths

    def _set_active(self, active: bool) -> None:
        self.setProperty("active", active)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()
