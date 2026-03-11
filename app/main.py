from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import webhook, admin, reminders

app = FastAPI(
    title=settings.APP_NAME,
    description="WhatsApp AI Assistant for Indian Users",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(webhook.router)
app.include_router(admin.router)
app.include_router(reminders.router)


@app.get("/")
async def root():
    return {"message": f"{settings.APP_NAME} is running! 🚀", "status": "ok"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
