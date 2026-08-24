from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.app.services.chat_service import chat_service
from backend.app.providers.evidence._result import EvidenceResult


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    status: str
    response: str
    provider: str | None = None
    agent: str | None = None
    evidence: list[EvidenceResult] = Field(default_factory=list)


@router.post(
    "",
    response_model=ChatResponse,
)
def chat(
    request: ChatRequest,
):

    result = chat_service.chat(
        prompt=request.prompt,
    )

    return ChatResponse(
        status=result.status,
        response=result.response,
        provider=result.provider,
        agent=result.agent,
        evidence=result.evidence,
    )



