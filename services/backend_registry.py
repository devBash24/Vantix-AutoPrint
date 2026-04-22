from domain.models import DocumentItem, DocumentType
from services.backends.base import PrintBackendError
from services.backends.image_backend import ImagePrintBackend
from services.backends.pdf_backend import PdfPrintBackend


class PrintBackendRegistry:
    def __init__(self) -> None:
        self._backends = {
            DocumentType.PDF: PdfPrintBackend(),
            DocumentType.IMAGE: ImagePrintBackend(),
        }

    def print_document(self, document: DocumentItem, printer_name: str | None = None) -> None:
        backend = self._backends.get(document.document_type)
        if backend is None:
            raise PrintBackendError(f"No backend registered for {document.document_type.value}.")
        backend.print_document(document.path, printer_name)
