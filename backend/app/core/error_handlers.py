import logging
import traceback
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import time

logger = logging.getLogger(__name__)

class OMRException(Exception):
    """Base exception for OMR application"""
    def __init__(self, message: str, error_code: str = "OMR_ERROR", details: dict = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)

class ImageProcessingException(OMRException):
    """Image processing related errors"""
    pass

class TemplateValidationException(OMRException):
    """Template validation errors"""
    pass

class DatabaseException(OMRException):
    """Database operation errors"""
    pass

async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for all unhandled exceptions"""
    start_time = request.state.start_time if hasattr(request, 'state') else time.time()
    processing_time = time.time() - start_time
    
    # Log the error with context
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "processing_time": processing_time,
            "traceback": traceback.format_exc(),
            "client_ip": request.client.host if request.client else None
        }
    )
    
    # In production, don't expose internal errors
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": True,
                "code": "HTTP_ERROR",
                "message": exc.detail,
                "processing_time": processing_time
            }
        )
    
    # For OMR specific exceptions
    if isinstance(exc, OMRException):
        return JSONResponse(
            status_code=400,
            content={
                "error": True,
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "processing_time": processing_time
            }
        )
    
    # For validation errors
    if isinstance(exc, RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "error": True,
                "code": "VALIDATION_ERROR",
                "message": "Dữ liệu đầu vào không hợp lệ",
                "details": exc.errors(),
                "processing_time": processing_time
            }
        )
    
    # For database errors
    if isinstance(exc, SQLAlchemyError):
        logger.critical(f"Database error: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={
                "error": True,
                "code": "DATABASE_ERROR",
                "message": "Lỗi hệ thống cơ sở dữ liệu",
                "processing_time": processing_time
            }
        )
    
    # Generic error for security
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "code": "INTERNAL_ERROR",
            "message": "Lỗi hệ thống nội bộ",
            "processing_time": processing_time,
            "reference_id": str(hash(str(exc)))[:8]  # For support tracking
        }
    )

async def log_request_middleware(request: Request, call_next):
    """Middleware to log all requests and add timing"""
    start_time = time.time()
    request.state.start_time = start_time
    
    # Log request
    logger.info(
        f"Request started: {request.method} {request.url.path}",
        extra={
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent")
        }
    )
    
    try:
        response = await call_next(request)
        processing_time = time.time() - start_time
        
        # Log response
        logger.info(
            f"Request completed: {request.method} {request.url.path} - Status: {response.status_code}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "processing_time": processing_time
            }
        )
        
        # Add processing time to response headers
        response.headers["X-Processing-Time"] = str(processing_time)
        return response
        
    except Exception as exc:
        processing_time = time.time() - start_time
        logger.error(
            f"Request failed: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "processing_time": processing_time,
                "error": str(exc)
            }
        )
        raise