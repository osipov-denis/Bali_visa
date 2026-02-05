"""FastAPI application for Bali Visa API."""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.api.routes import users, ocr, auth, visa

app = FastAPI(
    title="Bali Visa API",
    description="Backend API for Bali Visa Telegram Bot",
    version="1.0.0"
)

# Security
security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token from Authorization header."""
    token = credentials.credentials
    username = auth.verify_token(token)
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return username

app.include_router(auth.router)
app.include_router(ocr.router)
# Protect users and visa routers with JWT
app.include_router(users.router, dependencies=[Depends(verify_token)])
app.include_router(visa.router, dependencies=[Depends(verify_token)])


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Bali Visa API is running",
        "status": "healthy",
        "version": "1.0.0"
    }
