from dataclasses import dataclass


@dataclass(slots=True)
class ComparisonResult:
    """
    Pairwise comparison between two successful provider responses.

    All numeric signals are normalized to 0..1.

    lexical_similarity
        Word-level similarity between the responses.

    topic_overlap
        Estimate of how much the responses discuss
        the same subject.

    agreement
        Degree to which the responses appear compatible.

    contradiction
        Degree to which the responses appear contradictory.

    status
        High-level comparison status.
    """

    provider_a: str

    provider_b: str

    lexical_similarity: float

    topic_overlap: float

    agreement: float

    contradiction: float

    status: str
