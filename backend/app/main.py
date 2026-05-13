from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers.auth import router as auth_router
from app.routers.bookings import router as bookings_router
from app.routers.catalog import router as catalog_router
from app.routers.hotels import router as hotels_router
from app.routers.restaurant import router as restaurant_router
from app.routers.spa import router as spa_router


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0")

    origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(hotels_router, prefix="/api")
    app.include_router(catalog_router, prefix="/api")
    app.include_router(auth_router, prefix="/api")
    app.include_router(bookings_router, prefix="/api")
    app.include_router(restaurant_router, prefix="/api")
    app.include_router(spa_router, prefix="/api")

    return app


app = create_app()
