from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.core.kernel import kernel
from backend.app.core.registry import registry


from backend.app.api.chat_api import router as chat_router
from backend.app.api.memory_api import router as memory_router
from backend.app.api.knowledge_api import router as knowledge_router
from backend.app.api.health_api import router as health_router
from backend.app.api.capability_api import router as capability_router


kernel.start()


app = FastAPI(
    title=settings.APP_NAME,
    description="QIP Artificial Intelligence Platform",
    version=settings.VERSION,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(chat_router)
app.include_router(memory_router)
app.include_router(knowledge_router)
app.include_router(health_router)
app.include_router(capability_router)


@app.get("/")
def home():
    return {
        "project": settings.APP_NAME,
        "version": settings.VERSION,
        "kernel": kernel.info(),
        "services": registry.list(),
        "providers": registry.list(),
        "message": "Welcome to QIP AI",
    }

