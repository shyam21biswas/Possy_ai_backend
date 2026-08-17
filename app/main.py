import sentry_sdk
from fastapi import FastAPI
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

from app.config import settings
from app.metrics import install_metrics
from app.routers import outlines, photos, sessions
from app.websocket.routes import router as websocket_router


def create_app() -> FastAPI:
    if settings.sentry_dsn:
        sentry_sdk.init(
            dsn=settings.sentry_dsn,
            environment=settings.environment,
            integrations=[FastApiIntegration(), SqlalchemyIntegration()],
            traces_sample_rate=0.1,
        )

    app = FastAPI(title=settings.app_name, debug=settings.debug)

    app.include_router(photos.router, prefix=settings.api_v1_prefix)
    app.include_router(outlines.router, prefix=settings.api_v1_prefix)
    app.include_router(sessions.router, prefix=settings.api_v1_prefix)
    app.include_router(websocket_router)

    install_metrics(app)
    return app


app = create_app()
