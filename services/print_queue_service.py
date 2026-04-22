from dataclasses import replace
from typing import Sequence

from domain.models import DocumentItem, QueueStatus
from services.backend_registry import PrintBackendRegistry


class PrintQueueService:
    def __init__(self, backend_registry: PrintBackendRegistry) -> None:
        self._backend_registry = backend_registry

    def create_queue(self, staged_documents: Sequence[DocumentItem]) -> list[DocumentItem]:
        return [
            replace(
                document,
                status=QueueStatus.PENDING,
                status_message="Waiting in queue",
            )
            for document in staged_documents
        ]

    def print_document(self, document: DocumentItem, printer_name: str | None) -> None:
        self._backend_registry.print_document(document, printer_name)
