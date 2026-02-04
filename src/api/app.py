"""FastAPI application for Bali Visa API."""
from fastapi import FastAPI
from src.api.routes import users, ocr

app = FastAPI(
    title="Bali Visa API",
    description="Backend API for Bali Visa Telegram Bot",
    version="1.0.0"
)

app.include_router(users.router)
app.include_router(ocr.router)


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Bali Visa API is running",
        "status": "healthy",
        "version": "1.0.0"
    }
