class TXTReader:
    """
    Reads plain text files.
    """

    def read(self, file_path: str):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
            text = file.read()

        return {
            "file": file_path,
            "characters": len(text),
            "text": text,
        }


txt_reader = TXTReader()