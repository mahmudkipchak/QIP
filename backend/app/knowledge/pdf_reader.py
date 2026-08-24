import fitz


class PDFReader:
    """
    Reads PDF documents using PyMuPDF.
    """

    def read(self, file_path: str):
        document = fitz.open(file_path)

        pages = []

        for page_number, page in enumerate(document, start=1):
            pages.append(
                {
                    "page": page_number,
                    "text": page.get_text("text")
                }
            )

        document.close()

        return {
            "file": file_path,
            "pages": len(pages),
            "content": pages,
        }


pdf_reader = PDFReader()