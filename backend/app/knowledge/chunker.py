class TextChunker:
    """
    Splits text into chunks.
    """

    def split(
        self,
        text: str,
        chunk_size: int = 1000,
        overlap: int = 200,
    ):
        if not text:
            return []

        chunks = []

        start = 0

        while start < len(text):
            end = start + chunk_size

            chunks.append(text[start:end])

            start += chunk_size - overlap

        return chunks


text_chunker = TextChunker()