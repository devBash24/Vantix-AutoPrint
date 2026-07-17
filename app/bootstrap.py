from PySide6.QtWidgets import QApplication

from app import APP_NAME, APP_VERSION, ORGANIZATION_NAME
from app.logging import configure_logging
from app.styles import APP_STYLESHEET


def create_app() -> QApplication:
    configure_logging()
    app = QApplication([])
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORGANIZATION_NAME)
    app.setStyleSheet(APP_STYLESHEET)
    return app
