from backend.app.knowledge.embedding import embedding_engine
from backend.app.knowledge.vector_store import vector_store


class SemanticSearch:
    """
    Performs semantic search over the vector store.
    """

    def search(self, query: str, top_k: int = 5):
        vector = embedding_engine.encode(query)

        return vector_store.search(
            vector,
            top_k=top_k,
        )


semantic_search = SemanticSearch()