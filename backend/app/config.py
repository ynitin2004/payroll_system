"""
Application Configuration
Centralized configuration management using Pydantic Settings

Features:
- Environment variable validation at startup
- Type-safe configuration access
- Default values for development
- Validation of required settings for production
"""

import os
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All settings can be overridden via environment variables.
    For nested settings, use double underscore (e.g., CORS__ALLOWED_ORIGINS).
    """
    
    # =========================================================================
    # General Settings
    # =========================================================================
    app_name: str = Field(default="Simplify Payroll", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    environment: str = Field(
        default="development", 
        description="Environment (development, staging, production)"
    )
    debug: bool = Field(default=False, description="Enable debug mode")
    
    # =========================================================================
    # Server Settings
    # =========================================================================
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    
    # =========================================================================
    # Database Settings (Supabase)
    # =========================================================================
    supabase_url: Optional[str] = Field(
        default=None, 
        description="Supabase project URL"
    )
    supabase_anon_key: Optional[str] = Field(
        default=None, 
        description="Supabase anonymous key"
    )
    supabase_service_key: Optional[str] = Field(
        default=None, 
        description="Supabase service role key"
    )
    
    # =========================================================================
    # CORS Settings
    # =========================================================================
    cors_allowed_origins: str = Field(
        default="http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173",
        description="Comma-separated list of allowed CORS origins"
    )
    cors_allow_credentials: bool = Field(default=True, description="Allow credentials")
    
    # =========================================================================
    # Security Settings
    # =========================================================================
    enable_rate_limiting: bool = Field(
        default=True, 
        description="Enable rate limiting"
    )
    rate_limit_requests: int = Field(
        default=100, 
        description="Default rate limit (requests per minute)"
    )
    enable_security_headers: bool = Field(
        default=True, 
        description="Enable security headers"
    )
    enable_hsts: bool = Field(
        default=False, 
        description="Enable HSTS (only for production with HTTPS)"
    )
    
    # =========================================================================
    # Logging Settings
    # =========================================================================
    log_level: str = Field(
        default="INFO", 
        description="Log level (DEBUG, INFO, WARNING, ERROR)"
    )
    log_json: Optional[bool] = Field(
        default=None, 
        description="Use JSON logging (defaults based on environment)"
    )
    
    # =========================================================================
    # Email Settings (for payslip delivery)
    # =========================================================================
    smtp_host: Optional[str] = Field(default=None, description="SMTP server host")
    smtp_port: int = Field(default=587, description="SMTP server port")
    smtp_user: Optional[str] = Field(default=None, description="SMTP username")
    smtp_password: Optional[str] = Field(default=None, description="SMTP password")
    smtp_from_email: Optional[str] = Field(default=None, description="From email address")
    smtp_from_name: str = Field(default="Simplify Payroll", description="From name")
    
    # =========================================================================
    # Feature Flags
    # =========================================================================
    enable_bulk_upload: bool = Field(default=True, description="Enable bulk upload")
    enable_email_payslips: bool = Field(default=True, description="Enable email payslips")
    max_upload_size_mb: int = Field(default=10, description="Max upload file size in MB")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"
    
    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = {"development", "staging", "production", "test"}
        if v.lower() not in allowed:
            raise ValueError(f"Environment must be one of: {allowed}")
        return v.lower()
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in allowed:
            raise ValueError(f"Log level must be one of: {allowed}")
        return v.upper()
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list"""
        if self.environment == "development":
            # Allow all in development
            return ["*"]
        return [origin.strip() for origin in self.cors_allowed_origins.split(",")]
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == "development"
    
    @property
    def use_json_logging(self) -> bool:
        """Determine if JSON logging should be used"""
        if self.log_json is not None:
            return self.log_json
        return self.is_production
    
    def validate_production_settings(self) -> List[str]:
        """
        Validate settings required for production.
        Returns list of missing/invalid settings.
        """
        errors = []
        
        if not self.supabase_url:
            errors.append("SUPABASE_URL is required")
        if not self.supabase_service_key:
            errors.append("SUPABASE_SERVICE_KEY is required")
        if self.cors_allowed_origins == "*" or "*" in self.cors_origins_list:
            errors.append("CORS_ALLOWED_ORIGINS should not be '*' in production")
        if self.debug:
            errors.append("DEBUG should be False in production")
        
        return errors


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Usage:
        from app.config import get_settings
        settings = get_settings()
        print(settings.supabase_url)
    """
    return Settings()


def validate_startup_config() -> None:
    """
    Validate configuration at startup.
    Raises exception if production settings are invalid.
    """
    settings = get_settings()
    
    if settings.is_production:
        errors = settings.validate_production_settings()
        if errors:
            raise ValueError(
                f"Invalid production configuration:\n" + 
                "\n".join(f"  - {e}" for e in errors)
            )
