"""FastAPI application for Bali Visa API."""
from fastapi import FastAPI

app = FastAPI(
    title="Bali Visa API",
    description="Backend API for Bali Visa Telegram Bot",
    version="1.0.0"
)


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Bali Visa API is running",
        "status": "healthy",
        "version": "1.0.0"
    }
