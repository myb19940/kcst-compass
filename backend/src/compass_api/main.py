from __future__ import annotations

from fastapi import FastAPI

from compass_api.routes import me, reference


def create_app() -> FastAPI:
    app = FastAPI(title="KCST Compass API", version="0.0.1", docs_url="/api/docs", openapi_url="/api/openapi.json")

    @app.get("/api/health", tags=["ops"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(me.router)
    app.include_router(reference.router)
    return app


app = create_app()
