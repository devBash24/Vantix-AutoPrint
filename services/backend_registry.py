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

    def get_backend(self, document_type: DocumentType):
        backend = self._backends.get(document_type)
        if backend is None:
            raise PrintBackendError(f"No backend registered for {document_type.value}.")
        return backend

    def print_document(self, document: DocumentItem, printer_name: str | None = None) -> None:
        backend = self.get_backend(document.document_type)
        backend.print_document(document.path, printer_name)
