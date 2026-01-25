"""
eVisa API Service - Main FastAPI Application

FastAPI service for automated visa application submission
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import sys
from contextlib import asynccontextmanager

from api.routes import router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('evisa-api.log')
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup/shutdown events
    """
    # Startup
    logger.info("=" * 60)
    logger.info("eVisa API Service Starting")
    logger.info("=" * 60)
    logger.info("Initializing services...")

    # Check Playwright installation
    try:
        from playwright.async_api import async_playwright
        logger.info("✓ Playwright is available")
    except ImportError:
        logger.error("✗ Playwright not installed")
        logger.error("Install with: playwright install chromium")

    # Check environment variables
    import os
    if os.getenv("CAPTCHA_API_KEY"):
        logger.info("✓ CAPTCHA_API_KEY configured")
    else:
        logger.warning("✗ CAPTCHA_API_KEY not set (CAPTCHA solving will fail)")

    logger.info("=" * 60)
    logger.info("eVisa API Service Ready")
    logger.info("API Documentation: http://localhost:8000/docs")
    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("Shutting down eVisa API Service...")


# Create FastAPI app
app = FastAPI(
    title="eVisa API Service",
    description="""
    Automated visa application submission service

    Features:
    - Automated form filling with passport data
    - Automatic CAPTCHA solving (2captcha)
    - Temporary email creation (mail.tm)
    - Document upload
    - Returns payment URL and application ID

    **Endpoints:**
    - `POST /evisa/submit` - Submit visa application
    - `GET /health` - Health check with service status
    - `GET /health/ready` - Kubernetes readiness probe
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unhandled errors
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


# Include routers
app.include_router(router, tags=["eVisa"])


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "service": "eVisa API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn

    # Run with: python main.py
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
