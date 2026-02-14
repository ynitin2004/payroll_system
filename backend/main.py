"""
Simplify Payroll - Main FastAPI Application
Indian Payroll System with Labour Code 2025 Compliance

Features:
- Production-grade middleware (security headers, rate limiting, request tracking)
- Structured logging for observability
- Health and readiness endpoints for Kubernetes
- Environment-aware configuration
"""

import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Import configuration and logging
from app.config import get_settings, validate_startup_config
from app.logging_config import setup_logging, get_logger

# Get settings
settings = get_settings()

# Setup structured logging
setup_logging(
    level=settings.log_level,
    json_output=settings.use_json_logging,
    service_name=settings.app_name
)

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("🚀 Starting Simplify Payroll Backend...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Validate production configuration
    try:
        validate_startup_config()
        logger.info("✅ Configuration validated")
    except ValueError as e:
        logger.error(f"❌ Configuration error: {e}")
        if settings.is_production:
            raise
    
    # Verify database connection
    try:
        from app.database import check_database_connection
        db_status = await check_database_connection()
        if db_status.get('connected'):
            logger.info(f"✅ Database connected: {db_status.get('company_name')}")
        else:
            logger.warning(f"⚠️ Database connection issue: {db_status.get('message')}")
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
    
    logger.info("✅ Simplify Payroll Backend started successfully!")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Simplify Payroll Backend...")
    logger.info("👋 Cleanup complete. Goodbye!")


# Create FastAPI application
app = FastAPI(
    title="Simplify Payroll API",
    description="""
    ## Indian Payroll Processing System
    
    Complete payroll solution with Labour Code 2025 compliance.
    
    ### Features:
    - **PF Calculation**: Employee & Employer contributions with ceiling
    - **ESI Calculation**: Applicable for gross ≤ ₹21,000
    - **Professional Tax**: State-wise calculation
    - **TDS/Income Tax**: Old & New regime support
    - **Gratuity Provision**: Monthly accrual calculation
    - **Payslip Generation**: PDF export with detailed breakdown
    - **Bank File Export**: NEFT, HDFC, Generic formats
    - **Statutory Reports**: PF ECR, ESI Return, PT Return
    
    ### Statutory Compliance:
    - PF: 12% Employee + 12% Employer (ceiling ₹15,000)
    - ESI: 0.75% Employee + 3.25% Employer (ceiling ₹21,000)
    - Professional Tax: State-wise slabs
    - TDS: Old/New regime with section 87A rebate
    """,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs" if settings.is_development else "/docs",
    redoc_url="/redoc"
)

# ============================================================================
# MIDDLEWARE SETUP (Order matters - first added = outermost)
# ============================================================================

from app.middleware import (
    RequestIDMiddleware,
    SecurityHeadersMiddleware,
    TimingMiddleware,
    RateLimitMiddleware
)

# 1. Request ID (outermost - adds ID for all subsequent middleware)
app.add_middleware(RequestIDMiddleware)

# 2. Timing (tracks total request time)
app.add_middleware(TimingMiddleware, slow_request_threshold_ms=2000.0)

# 3. Security Headers
if settings.enable_security_headers:
    app.add_middleware(
        SecurityHeadersMiddleware,
        enable_hsts=settings.enable_hsts,
        csp_enabled=True
    )

# 4. Rate Limiting
if settings.enable_rate_limiting:
    app.add_middleware(
        RateLimitMiddleware,
        default_limit=settings.rate_limit_requests,
        bulk_limit=10,
        auth_limit=20,
        enabled=True
    )

# 5. CORS (innermost for preflight handling)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "X-Request-ID", "X-Process-Time"],
)


# ============================================================================
# ROOT ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "Indian Payroll Processing System with Labour Code 2025 Compliance",
        "environment": settings.environment,
        "documentation": "/docs",
        "health": "/health",
        "readiness": "/readiness",
        "features": [
            "PF Calculation",
            "ESI Calculation", 
            "Professional Tax",
            "TDS (Old & New Regime)",
            "Gratuity Provision",
            "Payslip Generation",
            "Bank File Export",
            "Statutory Reports"
        ]
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for load balancers and monitoring.
    Returns 200 if the service is running (even if dependencies are down).
    """
    return {
        "status": "healthy",
        "service": "simplify_payroll",
        "version": settings.app_version,
        "environment": settings.environment
    }


@app.get("/readiness")
async def readiness_check():
    """
    Readiness check endpoint for Kubernetes.
    Returns 200 only if all dependencies are available.
    Returns 503 if any critical dependency is unavailable.
    """
    from app.database import check_database_connection
    
    db_status = await check_database_connection()
    
    is_ready = db_status.get('connected', False)
    
    response_data = {
        "ready": is_ready,
        "service": "simplify_payroll",
        "version": settings.app_version,
        "checks": {
            "database": {
                "status": "up" if db_status.get('connected') else "down",
                "company": db_status.get('company_name', 'Not configured'),
                "message": db_status.get('message')
            }
        }
    }
    
    if not is_ready:
        return JSONResponse(status_code=503, content=response_data)
    
    return response_data


@app.get("/api/status")
async def api_status():
    """API status with detailed information"""
    from app.database import check_database_connection
    from app.middleware.request_id import get_request_id
    
    db_status = await check_database_connection()
    
    return {
        "api": "operational",
        "request_id": get_request_id(),
        "database": "connected" if db_status.get('connected') else "disconnected",
        "company": db_status.get('company_name', 'Not configured'),
        "environment": settings.environment,
        "features": {
            "rate_limiting": settings.enable_rate_limiting,
            "security_headers": settings.enable_security_headers,
            "bulk_upload": settings.enable_bulk_upload,
            "email_payslips": settings.enable_email_payslips
        },
        "endpoints": {
            "india_payroll": "/api/india-payroll",
            "bulk_payroll": "/api/bulk-payroll",
            "documentation": "/docs"
        },
        "statutory_rates": {
            "pf_employee": "12%",
            "pf_employer": "12%",
            "pf_ceiling": "₹15,000",
            "esi_employee": "0.75%",
            "esi_employer": "3.25%",
            "esi_ceiling": "₹21,000",
            "gratuity": "4.81%"
        }
    }


# ============================================================================
# INCLUDE ROUTERS
# ============================================================================

from app.routes.india_payroll_routes import router as india_payroll_router
from app.routes.bulk_payroll_routes import router as bulk_payroll_router

app.include_router(india_payroll_router)
app.include_router(bulk_payroll_router)


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    from app.middleware.request_id import get_request_id
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code,
            "request_id": get_request_id()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    from app.middleware.request_id import get_request_id
    
    request_id = get_request_id()
    logger.error(f"Unhandled exception | request_id={request_id} | error={exc}")
    
    # Don't expose internal errors in production
    error_detail = str(exc) if settings.is_development else "An unexpected error occurred"
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "detail": error_detail,
            "request_id": request_id
        }
    )


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {settings.host}:{settings.port}")
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
        access_log=settings.is_development
    )
