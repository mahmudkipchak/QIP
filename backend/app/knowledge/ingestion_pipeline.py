from backend.app.knowledge.knowledge_engine import knowledge_engine
from backend.app.knowledge.metadata import metadata_extractor
from backend.app.knowledge.cleaner import text_cleaner
from backend.app.knowledge.chunker import text_chunker
from backend.app.knowledge.embedding import embedding_engine
from backend.app.knowledge.vector_store import vector_store


class IngestionPipeline:
    """
    Complete document ingestion pipeline.
    """

    def ingest(
        self,
        file_path: str,
    ):

        document = knowledge_engine.load(
            file_path
        )

        text = document.get(
            "text",
            "",
        )

        metadata = metadata_extractor.extract(
            file_path,
            text,
        )

        cleaned = text_cleaner.clean(
            text
        )

        chunks = text_chunker.split(
            cleaned
        )

        for i, chunk in enumerate(chunks):

            vector = embedding_engine.encode(
                chunk
            )

            vector_store.add(
                vector,
                {
                    **metadata,
                    "chunk": i,
                    "text": chunk,
                },
            )

        # Save FAISS index and metadata
        vector_store.save()

        return {
            "chunks": len(chunks),
            "vectors": vector_store.count(),
        }


ingestion_pipeline = IngestionPipeline()