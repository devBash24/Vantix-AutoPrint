from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout

from app import APP_NAME, APP_VERSION, ORGANIZATION_NAME
from app.resources import LOGO_PATH


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"About {APP_NAME}")
        self.setModal(True)
        self.setMinimumWidth(520)

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_pixmap = self._load_logo()
        if logo_pixmap is not None:
            logo.setPixmap(logo_pixmap)
        layout.addWidget(logo)

        title = QLabel(APP_NAME)
        title.setObjectName("headerTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        version = QLabel(f"Version {APP_VERSION}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setProperty("role", "muted")
        layout.addWidget(version)

        summary = QLabel(
            "A lightweight desktop app for staged document printing with queue controls,"
            " printer selection, and timed intervals."
        )
        summary.setWordWrap(True)
        summary.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(summary)

        features = QLabel(
            "Core features:\n"
            "• Drag and drop or add files manually\n"
            "• Print queue visibility and status tracking\n"
            "• Default printer selection\n"
            "• Configurable delay between print jobs\n"
            "• Start/stop control for active print runs"
        )
        features.setWordWrap(True)
        layout.addWidget(features)

        credits = QLabel(f"© {ORGANIZATION_NAME}")
        credits.setProperty("role", "muted")
        credits.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(credits)

        close_button = QPushButton("Close")
        close_button.setProperty("variant", "primary")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)

    def _load_logo(self) -> QPixmap | None:
        if not LOGO_PATH.is_file():
            return None
        pixmap = QPixmap(str(LOGO_PATH))
        if pixmap.isNull():
            return None
        return pixmap.scaled(
            88,
            88,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
