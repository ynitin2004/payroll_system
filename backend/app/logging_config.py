"""
Structured Logging Configuration
JSON-formatted logging for production observability

Features:
- JSON output for log aggregation (CloudWatch, ELK, DataDog)
- Request ID injection
- Environment-aware formatting (JSON in prod, human-readable in dev)
- Log level configuration via environment variable
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Any, Dict

from .middleware.request_id import get_request_id


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for structured logging.
    
    Output format:
    {
        "timestamp": "2024-01-01T12:00:00.000Z",
        "level": "INFO",
        "logger": "app.services.calculator",
        "message": "Payroll calculated",
        "request_id": "uuid-here",
        "service": "simplify_payroll",
        "extra": {...}
    }
    """
    
    def __init__(self, service_name: str = "simplify_payroll"):
        super().__init__()
        self.service_name = service_name
    
    def format(self, record: logging.LogRecord) -> str:
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "service": self.service_name,
        }
        
        # Add request ID if available
        request_id = get_request_id()
        if request_id:
            log_data["request_id"] = request_id
        
        # Add location info for errors
        if record.levelno >= logging.WARNING:
            log_data["location"] = {
                "file": record.filename,
                "line": record.lineno,
                "function": record.funcName
            }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add extra fields from record
        extra_fields = {
            k: v for k, v in record.__dict__.items()
            if k not in {
                'name', 'msg', 'args', 'created', 'filename', 'funcName',
                'levelname', 'levelno', 'lineno', 'module', 'msecs',
                'pathname', 'process', 'processName', 'relativeCreated',
                'stack_info', 'exc_info', 'exc_text', 'thread', 'threadName',
                'taskName', 'message'
            } and not k.startswith('_')
        }
        if extra_fields:
            log_data["extra"] = extra_fields
        
        return json.dumps(log_data, default=str)


class DevelopmentFormatter(logging.Formatter):
    """
    Human-readable formatter for development.
    
    Output format:
    2024-01-01 12:00:00 | INFO | [request-id] logger.name | Message here
    """
    
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
        'RESET': '\033[0m'       # Reset
    }
    
    def __init__(self, use_colors: bool = True):
        super().__init__()
        self.use_colors = use_colors and sys.stdout.isatty()
    
    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S')
        level = record.levelname
        
        # Add color if available
        if self.use_colors:
            color = self.COLORS.get(level, '')
            reset = self.COLORS['RESET']
            level = f"{color}{level:8}{reset}"
        else:
            level = f"{level:8}"
        
        # Get request ID
        request_id = get_request_id()
        request_id_str = f"[{request_id[:8]}] " if request_id else ""
        
        # Format message
        message = record.getMessage()
        
        # Base log line
        log_line = f"{timestamp} | {level} | {request_id_str}{record.name} | {message}"
        
        # Add exception if present
        if record.exc_info:
            log_line += f"\n{self.formatException(record.exc_info)}"
        
        return log_line


def setup_logging(
    level: str = None,
    json_output: bool = None,
    service_name: str = "simplify_payroll"
) -> None:
    """
    Configure application logging.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR). Defaults to LOG_LEVEL env var or INFO.
        json_output: Use JSON format. Defaults to True in production, False in development.
        service_name: Service name for log entries.
    """
    # Determine log level
    if level is None:
        level = os.getenv("LOG_LEVEL", "INFO").upper()
    
    # Determine output format
    if json_output is None:
        environment = os.getenv("ENVIRONMENT", "development").lower()
        json_output = environment == "production"
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level, logging.INFO))
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # Create handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, level, logging.INFO))
    
    # Set formatter based on environment
    if json_output:
        handler.setFormatter(JSONFormatter(service_name))
    else:
        handler.setFormatter(DevelopmentFormatter())
    
    root_logger.addHandler(handler)
    
    # Reduce noise from third-party libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)
    
    # Log startup info
    logger = logging.getLogger(__name__)
    logger.info(
        f"Logging configured | level={level} | format={'json' if json_output else 'development'}"
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the given name.
    
    Usage:
        from app.logging_config import get_logger
        logger = get_logger(__name__)
        logger.info("Message", extra={"user_id": "123"})
    """
    return logging.getLogger(name)
