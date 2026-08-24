from enum import Enum


class RequestType(str, Enum):
    CHAT = "chat"
    KNOWLEDGE = "knowledge"
    CODE = "code"
    IMAGE = "image"
    SEARCH = "search"
    REASONING = "reasoning"


class RequestAnalyzer:

    def analyze(self, prompt: str) -> RequestType:
        text = prompt.lower()

        if any(x in text for x in [
            "pdf",
            "doc",
            "document",
            "knowledge",
            "library",
            "file",
        ]):
            return RequestType.KNOWLEDGE

        if any(x in text for x in [
            "python",
            "code",
            "program",
            "bug",
            "debug",
        ]):
            return RequestType.CODE

        if any(x in text for x in [
            "image",
            "draw",
            "photo",
            "picture",
        ]):
            return RequestType.IMAGE

        if any(x in text for x in [
            "search",
            "google",
            "internet",
            "web",
        ]):
            return RequestType.SEARCH

        if any(x in text for x in [
            "analyze",
            "reason",
            "think",
            "logic",
        ]):
            return RequestType.REASONING

        return RequestType.CHAT


request_analyzer = RequestAnalyzer()