from dataclasses import dataclass
from math import inf


@dataclass(slots=True)
class SearchConfig:
    """
    Configuration for semantic search.
    """

    # Number of chunks returned
    top_k: int = 5

    # Maximum allowed L2 distance.
    # Disabled for now until enough documents
    # are indexed to determine a proper threshold.
    max_distance: float = inf

    # Future extensions
    rerank: bool = False
    min_results: int = 1


search_config = SearchConfig()