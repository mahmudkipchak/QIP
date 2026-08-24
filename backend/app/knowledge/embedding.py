from sentence_transformers import SentenceTransformer


class EmbeddingEngine:
    """
    Creates semantic embeddings for text.
    """

    def __init__(self):
        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    def encode(self, text: str):
        return self.model.encode(
            text,
            convert_to_numpy=True,
        ).tolist()

    def encode_many(self, texts):
        return self.model.encode(
            texts,
            convert_to_numpy=True,
        ).tolist()


embedding_engine = EmbeddingEngine()