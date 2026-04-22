from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QLineEdit,
    QSizePolicy,
    QStackedWidget,
    QTableView,
    QVBoxLayout,
    QWidget,
    QAbstractItemView,
    QHeaderView,
    QStyle,
)

from app import APP_NAME, APP_VERSION
from app.resources import LOGO_PATH
from domain.models import AppState, DocumentItem, QueueStatus, ViewMode
from services import (
    DocumentIntakeService,
    PrintBackendRegistry,
    PrinterService,
    PrintQueueService,
    SettingsService,
)
from services.document_intake import DISPLAY_FILTER, SUPPORTED_EXTENSIONS
from ui.models import QueueTableModel
from ui.settings_dialog import SettingsDialog
from ui.widgets import Card, DropZone, StagedFileList
from workers import PrintWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.document_intake_service = DocumentIntakeService()
        self.printer_service = PrinterService()
        self.settings_service = SettingsService()
        self.queue_service = PrintQueueService(PrintBackendRegistry())

        self.app_state = AppState()
        self.staged_documents: list[DocumentItem] = []
        self.filtered_staged_documents: list[DocumentItem] = []
        self.queue_documents: list[DocumentItem] = []
        self.print_worker: PrintWorker | None = None

        self.queue_model = QueueTableModel()

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(self._load_brand_pixmap()))
        self.setMinimumSize(1120, 760)
        self.resize(1280, 840)
        self.setAcceptDrops(True)

        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(22)

        root.addLayout(self._build_header())
        root.addLayout(self._build_main_content(), 1)
        root.addWidget(self._build_footer())

        self._update_stage_view()
        self._update_footer_status()
        self._sync_controls()

    def dragEnterEvent(self, event) -> None:  # noqa: N802
        if self._extract_supported_paths(event):
            event.acceptProposedAction()
            return
        event.ignore()

    def dropEvent(self, event) -> None:  # noqa: N802
        file_paths = self._extract_supported_paths(event)
        if file_paths:
            self._ingest_files(file_paths)
            event.acceptProposedAction()
            return
        event.ignore()

    def _build_header(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(14)

        brand_layout = QHBoxLayout()
        brand_layout.setSpacing(14)

        icon_label = QLabel()
        icon_label.setPixmap(
            self._load_brand_pixmap().scaled(
                48,
                48,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        brand_layout.addWidget(icon_label, 0, Qt.AlignmentFlag.AlignVCenter)

        title = QLabel(APP_NAME)
        title.setObjectName("headerTitle")
        brand_layout.addWidget(title, 0, Qt.AlignmentFlag.AlignVCenter)

        brand_wrapper = QWidget()
        brand_wrapper.setLayout(brand_layout)
        layout.addWidget(brand_wrapper)
        layout.addStretch(1)

        settings_button = self._make_button(
            "Settings",
            "ghost",
            self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView),
        )
        settings_button.clicked.connect(self._show_settings_info)

        about_button = self._make_button(
            "About",
            "ghost",
            self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation),
        )
        about_button.clicked.connect(self._show_about_dialog)

        layout.addWidget(settings_button)
        layout.addWidget(about_button)
        return layout

    def _build_main_content(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(22)

        self.content_stack = QStackedWidget()
        self.content_stack.addWidget(self._build_staging_view())
        self.content_stack.addWidget(self._build_queue_view())

        layout.addWidget(self.content_stack, 3)

        side_panel = QVBoxLayout()
        side_panel.setSpacing(18)
        side_panel.setAlignment(Qt.AlignmentFlag.AlignTop)
        side_panel.addWidget(self._build_search_card())
        side_panel.addWidget(self._build_operations_card())
        side_panel.addStretch(1)

        side_widget = QWidget()
        side_widget.setLayout(side_panel)
        side_widget.setMinimumWidth(360)
        side_widget.setMaximumWidth(420)
        layout.addWidget(side_widget, 2)
        return layout

    def _build_staging_view(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.staging_stack = QStackedWidget()
        self.empty_drop_zone = DropZone()
        self.empty_drop_zone.files_dropped.connect(self._ingest_files)
        self.staging_stack.addWidget(self.empty_drop_zone)
        self.staging_stack.addWidget(self._build_staging_list_card())

        layout.addWidget(self.staging_stack)
        return page

    def _build_staging_list_card(self) -> QWidget:
        card = Card("Documents")
        self.staged_file_list = StagedFileList(self.style())
        card.add_widget(self.staged_file_list, 1)
        return card

    def _build_queue_view(self) -> QWidget:
        card = Card("Print Queue")
        helper = QLabel("The table below reflects the active print session in order.")
        helper.setProperty("role", "muted")
        card.add_widget(helper)

        self.queue_table = self._build_table(self.queue_model)
        self.queue_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        card.add_widget(self.queue_table, 1)
        return card

    def _build_operations_card(self) -> Card:
        card = Card("Operations")
        card.body_layout.setSpacing(12)

        helper = QLabel("Manage the staged documents before starting the print run.")
        helper.setProperty("role", "muted")
        card.add_widget(helper)

        self.add_files_button = self._make_button("Add Files", "primary")
        self.add_files_button.clicked.connect(self._add_files)
        card.add_widget(self.add_files_button)

        self.remove_selected_button = self._make_button("Remove Selected", "outline")
        self.remove_selected_button.clicked.connect(self._remove_selected)
        card.add_widget(self.remove_selected_button)

        self.clear_all_button = self._make_button("Clear All", "danger")
        self.clear_all_button.clicked.connect(self._clear_all)
        card.add_widget(self.clear_all_button)
        return card

    def _build_search_card(self) -> Card:
        card = Card("Search")
        card.body_layout.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search staged files")
        self.search_input.textChanged.connect(self._apply_search_filter)
        card.add_widget(self.search_input)
        return card

    def _build_footer(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("footerPanel")
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(16)
        layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        self.footer_status_label = QLabel("● Ready")
        self.footer_status_label.setObjectName("statusLabel")
        layout.addWidget(self.footer_status_label, 0, Qt.AlignmentFlag.AlignVCenter)

        self.footer_current_item_label = QLabel("")
        self.footer_current_item_label.setProperty("role", "muted")
        self.footer_current_item_label.setVisible(False)
        layout.addWidget(self.footer_current_item_label, 0, Qt.AlignmentFlag.AlignVCenter)

        layout.addStretch(1)

        self.cancel_button = self._make_button("Cancel", "danger")
        self.cancel_button.clicked.connect(self._cancel_printing)
        self.cancel_button.setVisible(False)
        layout.addWidget(self.cancel_button, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.start_button = self._make_button("Start Printing", "primary")
        self.start_button.setMinimumWidth(180)
        self.start_button.clicked.connect(self._toggle_start_stop)
        layout.addWidget(self.start_button, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return panel

    def _build_table(self, model) -> QTableView:
        table = QTableView()
        table.setModel(model)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setStretchLastSection(True)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setMinimumHeight(420)
        return table

    def _add_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Select documents", "", DISPLAY_FILTER)
        if files:
            self._ingest_files(files)

    def _ingest_files(self, file_paths: list[str]) -> None:
        result = self.document_intake_service.ingest_paths(file_paths, self.staged_documents)
        if result.accepted:
            self.staged_documents.extend(result.accepted)
            self._set_view_mode(ViewMode.STAGING)
        if result.rejected_messages:
            self._show_info("Some Files Were Skipped", "\n".join(result.rejected_messages[:8]))
        self._refresh_staged_list()

    def _remove_selected(self) -> None:
        if self.app_state.view_mode is not ViewMode.STAGING:
            return

        selected_ids = self.staged_file_list.selected_document_ids()
        if not selected_ids:
            return

        self.staged_documents = [
            document for document in self.staged_documents if document.id not in selected_ids
        ]
        self._refresh_staged_list()

    def _clear_all(self) -> None:
        if self.print_worker and self.print_worker.isRunning():
            return

        self.staged_documents.clear()
        self.filtered_staged_documents.clear()
        self.queue_documents.clear()
        self.search_input.clear()
        self.staged_file_list.set_documents([])
        self.queue_model.set_documents(self.queue_documents)
        self.app_state = AppState()
        self._set_view_mode(ViewMode.STAGING)
        self._update_stage_view()
        self._update_footer_status()
        self._sync_controls()

    def _toggle_start_stop(self) -> None:
        if self.print_worker and self.print_worker.isRunning():
            self.print_worker.request_stop()
            self.start_button.setEnabled(False)
            self.start_button.setText("Stopping...")
            return

        if not self.staged_documents:
            return

        printer_name = self._resolve_printer_name()
        interval_seconds = self.settings_service.get_interval_seconds()

        self.queue_documents = self.queue_service.create_queue(self.staged_documents)
        self.queue_model.set_documents(self.queue_documents)
        self._set_view_mode(ViewMode.QUEUE)

        self.print_worker = PrintWorker(
            self.queue_service,
            self.queue_documents,
            printer_name,
            interval_seconds,
        )
        self.print_worker.item_updated.connect(self._on_item_updated)
        self.print_worker.active_file_changed.connect(self._on_active_file_changed)
        self.print_worker.countdown_changed.connect(self._on_countdown_changed)
        self.print_worker.status_changed.connect(self._on_status_changed)
        self.print_worker.queue_finished.connect(self._on_queue_finished)
        self.print_worker.start()
        self._sync_controls()

    def _on_item_updated(self, index: int, status: str, message: str) -> None:
        document = self.queue_documents[index]
        document.status = QueueStatus(status)
        document.status_message = message
        self.queue_model.set_documents(self.queue_documents)
        self._update_footer_status()

    def _on_active_file_changed(self, current_file: str, next_file: str) -> None:
        self.app_state.current_file = current_file
        self.app_state.next_file = next_file
        self._update_footer_status()

    def _on_countdown_changed(self, seconds: int) -> None:
        self.app_state.countdown_text = "--" if seconds <= 0 else f"{seconds}s"
        self._update_footer_status()

    def _on_status_changed(self, status: str) -> None:
        self.app_state.status_text = status
        self._update_footer_status()
        self._sync_controls()

    def _on_queue_finished(self, was_stopped: bool) -> None:
        if self.print_worker:
            self.print_worker.wait(100)
            self.print_worker = None

        self.app_state.status_text = "Stopped" if was_stopped else "Completed"
        self.app_state.current_file = "None"
        self.app_state.next_file = "None"
        self.app_state.countdown_text = "--"
        self._update_footer_status()
        self._sync_controls()

    def _update_stage_view(self) -> None:
        self.staging_stack.setCurrentIndex(0 if not self.staged_documents else 1)

    def _set_view_mode(self, mode: ViewMode) -> None:
        self.app_state.view_mode = mode
        self.content_stack.setCurrentIndex(0 if mode is ViewMode.STAGING else 1)
        self._update_footer_status()
        self._sync_controls()

    def _update_footer_status(self) -> None:
        staged_count = len(self.staged_documents)
        queue_count = len(self.queue_documents)
        is_printing = self.print_worker is not None and self.print_worker.isRunning()

        footer_status = f"● {self.app_state.status_text}"
        if self.app_state.view_mode is ViewMode.STAGING:
            footer_status += f" | {staged_count} staged"
        else:
            completed = sum(1 for item in self.queue_documents if item.status is QueueStatus.COMPLETED)
            failed = sum(1 for item in self.queue_documents if item.status is QueueStatus.FAILED)
            footer_status += f" | {queue_count} queued | {completed} complete"
            if failed:
                footer_status += f" | {failed} failed"

        if is_printing and self.app_state.current_file and self.app_state.current_file != "None":
            footer_status += f" | Now: {self.app_state.current_file}"
            self.footer_current_item_label.setText(f"Current Item: {self.app_state.current_file}")
            self.footer_current_item_label.setVisible(True)
        else:
            self.footer_current_item_label.clear()
            self.footer_current_item_label.setVisible(False)

        self.footer_status_label.setText(footer_status)

    def _sync_controls(self) -> None:
        is_printing = self.print_worker is not None and self.print_worker.isRunning()
        has_staged_documents = bool(self.staged_documents)

        self.add_files_button.setEnabled(not is_printing)
        self.remove_selected_button.setEnabled(not is_printing and self.app_state.view_mode is ViewMode.STAGING and has_staged_documents)
        self.clear_all_button.setEnabled(not is_printing and (has_staged_documents or bool(self.queue_documents)))
        self.cancel_button.setEnabled(is_printing)
        self.cancel_button.setVisible(is_printing)
        self.search_input.setEnabled(self.app_state.view_mode is ViewMode.STAGING and not is_printing)

        if is_printing:
            self.start_button.setEnabled(True)
            self.start_button.setText("Stop Printing")
        else:
            self.start_button.setEnabled(has_staged_documents)
            self.start_button.setText("Start Printing")

    def _show_settings_info(self) -> None:
        dialog = SettingsDialog(
            settings_service=self.settings_service,
            printer_service=self.printer_service,
            parent=self,
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self._show_info("Settings Saved", "Printer and interval preferences were updated.")

    def _show_about_dialog(self) -> None:
        self._show_info("About", f"{APP_NAME}\nVersion {APP_VERSION}\nWindows-first PDF and image printing MVP.")

    def _cancel_printing(self) -> None:
        if self.print_worker and self.print_worker.isRunning():
            self.print_worker.request_stop()
            self.cancel_button.setEnabled(False)
            self.start_button.setEnabled(False)
            self.start_button.setText("Stopping...")

    def _show_info(self, title: str, message: str) -> None:
        QMessageBox.information(self, title, message)

    def _resolve_printer_name(self) -> str | None:
        saved_printer = self.settings_service.get_selected_printer()
        if self.printer_service.is_available(saved_printer):
            return saved_printer
        return self.printer_service.default_printer()

    def _apply_search_filter(self, text: str) -> None:
        query = text.strip().lower()
        if not query:
            self.filtered_staged_documents = list(self.staged_documents)
        else:
            self.filtered_staged_documents = [
                document
                for document in self.staged_documents
                if query in document.display_name.lower()
            ]
        self.staged_file_list.set_documents(self.filtered_staged_documents)
        self._update_stage_view()
        self._update_footer_status()
        self._sync_controls()

    def _refresh_staged_list(self) -> None:
        self._apply_search_filter(self.search_input.text())

    def _make_button(self, text: str, variant: str, icon: QIcon | None = None) -> QPushButton:
        button = QPushButton(text)
        button.setProperty("variant", variant)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        button.setFixedHeight(42)
        if icon is not None:
            button.setIcon(icon)
        button.style().unpolish(button)
        button.style().polish(button)
        return button

    def _extract_supported_paths(self, event) -> list[str]:
        if not event.mimeData().hasUrls():
            return []

        file_paths: list[str] = []
        for url in event.mimeData().urls():
            local_path = url.toLocalFile()
            path = Path(local_path)
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
                file_paths.append(str(path))
        return file_paths

    def _load_brand_pixmap(self) -> QPixmap:
        cached = getattr(self, "_cached_brand_pixmap", None)
        if cached is not None:
            return cached
        if LOGO_PATH.is_file():
            loaded = QPixmap(str(LOGO_PATH))
            if not loaded.isNull():
                self._cached_brand_pixmap = loaded
                return loaded
        self._cached_brand_pixmap = self._build_brand_icon()
        return self._cached_brand_pixmap

    def _build_brand_icon(self) -> QPixmap:
        pixmap = QPixmap(56, 56)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        base = QPainterPath()
        base.addRoundedRect(10, 22, 36, 18, 6, 6)
        painter.fillPath(base, QColor("#93c5fd"))
        painter.setPen(QPen(QColor("#2563eb"), 2))
        painter.drawPath(base)

        tray = QPainterPath()
        tray.addRoundedRect(16, 34, 24, 14, 4, 4)
        painter.fillPath(tray, QColor("#ffffff"))
        painter.setPen(QPen(QColor("#60a5fa"), 2))
        painter.drawPath(tray)

        top = QPainterPath()
        top.addRoundedRect(18, 12, 20, 14, 4, 4)
        painter.fillPath(top, QColor("#2563eb"))

        page = QPainterPath()
        page.moveTo(22, 4)
        page.lineTo(34, 4)
        page.lineTo(40, 10)
        page.lineTo(40, 22)
        page.lineTo(22, 22)
        painter.fillPath(page, QColor("#ffffff"))
        painter.setPen(QPen(QColor("#bfdbfe"), 1.5))
        painter.drawPath(page)
        painter.drawLine(34, 4, 34, 10)
        painter.drawLine(34, 10, 40, 10)

        painter.end()
        return pixmap
