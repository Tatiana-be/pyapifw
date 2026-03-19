# pyapifw/core/config.py
"""
Configuration System - Base Implementation
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator, model_validator
from typing import Optional, List, Dict, Any
from enum import Enum
import os


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TEST = "test"


class ServerConfig(BaseSettings):
    """Server configuration"""

    model_config = SettingsConfigDict(
        env_prefix="PYAPIFW_SERVER_",
        extra="ignore"
    )

    host: str = Field(default="0.0.0.0", description="Host to bind")
    port: int = Field(default=8000, ge=1, le=65535, description="Port number")
    debug: bool = Field(default=False, description="Debug mode")
    workers: int = Field(default=4, ge=1, le=32, description="Worker count")

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if v in [80, 443] and os.geteuid() != 0:
            raise ValueError(f"Port {v} requires root privileges")
        return v


class DatabaseConfig(BaseSettings):
    """Database configuration"""

    model_config = SettingsConfigDict(
        env_prefix="PYAPIFW_DB_",
        extra="ignore"
    )

    enabled: bool = Field(default=False, description="Enable database")
    url: Optional[str] = Field(default=None, description="Database URL")
    pool_size: int = Field(default=10, ge=1, le=100, description="Pool size")
    echo: bool = Field(default=False, description="Echo SQL queries")

    @model_validator(mode="after")
    def validate_url(self):
        # Only require URL if database is explicitly enabled
        if self.enabled and not self.url:
            raise ValueError("Database URL is required when database is enabled")
        return self


class SecurityConfig(BaseSettings):
    """Security configuration"""

    model_config = SettingsConfigDict(
        env_prefix="PYAPIFW_SECURITY_",
        extra="ignore"
    )

    jwt_secret: str = Field(default="dev-secret-key-min-32-characters", description="JWT secret")
    jwt_algorithm: str = Field(default="HS256", description="JWT algorithm")
    jwt_expire: int = Field(default=3600, ge=60, description="JWT expiry (seconds)")
    cors_origins: List[str] = Field(default=["*"], description="CORS origins")

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, v: str) -> str:
        if len(v) < 16:
            raise ValueError("JWT secret must be at least 16 characters")
        return v


class AppConfig(BaseSettings):
    """Main application configuration"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        env_prefix="PYAPIFW_",
        extra="ignore"
    )

    # Application info
    app_name: str = Field(default="PyApiFw Application", description="Application name")
    app_version: str = Field(default="0.1.0", description="Application version")
    environment: Environment = Field(default=Environment.DEVELOPMENT, description="Environment")

    # Sub-configurations
    server: ServerConfig = Field(default_factory=ServerConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)

    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PRODUCTION

    @property
    def is_development(self) -> bool:
        return self.environment == Environment.DEVELOPMENT

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.is_production and self.server.debug:
            raise ValueError("Debug mode must be disabled in production")
        return self

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> "AppConfig":
        """Load configuration from file and environment"""
        return cls()
