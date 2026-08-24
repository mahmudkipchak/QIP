import pickle
from pathlib import Path

import faiss
import numpy as np

from backend.app.knowledge.search_config import search_config


class VectorStore:
    """
    Stores document embeddings and performs
    semantic search using FAISS.
    """

    INDEX_FILE = "knowledge_data/index.faiss"
    DOC_FILE = "knowledge_data/documents.pkl"

    def __init__(self, dimension: int = 384):

        self.dimension = dimension

        Path("knowledge_data").mkdir(
            exist_ok=True
        )

        if (
            Path(self.INDEX_FILE).exists()
            and Path(self.DOC_FILE).exists()
        ):

            self.index = faiss.read_index(
                self.INDEX_FILE
            )

            with open(
                self.DOC_FILE,
                "rb",
            ) as f:

                self.documents = pickle.load(f)

        else:

            self.index = faiss.IndexFlatL2(
                dimension
            )

            self.documents = []

    def add(
        self,
        vector,
        metadata,
    ):

        vector = np.array(
            [vector],
            dtype="float32",
        )

        self.index.add(vector)

        self.documents.append(metadata)

    def search(
        self,
        vector,
        top_k: int | None = None,
    ):

        if self.index.ntotal == 0:
            return []

        if top_k is None:
            top_k = search_config.top_k

        vector = np.array(
            [vector],
            dtype="float32",
        )

        distances, indexes = self.index.search(
            vector,
            top_k,
        )

        results = []

        for distance, idx in zip(
            distances[0],
            indexes[0],
        ):

            # FAISS returns -1 when there are
            # no more valid results.
            if idx == -1:
                continue

            # Threshold is currently disabled.
            # We will enable it after collecting
            # enough statistics on a larger
            # knowledge base.
            #
            # if distance > search_config.max_distance:
            #     continue

            results.append(
                {
                    "distance": float(distance),
                    "metadata": self.documents[idx],
                }
            )

        return results

    def save(self):

        faiss.write_index(
            self.index,
            self.INDEX_FILE,
        )

        with open(
            self.DOC_FILE,
            "wb",
        ) as f:

            pickle.dump(
                self.documents,
                f,
            )

    def clear(self):

        self.index = faiss.IndexFlatL2(
            self.dimension
        )

        self.documents = []

        self.save()

    def count(self):

        return self.index.ntotal


vector_store = VectorStore()