from fastapi import APIRouter

from backend.app.knowledge.document_loader import document_loader
from backend.app.knowledge.knowledge_engine import knowledge_engine

router = APIRouter(
    prefix="/knowledge",
    tags=["Knowledge"],
)


@router.get("/supported")
def supported_formats():
    return {
        "supported_formats": sorted(document_loader.SUPPORTED_TYPES.keys())
    }


@router.get("/detect")
def detect_document(file: str):
    return {
        "file": file,
        "supported": document_loader.is_supported(file),
        "type": document_loader.detect_type(file),
    }


@router.get("/read")
def read_document(file: str):
    return knowledge_engine.load(file)