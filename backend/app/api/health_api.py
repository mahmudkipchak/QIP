from fastapi import APIRouter

from backend.app.core.config import settings
from backend.app.core.kernel import kernel

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("")
def health():

    return {
        "status": "ok",
        "project": settings.APP_NAME,
        "version": settings.VERSION,
        "kernel": kernel.info(),
    }