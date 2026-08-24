from pathlib import Path


class DocumentLoader:
    """
    Universal document loader.

    Determines the document type and selects
    the appropriate parser.
    """

    SUPPORTED_TYPES = {
        ".pdf": "PDF Reader",
        ".doc": "DOC Reader",
        ".docx": "DOCX Reader",
        ".txt": "TXT Reader",
        ".md": "Markdown Reader",
        ".html": "HTML Reader",
        ".htm": "HTML Reader",
        ".json": "JSON Reader",
        ".csv": "CSV Reader",
        ".xlsx": "Excel Reader",
        ".xls": "Excel Reader",
    }

    def detect_type(self, file_path: str):
        extension = Path(file_path).suffix.lower()
        return self.SUPPORTED_TYPES.get(extension)

    def is_supported(self, file_path: str):
        return self.detect_type(file_path) is not None

    def load(self, file_path: str):
        document_type = self.detect_type(file_path)

        if document_type is None:
            raise ValueError(
                f"Unsupported document type: {Path(file_path).suffix}"
            )

        return {
            "file": file_path,
            "type": document_type,
            "status": "ready"
        }


document_loader = DocumentLoader()