from fastapi import FastAPI

from docflow_api.routes.chat import router as chat_router
from docflow_api.routes.conversations import router as conversations_router
from docflow_api.routes.documents import router as documents_router
from docflow_api.routes.health import router as health_router

app = FastAPI(
    title="DocFlow AI API",
    summary="Document parsing, indexing, and knowledge assistant API.",
    version="0.1.0",
)
app.include_router(chat_router, prefix="/api")
app.include_router(conversations_router, prefix="/api")
app.include_router(documents_router, prefix="/api")
app.include_router(health_router, prefix="/api")


@app.get("/")
def root() -> dict[str, str]:
    return {"name": "DocFlow AI", "docs": "/docs"}
