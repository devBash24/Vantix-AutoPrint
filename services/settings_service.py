from PySide6.QtCore import QSettings

from app import APP_NAME, ORGANIZATION_NAME

DEFAULT_INTERVAL_SECONDS = 5
MIN_INTERVAL_SECONDS = 0
MAX_INTERVAL_SECONDS = 300


class SettingsService:
    def __init__(self) -> None:
        self._settings = QSettings(ORGANIZATION_NAME, APP_NAME)

    def get_selected_printer(self) -> str | None:
        return self._settings.value("print/selected_printer", None)

    def set_selected_printer(self, printer_name: str) -> None:
        self._settings.setValue("print/selected_printer", printer_name)

    def get_interval_seconds(self) -> int:
        value = self._settings.value("print/interval_seconds", DEFAULT_INTERVAL_SECONDS)
        try:
            interval = int(value)
        except (TypeError, ValueError):
            return DEFAULT_INTERVAL_SECONDS
        return max(MIN_INTERVAL_SECONDS, min(MAX_INTERVAL_SECONDS, interval))

    def set_interval_seconds(self, seconds: int) -> None:
        interval = max(MIN_INTERVAL_SECONDS, min(MAX_INTERVAL_SECONDS, int(seconds)))
        self._settings.setValue("print/interval_seconds", interval)
