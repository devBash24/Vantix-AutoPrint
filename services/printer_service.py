from PySide6.QtPrintSupport import QPrinterInfo


class PrinterService:
    def list_printers(self) -> list[str]:
        return [printer.printerName() for printer in QPrinterInfo.availablePrinters()]

    def default_printer(self) -> str | None:
        printer = QPrinterInfo.defaultPrinter()
        name = printer.printerName()
        return name or None

    def is_available(self, printer_name: str | None) -> bool:
        if not printer_name:
            return False
        return printer_name in self.list_printers()
