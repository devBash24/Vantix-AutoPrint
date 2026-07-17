import logging
from dataclasses import replace
from typing import Sequence

from domain.models import DocumentItem, DocumentType, QueueStatus
from services.backend_registry import PrintBackendRegistry
from services.document_processor import DocumentProcessorService
from services.backends.base import PrintBackendError


logger = logging.getLogger("vantix.services.print_queue")


class PrintQueueService:
    def __init__(self, backend_registry: PrintBackendRegistry) -> None:
        self._backend_registry = backend_registry
        self._processor = DocumentProcessorService(backend_registry)

    def create_queue(self, staged_documents: Sequence[DocumentItem]) -> list[DocumentItem]:
        logger.debug("Starting queue run for %d staged documents.", len(staged_documents))
        self._processor.start_run()
        return [
            replace(
                document,
                status=QueueStatus.PENDING,
                status_message="Waiting in queue",
            )
            for document in staged_documents
        ]

    def print_document(self, document: DocumentItem, printer_name: str | None) -> None:
        logger.debug(
            "Processing queue item %s (%s) for printer=%s",
            document.path,
            document.document_type.value,
            printer_name or "<default>",
        )
        result = self._processor.process_document(document, printer_name)
        if not result.success:
            logger.error("Queue item failed for %s: %s", document.path, result.reason)
            raise PrintBackendError(result.reason or f"Failed to process {document.display_name}.")
        logger.debug("Queue item completed for %s", document.path)

    def finish_run(self) -> list[str]:
        cleanup_errors = self._processor.finish_run()
        if cleanup_errors:
            logger.warning("Queue run finished with cleanup warnings: %s", cleanup_errors)
        else:
            logger.debug("Queue run finished cleanly.")
        return cleanup_errors

    def requires_word_support(self, staged_documents: Sequence[DocumentItem]) -> bool:
        return any(document.document_type is DocumentType.WORD for document in staged_documents)

    def check_word_support(self) -> tuple[bool, str | None]:
        return self._processor.is_word_conversion_available()
