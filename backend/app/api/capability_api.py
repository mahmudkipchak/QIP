from fastapi import APIRouter

from backend.app.intelligence.capability_snapshot import capability_snapshot

router = APIRouter(
    prefix="/capabilities",
    tags=["Capabilities"],
)


@router.get("/snapshot")
def get_capability_snapshot():
    return capability_snapshot.build()
