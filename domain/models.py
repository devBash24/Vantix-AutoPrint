from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from uuid import uuid4


class DocumentType(str, Enum):
    PDF = "PDF"
    WORD = "Word"
    IMAGE = "Image"
    UNSUPPORTED = "Unsupported"


class QueueStatus(str, Enum):
    STAGED = "Staged"
    PENDING = "Pending"
    PRINTING = "Printing"
    COMPLETED = "Completed"
    FAILED = "Failed"
    SKIPPED = "Skipped"


class ViewMode(str, Enum):
    STAGING = "staging"
    QUEUE = "queue"


@dataclass(slots=True)
class DocumentItem:
    path: Path
    display_name: str
    document_type: DocumentType
    validation_message: str = "Ready"
    status: QueueStatus = QueueStatus.STAGED
    status_message: str = "Waiting"
    id: str = field(default_factory=lambda: uuid4().hex)


@dataclass(slots=True)
class AppState:
    view_mode: ViewMode = ViewMode.STAGING
    status_text: str = "Ready"
    current_file: str = "None"
    next_file: str = "None"
    countdown_text: str = "--"
