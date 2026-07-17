import logging
import time
from typing import Sequence

from PySide6.QtCore import QThread, Signal

from domain.models import DocumentItem, QueueStatus
from services.backends.base import PrintBackendError
from services.print_queue_service import PrintQueueService


logger = logging.getLogger("vantix.workers.print_worker")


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
        logger.debug("Stop requested for active print run.")

    def run(self) -> None:
        was_stopped = False
        had_failures = False

        try:
            logger.debug(
                "Print worker starting run with %d documents on printer=%s interval=%ss",
                len(self._queue_documents),
                self._printer_name or "<default>",
                self._interval_seconds,
            )
            self.status_changed.emit("Printing")

            for index, document in enumerate(self._queue_documents):
                if self._stop_requested:
                    logger.debug("Stopping before processing item index=%d", index)
                    self._mark_remaining_skipped(index)
                    self.status_changed.emit("Stopped")
                    self.active_file_changed.emit("None", "None")
                    self.countdown_changed.emit(0)
                    was_stopped = True
                    return

                next_name = self._queue_documents[index + 1].display_name if index + 1 < len(self._queue_documents) else "None"
                logger.debug(
                    "Processing queue item index=%d current=%s next=%s",
                    index,
                    document.display_name,
                    next_name,
                )
                self.active_file_changed.emit(document.display_name, next_name)
                self.item_updated.emit(index, QueueStatus.PRINTING.value, "Sending to printer")

                try:
                    self._queue_service.print_document(document, self._printer_name)
                except PrintBackendError as exc:
                    had_failures = True
                    logger.error("Queue item failed at index=%d file=%s: %s", index, document.path, exc)
                    self.item_updated.emit(index, QueueStatus.FAILED.value, str(exc))
                else:
                    logger.debug("Queue item completed at index=%d file=%s", index, document.path)
                    self.item_updated.emit(index, QueueStatus.COMPLETED.value, "Sent to printer")

                if index == len(self._queue_documents) - 1:
                    continue

                for remaining in range(self._interval_seconds, 0, -1):
                    if self._stop_requested:
                        logger.debug("Stopping during interval countdown after index=%d", index)
                        self._mark_remaining_skipped(index + 1)
                        self.status_changed.emit("Stopped")
                        self.active_file_changed.emit("None", "None")
                        self.countdown_changed.emit(0)
                        was_stopped = True
                        return
                    self.countdown_changed.emit(remaining)
                    time.sleep(1)

            self.countdown_changed.emit(0)
            self.active_file_changed.emit("None", "None")
            if had_failures:
                self.status_changed.emit("Completed with failures")
                logger.debug("Print worker completed run with one or more failed items.")
            else:
                self.status_changed.emit("Completed")
                logger.debug("Print worker completed run successfully.")
        finally:
            cleanup_errors = self._queue_service.finish_run()
            if cleanup_errors:
                logger.warning("Print worker cleanup warnings: %s", cleanup_errors)
                self.status_changed.emit("Completed with cleanup warnings")
            else:
                logger.debug("Print worker cleanup completed without warnings.")
            self.queue_finished.emit(was_stopped)

    def _mark_remaining_skipped(self, start_index: int) -> None:
        logger.debug("Marking remaining queue items as skipped starting at index=%d", start_index)
        for index in range(start_index, len(self._queue_documents)):
            self.item_updated.emit(index, QueueStatus.SKIPPED.value, "Stopped by user")
