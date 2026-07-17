from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from services.printer_service import PrinterService
from services.settings_service import SettingsService


class SettingsDialog(QDialog):
    def __init__(
        self,
        settings_service: SettingsService,
        printer_service: PrinterService,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.settings_service = settings_service
        self.printer_service = printer_service

        self.setWindowTitle("Settings")
        self.setObjectName("settingsDialog")
        self.setModal(True)
        self.setMinimumWidth(420)

        self._build_ui()
        self._load_values()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        printer_label = QLabel("Default Printer")
        self.printer_combo = QComboBox()
        layout.addWidget(printer_label)
        layout.addWidget(self.printer_combo)

        interval_label = QLabel("Interval between items (seconds)")
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(0, 300)
        layout.addWidget(interval_label)
        layout.addWidget(self.interval_spin)

        button_row = QHBoxLayout()
        button_row.addStretch(1)

        cancel_button = QPushButton("Cancel")
        cancel_button.setProperty("variant", "outline")
        cancel_button.clicked.connect(self.reject)
        button_row.addWidget(cancel_button)

        save_button = QPushButton("Save")
        save_button.setProperty("variant", "primary")
        save_button.clicked.connect(self._save)
        button_row.addWidget(save_button)

        layout.addLayout(button_row)

    def _load_values(self) -> None:
        printers = self.printer_service.list_printers()
        saved_printer = self.settings_service.get_selected_printer()
        default_printer = self.printer_service.default_printer()
        target_printer = saved_printer if self.printer_service.is_available(saved_printer) else default_printer

        self.printer_combo.clear()
        self.printer_combo.addItems(printers)

        if target_printer:
            index = self.printer_combo.findText(target_printer)
            if index >= 0:
                self.printer_combo.setCurrentIndex(index)

        self.interval_spin.setValue(self.settings_service.get_interval_seconds())

    def _save(self) -> None:
        printer_name = self.printer_combo.currentText()
        if printer_name:
            self.settings_service.set_selected_printer(printer_name)
        self.settings_service.set_interval_seconds(self.interval_spin.value())
        self.accept()
