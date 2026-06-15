from fastapi import APIRouter

from docflow_api.config import Settings, get_settings

router = APIRouter(tags=["system"])


@router.get("/health")
def health(settings: Settings = get_settings()) -> dict[str, str]:
    return {
        "service": "docflow-api",
        "status": "ok",
        "environment": settings.env,
    }

