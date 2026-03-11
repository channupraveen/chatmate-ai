import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.config import settings
from app.database import database_backend, database_health, init_database
from app.routers import webhook, admin, reminders, resume

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    description="WhatsApp AI Assistant for Indian Users",
    version=settings.API_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials="*" not in settings.ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(webhook.router)
app.include_router(admin.router)
app.include_router(reminders.router)
app.include_router(resume.router)


@app.on_event("startup")
def startup():
    if settings.AUTO_CREATE_TABLES:
        init_database()
        logger.info("Database tables ensured at startup.")
    logger.info("Backend started with %s database backend.", database_backend())


@app.exception_handler(OperationalError)
async def handle_database_error(_request: Request, _: OperationalError):
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database is unavailable. Update DATABASE_URL or your local Postgres credentials.",
            "database_backend": database_backend(),
        },
    )


@app.get("/")
async def root():
    return {
        "message": f"{settings.APP_NAME} is running! 🚀",
        "status": "ok",
        "docs": "/docs",
        "environment": settings.ENVIRONMENT,
        "endpoints": ["/webhook", "/admin", "/reminders", "/resume"],
    }


@app.get("/health")
async def health():
    db_connected = database_health()
    return {
        "status": "healthy" if db_connected else "degraded",
        "database_backend": database_backend(),
        "database_connected": db_connected,
        "environment": settings.ENVIRONMENT,
    }
