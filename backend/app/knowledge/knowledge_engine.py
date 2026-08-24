from backend.app.knowledge.document_loader import document_loader

from backend.app.knowledge.pdf_reader import pdf_reader
from backend.app.knowledge.docx_reader import docx_reader
from backend.app.knowledge.txt_reader import txt_reader
from backend.app.knowledge.html_reader import html_reader
from backend.app.knowledge.xlsx_reader import xlsx_reader


class KnowledgeEngine:
    """
    Central knowledge engine.
    Automatically selects the correct reader.
    """

    READERS = {
        "PDF Reader": pdf_reader,
        "DOCX Reader": docx_reader,
        "TXT Reader": txt_reader,
        "HTML Reader": html_reader,
        "Excel Reader": xlsx_reader,
    }

    def load(self, file_path: str):
        if not document_loader.is_supported(file_path):
            raise ValueError("Unsupported document.")

        reader_name = document_loader.detect_type(file_path)

        reader = self.READERS.get(reader_name)

        if reader is None:
            raise ValueError(f"No reader registered for {reader_name}")

        return reader.read(file_path)


knowledge_engine = KnowledgeEngine()