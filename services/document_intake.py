from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from domain.models import DocumentItem, DocumentType, QueueStatus


SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
SUPPORTED_EXTENSIONS = {".pdf", *SUPPORTED_IMAGE_EXTENSIONS}
DISPLAY_FILTER = "Documents (*.pdf *.jpg *.jpeg *.png *.tif *.tiff *.bmp)"


@dataclass(slots=True)
class IntakeResult:
    accepted: list[DocumentItem]
    rejected_messages: list[str]


class DocumentIntakeService:
    def ingest_paths(
        self,
        file_paths: Iterable[str],
        existing_documents: Sequence[DocumentItem],
    ) -> IntakeResult:
        accepted: list[DocumentItem] = []
        rejected_messages: list[str] = []
        existing_paths = {document.path.resolve() for document in existing_documents}

        for file_path in file_paths:
            path = Path(file_path).expanduser()

            try:
                resolved = path.resolve(strict=True)
            except FileNotFoundError:
                rejected_messages.append(f"{path.name}: file not found.")
                continue

            if not resolved.is_file():
                rejected_messages.append(f"{resolved.name}: not a file.")
                continue

            if resolved in existing_paths:
                rejected_messages.append(f"{resolved.name}: duplicate ignored.")
                continue

            document_type = self.detect_type(resolved)
            if document_type is DocumentType.UNSUPPORTED:
                rejected_messages.append(f"{resolved.name}: unsupported format.")
                continue

            accepted.append(
                DocumentItem(
                    path=resolved,
                    display_name=resolved.name,
                    document_type=document_type,
                    validation_message="Supported",
                    status=QueueStatus.STAGED,
                    status_message="Ready to print",
                )
            )
            existing_paths.add(resolved)

        return IntakeResult(accepted=accepted, rejected_messages=rejected_messages)

    def detect_type(self, path: Path) -> DocumentType:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            return DocumentType.PDF
        if suffix in SUPPORTED_IMAGE_EXTENSIONS:
            return DocumentType.IMAGE
        return DocumentType.UNSUPPORTED
