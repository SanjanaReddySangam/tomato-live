from fastapi import FastAPI

from app.config import settings

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Intelligent food-delivery dispatch and real-time tracking platform.",
)


@app.get("/health", tags=["operations"])
async def health_check() -> dict[str, str]:
    """Return a lightweight process health response."""
    return {"status": "ok", "service": "tomato-live"}


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {"message": "Tomato Live API", "docs": "/docs"}
