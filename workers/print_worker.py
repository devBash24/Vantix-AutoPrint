import time
from typing import Sequence

from PySide6.QtCore import QThread, Signal

from domain.models import DocumentItem, QueueStatus
from services.backends.base import PrintBackendError
from services.print_queue_service import PrintQueueService


class PrintWorker(QThread):
    item_updated = Signal(int, str, str)
    active_file_changed = Signal(str, str)
    countdown_changed = Signal(int)
    status_changed = Signal(str)
    queue_finished = Signal(bool)

    def __init__(
        self,
        queue_service: PrintQueueService,
        queue_documents: Sequence[DocumentItem],
        printer_name: str | None,
        interval_seconds: int,
    ) -> None:
        super().__init__()
        self._queue_service = queue_service
        self._queue_documents = list(queue_documents)
        self._printer_name = printer_name
        self._interval_seconds = max(0, int(interval_seconds))
        self._stop_requested = False

    def request_stop(self) -> None:
        self._stop_requested = True

    def run(self) -> None:
        self.status_changed.emit("Printing")

        for index, document in enumerate(self._queue_documents):
            if self._stop_requested:
                self._mark_remaining_skipped(index)
                self.status_changed.emit("Stopped")
                self.active_file_changed.emit("None", "None")
                self.countdown_changed.emit(0)
                self.queue_finished.emit(True)
                return

            next_name = self._queue_documents[index + 1].display_name if index + 1 < len(self._queue_documents) else "None"
            self.active_file_changed.emit(document.display_name, next_name)
            self.item_updated.emit(index, QueueStatus.PRINTING.value, "Sending to printer")

            try:
                self._queue_service.print_document(document, self._printer_name)
            except PrintBackendError as exc:
                self.item_updated.emit(index, QueueStatus.FAILED.value, str(exc))
            else:
                self.item_updated.emit(index, QueueStatus.COMPLETED.value, "Sent to printer")

            if index == len(self._queue_documents) - 1:
                continue

            for remaining in range(self._interval_seconds, 0, -1):
                if self._stop_requested:
                    self._mark_remaining_skipped(index + 1)
                    self.status_changed.emit("Stopped")
                    self.active_file_changed.emit("None", "None")
                    self.countdown_changed.emit(0)
                    self.queue_finished.emit(True)
                    return
                self.countdown_changed.emit(remaining)
                time.sleep(1)

        self.countdown_changed.emit(0)
        self.active_file_changed.emit("None", "None")
        self.status_changed.emit("Completed")
        self.queue_finished.emit(False)

    def _mark_remaining_skipped(self, start_index: int) -> None:
        for index in range(start_index, len(self._queue_documents)):
            self.item_updated.emit(index, QueueStatus.SKIPPED.value, "Stopped by user")
