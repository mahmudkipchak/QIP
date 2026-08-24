from backend.app.knowledge.embedding import embedding_engine
from backend.app.knowledge.search import semantic_search
from backend.app.knowledge.vector_store import vector_store


def test_vector_store_not_empty():

    assert vector_store.count() > 0


def test_embedding_dimension():

    vector = embedding_engine.encode(
        "What is QIP?"
    )

    assert len(vector) == 384


def test_semantic_search():

    results = semantic_search.search(
        "What is QIP?",
        top_k=3,
    )

    assert len(results) > 0


def test_search_metadata():

    results = semantic_search.search(
        "Conversation Memory",
        top_k=1,
    )

    assert len(results) == 1

    metadata = results[0]["metadata"]

    assert "text" in metadata
    assert "filename" in metadata


def test_search_distance():

    results = semantic_search.search(
        "Knowledge Engine",
        top_k=1,
    )

    assert len(results) == 1

    assert results[0]["distance"] >= 0