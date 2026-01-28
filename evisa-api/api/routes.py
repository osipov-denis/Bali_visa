"""
FastAPI routes for eVisa automation
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import logging
from datetime import datetime
import asyncio
import time

from .schemas import (
    VisaApplicationRequest,
    VisaApplicationResponse,
    HealthCheckResponse
)
from parsers.evisa_parser import EVISAParser
from services.captcha_solver import CaptchaSolver
from services.email_service import TempEmailService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/evisa/submit", response_model=VisaApplicationResponse)
async def submit_visa_application(
    request: VisaApplicationRequest,
    background_tasks: BackgroundTasks
) -> VisaApplicationResponse:
    """
    Submit visa application to eVisa portal

    This endpoint:
    1. Creates temporary email (if requested)
    2. Initializes browser automation
    3. Fills visa application form with passport data
    4. Solves CAPTCHAs automatically
    5. Uploads documents
    6. Submits application
    7. Returns payment URL

    Args:
        request: Visa application data including passport info and documents

    Returns:
        VisaApplicationResponse with payment URL and application details

    Raises:
        HTTPException: If submission fails
    """
    start_time = time.time()

    try:
        logger.info(f"Starting visa application for passport {request.passport.passport_number}")

        # Step 1: Create temporary email if requested
        temp_email = None
        temp_password = None

        if request.use_temp_email:
            logger.info("Creating temporary email...")
            email_service = TempEmailService()
            temp_email, temp_password = await email_service.create_account()
            logger.info(f"Temporary email created: {temp_email}")
        else:
            if not request.email:
                raise HTTPException(
                    status_code=400,
                    detail="Email is required when use_temp_email=False"
                )
            temp_email = request.email

        # Step 2: Initialize eVISA parser
        logger.info("Initializing eVISA parser...")
        parser = EVISAParser(
            headless=True,
            captcha_solver=CaptchaSolver()
        )

        try:
            await parser.initialize()

            # Step 3: Fill and submit application
            logger.info("Submitting application...")
            result = await parser.submit_application(
                passport_data=request.passport.dict(),
                email=temp_email,
                phone=request.phone or "",
                visa_type=request.visa_type,
                stay_duration=request.stay_duration,
                passport_photo_url=request.passport_photo_url,
                personal_photo_url=request.personal_photo_url,
                ticket_url=request.ticket_url or ""
            )

            processing_time = time.time() - start_time

            if result.get("success"):
                logger.info(f"Application submitted successfully in {processing_time:.1f}s")
                return VisaApplicationResponse(
                    success=True,
                    application_id=result.get("application_id"),
                    payment_url=result.get("payment_url"),
                    payment_amount=result.get("payment_amount"),
                    temp_email=temp_email if request.use_temp_email else None,
                    temp_email_password=temp_password if request.use_temp_email else None,
                    message=result.get("message", "Application submitted successfully"),
                    processing_time_seconds=processing_time
                )
            else:
                logger.error(f"Application failed: {result.get('error')}")
                return VisaApplicationResponse(
                    success=False,
                    message="Application submission failed",
                    error=result.get("error", "Unknown error"),
                    processing_time_seconds=processing_time
                )

        finally:
            # Cleanup browser
            await parser.cleanup()

    except Exception as e:
        logger.error(f"Error submitting visa application: {e}", exc_info=True)
        processing_time = time.time() - start_time

        return VisaApplicationResponse(
            success=False,
            message="Internal server error",
            error=str(e),
            processing_time_seconds=processing_time
        )


@router.get("/health", response_model=HealthCheckResponse)
async def health_check() -> HealthCheckResponse:
    """
    Health check endpoint

    Returns:
        Health status and service availability
    """
    services = {}
    overall_status = "healthy"

    # Check Playwright
    try:
        from playwright.async_api import async_playwright
        services["playwright"] = "ok"
    except Exception as e:
        services["playwright"] = f"error: {str(e)}"
        overall_status = "degraded"

    # Check captcha solver
    try:
        solver = CaptchaSolver()
        if solver.is_configured():
            services["captcha_solver"] = "ok"
        else:
            services["captcha_solver"] = "not_configured"
            overall_status = "degraded"
    except Exception as e:
        services["captcha_solver"] = f"error: {str(e)}"
        overall_status = "degraded"

    # Check temp email service
    try:
        email_service = TempEmailService()
        if await email_service.check_availability():
            services["temp_email"] = "ok"
        else:
            services["temp_email"] = "unavailable"
            overall_status = "degraded"
    except Exception as e:
        services["temp_email"] = f"error: {str(e)}"
        overall_status = "degraded"

    return HealthCheckResponse(
        status=overall_status,
        version="1.0.0",
        timestamp=datetime.utcnow().isoformat() + "Z",
        services=services
    )


@router.get("/health/ready")
async def readiness_check():
    """
    Readiness check for Kubernetes/Docker

    Checks if all critical dependencies are healthy:
    - Playwright (browser automation)
    - Database (PostgreSQL)
    - Redis (caching)

    Returns:
        200 if service is ready to accept requests
        503 if service is not ready
    """
    checks = {}

    try:
        # 1. Check Playwright
        from playwright.async_api import async_playwright
        checks["playwright"] = {"status": "healthy"}

        # 2. Check Database (PostgreSQL)
        try:
            import os
            import asyncpg

            db_url = os.getenv(
                "DATABASE_URL",
                "postgresql://visabot:0-97wD90-X1dXYSAQkIRcA@postgres:5432/visabot"
            )

            # Try to connect and execute simple query
            conn = await asyncpg.connect(db_url, timeout=2.0)
            await conn.fetchval("SELECT 1")
            await conn.close()

            checks["database"] = {"status": "healthy"}
        except Exception as e:
            logger.error(f"Database check failed: {e}")
            checks["database"] = {"status": "unhealthy", "error": str(e)}

        # 3. Check Redis
        try:
            import os
            import redis.asyncio as redis

            redis_url = os.getenv("REDIS_URL", "redis://@redis:6379/0")

            # Try to connect and ping
            client = await redis.from_url(redis_url, decode_responses=True)
            await client.ping()
            await client.close()

            checks["redis"] = {"status": "healthy"}
        except Exception as e:
            logger.error(f"Redis check failed: {e}")
            checks["redis"] = {"status": "unhealthy", "error": str(e)}

        # Determine overall status
        all_healthy = all(check["status"] == "healthy" for check in checks.values())

        if all_healthy:
            return JSONResponse(
                status_code=200,
                content={
                    "status": "ready",
                    "checks": checks
                }
            )
        else:
            return JSONResponse(
                status_code=503,
                content={
                    "status": "not_ready",
                    "checks": checks
                }
            )

    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "error": str(e)}
        )
