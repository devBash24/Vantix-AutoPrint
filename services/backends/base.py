from abc import ABC, abstractmethod
from pathlib import Path


class PrintBackendError(Exception):
    pass


class PrintBackend(ABC):
    @abstractmethod
    def print_document(self, file_path: Path, printer_name: str | None = None) -> None:
        raise NotImplementedError
