from backend.app.knowledge.search import semantic_search


class ContextBuilder:
    """
    Builds knowledge context for LLM.
    """

    def build(
        self,
        query: str,
        top_k: int = 5,
    ) -> str:

        results = semantic_search.search(
            query,
            top_k=top_k,
        )

        if not results:
            return ""

        context = []

        for i, item in enumerate(results, start=1):

            metadata = item["metadata"]

            text = metadata.get(
                "text",
                "",
            )

            context.append(
                f"[{i}]\n{text}"
            )

        return "\n\n".join(context)


context_builder = ContextBuilder()