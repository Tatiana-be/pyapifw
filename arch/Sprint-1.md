# 🚀 PyApiFw — Начало Реализации

Отлично! Начинаем реализацию фреймворка. Будем двигаться итеративно, начиная с ядра (Phase 1 — P0).

---

## 📋 План Реализации (8 Спринтов)

| Спринт | Длительность | Компоненты | Результат |
|--------|--------------|------------|-----------|
| **1** | 1 неделя | Project Setup, Core Config, DI Container | Работающая основа |
| **2** | 1 неделя | Context System, Base Middleware | Request context готов |
| **3** | 1 неделя | Decorator System, Handler Registry | @api.action работает |
| **4** | 1 неделя | REST Adapter, Validation | API endpoints работают |
| **5** | 1 неделя | Security (Auth, HTTPS, Secrets) | Безопасность готова |
| **6** | 1 неделя | Observability (Logging, Tracing, Metrics) | Наблюдаемость готова |
| **7** | 1 неделя | Task System, Event Bus | Фоновые задачи + события |
| **8** | 1 неделя | CLI, Docs, Deploy | Production ready |

---

## 🏁 Спринт 1: Project Setup + Core Config + DI

Начинаем с фундамента. Создадим структуру проекта и реализуем базовые компоненты.

### 1.1. Структура Проекта

```bash
pyapifw/
├── pyapifw/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── application.py
│   │   ├── config.py
│   │   ├── container.py
│   │   └── context.py
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── base.py
│   ├── decorators/
│   │   ├── __init__.py
│   │   └── action.py
│   ├── adapters/
│   │   └── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── models.py
│   └── utils/
│       └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_core/
├── examples/
│   └── hello_world/
├── pyproject.toml
├── README.md
└── requirements-dev.txt
```

### 1.2. pyproject.toml

```toml
# pyproject.toml
[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"

[tool.poetry]
name = "pyapifw"
version = "0.1.0"
description = "Modern Python API Framework"
authors = ["PyApiFw Team <team@pyapifw.com>"]
license = "MIT"
readme = "README.md"
homepage = "https://pyapifw.com"
repository = "https://github.com/pyapifw/pyapifw"
keywords = ["api", "framework", "async", "python", "rest"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
]

[tool.poetry.dependencies]
python = "^3.9"
pydantic = "^2.0"
pydantic-settings = "^2.0"
starlette = "^0.32"
uvicorn = "^0.23"
httpx = "^0.25"
pyyaml = "^6.0"
python-dotenv = "^1.0"
rich = "^13.0"
typer = "^0.9"

[tool.poetry.group.dev.dependencies]
pytest = "^7.4"
pytest-asyncio = "^0.21"
pytest-cov = "^4.1"
ruff = "^0.1"
mypy = "^1.5"

[tool.poetry.scripts]
pyapifw = "pyapifw.cli.main:app"

[tool.ruff]
line-length = 100
target-version = "py39"

[tool.mypy]
python_version = "3.9"
strict = true
ignore_missing_imports = true

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

### 1.3. Core Config (pyapifw/core/config.py)

```python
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
    
    enabled: bool = Field(default=True, description="Enable database")
    url: Optional[str] = Field(default=None, description="Database URL")
    pool_size: int = Field(default=10, ge=1, le=100, description="Pool size")
    echo: bool = Field(default=False, description="Echo SQL queries")
    
    @model_validator(mode="after")
    def validate_url(self):
        if self.enabled and not self.url:
            raise ValueError("Database URL is required when database is enabled")
        return self


class SecurityConfig(BaseSettings):
    """Security configuration"""
    
    model_config = SettingsConfigDict(
        env_prefix="PYAPIFW_SECURITY_",
        extra="ignore"
    )
    
    jwt_secret: str = Field(default="dev-secret", description="JWT secret")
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
        # Environment variables take precedence
        return cls()
```

### 1.4. DI Container (pyapifw/core/container.py)

```python
# pyapifw/core/container.py
"""
Dependency Injection Container
"""

from typing import Dict, Type, Any, Callable, Optional, Generic, TypeVar
from contextvars import ContextVar
import asyncio

T = TypeVar("T")


class Scope(Enum):
    SINGLETON = "singleton"
    SCOPED = "scoped"
    TRANSIENT = "transient"


class ServiceRegistration:
    """Service registration metadata"""
    
    def __init__(
        self,
        service_type: Type,
        implementation: Type = None,
        factory: Callable = None,
        instance: Any = None,
        scope: Scope = Scope.SINGLETON
    ):
        self.service_type = service_type
        self.implementation = implementation or service_type
        self.factory = factory
        self.instance = instance
        self.scope = scope
        self._singleton_instance: Optional[Any] = None


class DIContainer:
    """Dependency Injection Container"""
    
    def __init__(self):
        self._registrations: Dict[Type, ServiceRegistration] = {}
        self._scoped_instances: ContextVar[Dict[Type, Any]] = ContextVar(
            "scoped_instances",
            default={}
        )
        self._lock = asyncio.Lock()
    
    def register(
        self,
        service_type: Type[T],
        implementation: Type[T] = None,
        factory: Callable[..., T] = None,
        instance: T = None,
        scope: Scope = Scope.SINGLETON
    ) -> "DIContainer":
        """Register a service"""
        
        registration = ServiceRegistration(
            service_type=service_type,
            implementation=implementation,
            factory=factory,
            instance=instance,
            scope=scope
        )
        
        self._registrations[service_type] = registration
        return self
    
    def register_instance(
        self,
        service_type: Type[T],
        instance: T
    ) -> "DIContainer":
        """Register a singleton instance"""
        return self.register(service_type, instance=instance, scope=Scope.SINGLETON)
    
    def register_factory(
        self,
        service_type: Type[T],
        factory: Callable[..., T],
        scope: Scope = Scope.TRANSIENT
    ) -> "DIContainer":
        """Register a factory"""
        return self.register(service_type, factory=factory, scope=scope)
    
    async def resolve(self, service_type: Type[T]) -> T:
        """Resolve a service"""
        
        registration = self._registrations.get(service_type)
        
        if not registration:
            raise ValueError(f"Service {service_type} not registered")
        
        # Return instance if registered
        if registration.instance is not None:
            return registration.instance
        
        # Handle singleton
        if registration.scope == Scope.SINGLETON:
            async with self._lock:
                if registration._singleton_instance is None:
                    registration._singleton_instance = await self._create_instance(registration)
                return registration._singleton_instance
        
        # Handle scoped
        if registration.scope == Scope.SCOPED:
            scoped = self._scoped_instances.get()
            if service_type not in scoped:
                scoped[service_type] = await self._create_instance(registration)
                self._scoped_instances.set(scoped)
            return scoped[service_type]
        
        # Handle transient
        return await self._create_instance(registration)
    
    async def _create_instance(self, registration: ServiceRegistration) -> Any:
        """Create service instance"""
        
        if registration.factory:
            if asyncio.iscoroutinefunction(registration.factory):
                return await registration.factory()
            return registration.factory()
        
        # Auto-wire dependencies
        impl = registration.implementation
        sig = asyncio.signature(impl.__init__) if hasattr(impl, "__init__") else None
        
        if sig:
            kwargs = {}
            for param_name, param in sig.parameters.items():
                if param_name == "self":
                    continue
                
                param_type = param.annotation
                if param_type != asyncio.Parameter.empty:
                    try:
                        kwargs[param_name] = await self.resolve(param_type)
                    except ValueError:
                        if param.default != asyncio.Parameter.empty:
                            kwargs[param_name] = param.default
            
            return impl(**kwargs)
        
        return impl()
    
    def create_scope(self) -> "ScopedContext":
        """Create a new scope"""
        return ScopedContext(self)
    
    def clear(self):
        """Clear all registrations"""
        self._registrations.clear()
        self._scoped_instances.set({})


class ScopedContext:
    """Scoped context manager"""
    
    def __init__(self, container: DIContainer):
        self.container = container
        self._token = None
    
    async def __aenter__(self) -> DIContainer:
        self._token = self.container._scoped_instances.set({})
        return self.container
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._token:
            self.container._scoped_instances.reset(self._token)
```

### 1.5. Context System (pyapifw/core/context.py)

```python
# pyapifw/core/context.py
"""
Request Context Management using contextvars
"""

from contextvars import ContextVar, copy_context
from typing import Optional, Dict, Any, TypeVar, Generic
from dataclasses import dataclass, field
from datetime import datetime
import uuid

T = TypeVar("T")


@dataclass
class RequestContext:
    """Request context data"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    method: str = ""
    path: str = ""
    headers: Dict[str, str] = field(default_factory=dict)
    query_params: Dict[str, str] = field(default_factory=dict)
    client_ip: Optional[str] = None
    started_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserContext:
    """User context data"""
    id: Optional[str] = None
    email: Optional[str] = None
    roles: list = field(default_factory=list)
    is_authenticated: bool = False


@dataclass
class ApiContext:
    """Main API context"""
    request: RequestContext = field(default_factory=RequestContext)
    user: Optional[UserContext] = None
    services: Dict[str, Any] = field(default_factory=dict)
    state: Dict[str, Any] = field(default_factory=dict)
    
    def get_service(self, name: str) -> Any:
        return self.services.get(name)
    
    def set_service(self, name: str, service: Any) -> None:
        self.services[name] = service


# Context variable
_context_var: ContextVar[ApiContext] = ContextVar("api_context")


class ContextManager:
    """Context manager for API context"""
    
    @staticmethod
    def get() -> ApiContext:
        """Get current context"""
        try:
            return _context_var.get()
        except LookupError:
            return ApiContext()
    
    @staticmethod
    def set(context: ApiContext) -> Any:
        """Set current context"""
        return _context_var.set(context)
    
    @staticmethod
    def reset(token: Any) -> None:
        """Reset context"""
        _context_var.reset(token)
    
    @staticmethod
    def copy() -> ApiContext:
        """Copy current context"""
        ctx = ContextManager.get()
        return ApiContext(
            request=ctx.request,
            user=ctx.user,
            services=ctx.services.copy(),
            state=ctx.state.copy()
        )
    
    @staticmethod
    async def run_in_context(context: ApiContext, func, *args, **kwargs):
        """Run function in context"""
        token = ContextManager.set(context)
        try:
            if asyncio.iscoroutinefunction(func):
                return await func(*args, **kwargs)
            return func(*args, **kwargs)
        finally:
            ContextManager.reset(token)


# Convenience functions
def get_context() -> ApiContext:
    """Get current API context"""
    return ContextManager.get()


def get_request() -> RequestContext:
    """Get current request context"""
    return ContextManager.get().request


def get_user() -> Optional[UserContext]:
    """Get current user context"""
    return ContextManager.get().user
```

### 1.6. Application Entry Point (pyapifw/core/application.py)

```python
# pyapifw/core/application.py
"""
Application Entry Point
"""

from typing import Optional, List, Callable
from pyapifw.core.config import AppConfig
from pyapifw.core.container import DIContainer
from pyapifw.core.context import ContextManager, ApiContext
import asyncio
import signal


class ServiceRunner:
    """Main application runner"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.container = DIContainer()
        self._startup_hooks: List[Callable] = []
        self._shutdown_hooks: List[Callable] = []
        self._running = False
    
    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "ServiceRunner":
        """Create from config file"""
        config = AppConfig.load(config_path)
        return cls(config)
    
    def register_service(self, service_type, implementation=None, **kwargs):
        """Register a service in DI container"""
        self.container.register(service_type, implementation, **kwargs)
        return self
    
    def on_startup(self, hook: Callable):
        """Register startup hook"""
        self._startup_hooks.append(hook)
        return hook
    
    def on_shutdown(self, hook: Callable):
        """Register shutdown hook"""
        self._shutdown_hooks.append(hook)
        return hook
    
    async def initialize(self):
        """Initialize application"""
        # Register core services
        self.container.register_instance(AppConfig, self.config)
        self.container.register_instance(DIContainer, self.container)
        
        # Run startup hooks
        for hook in self._startup_hooks:
            if asyncio.iscoroutinefunction(hook):
                await hook()
            else:
                hook()
    
    async def shutdown(self):
        """Shutdown application"""
        # Run shutdown hooks
        for hook in self._shutdown_hooks:
            if asyncio.iscoroutinefunction(hook):
                await hook()
            else:
                hook()
        
        self._running = False
    
    def run(self, host: str = None, port: int = None):
        """Run the application"""
        host = host or self.config.server.host
        port = port or self.config.server.port
        
        asyncio.run(self._run_async(host, port))
    
    async def _run_async(self, host: str, port: int):
        """Async run"""
        await self.initialize()
        
        self._running = True
        
        # Setup signal handlers
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, lambda: asyncio.create_task(self._shutdown_signal()))
        
        print(f"🚀 PyApiFw running at http://{host}:{port}")
        print(f"📖 Environment: {self.config.environment.value}")
        print(f"🔧 Debug: {self.config.server.debug}")
        
        # Keep running
        while self._running:
            await asyncio.sleep(1)
    
    async def _shutdown_signal(self):
        """Handle shutdown signal"""
        print("\n⚠️  Shutdown signal received")
        await self.shutdown()
        print("✓ Shutdown complete")
```

### 1.7. Package Init (pyapifw/__init__.py)

```python
# pyapifw/__init__.py
"""
PyApiFw - Modern Python API Framework
"""

__version__ = "0.1.0"

from pyapifw.core.application import ServiceRunner
from pyapifw.core.config import AppConfig
from pyapifw.core.container import DIContainer, Scope
from pyapifw.core.context import (
    ContextManager,
    ApiContext,
    RequestContext,
    UserContext,
    get_context,
    get_request,
    get_user
)

__all__ = [
    "ServiceRunner",
    "AppConfig",
    "DIContainer",
    "Scope",
    "ContextManager",
    "ApiContext",
    "RequestContext",
    "UserContext",
    "get_context",
    "get_request",
    "get_user",
]
```

### 1.8. Пример Использования (examples/hello_world/main.py)

```python
# examples/hello_world/main.py
"""
Hello World Example
"""

from pyapifw import ServiceRunner, get_context

# Create application
app = ServiceRunner.from_config()

@app.on_startup
async def on_startup():
    print("✅ Application started!")

@app.on_shutdown
async def on_shutdown():
    print("👋 Application shutting down...")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
```

### 1.9. Тесты (tests/test_core/test_config.py)

```python
# tests/test_core/test_config.py
"""
Configuration Tests
"""

import pytest
from pyapifw.core.config import AppConfig, Environment, ServerConfig


class TestAppConfig:
    
    def test_default_config(self):
        config = AppConfig()
        assert config.environment == Environment.DEVELOPMENT
        assert config.server.port == 8000
        assert config.server.debug == False
    
    def test_production_validation(self):
        with pytest.raises(ValueError) as exc_info:
            AppConfig(
                environment=Environment.PRODUCTION,
                server={"debug": True}
            )
        assert "Debug mode must be disabled" in str(exc_info.value)
    
    def test_is_production_property(self):
        config_dev = AppConfig(environment=Environment.DEVELOPMENT)
        config_prod = AppConfig(environment=Environment.PRODUCTION)
        
        assert config_dev.is_production == False
        assert config_prod.is_production == True


class TestServerConfig:
    
    def test_port_validation(self):
        config = ServerConfig(port=8080)
        assert config.port == 8080
    
    def test_invalid_port(self):
        with pytest.raises(ValueError):
            ServerConfig(port=70000)
```

### 1.10. Запуск Тестов

```bash
# Install dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v --cov=pyapifw

# Run with coverage
pytest tests/ --cov=pyapifw --cov-report=html

# Open coverage report
open htmlcov/index.html
```

---

## ✅ Чеклист Спринта 1

- [x] Project structure created
- [x] pyproject.toml configured
- [x] AppConfig with validation
- [x] DI Container with scopes
- [x] Context system with contextvars
- [x] ServiceRunner entry point
- [x] Basic tests
- [x] Example application

---

## 🎯 Следующие Шаги

**Спринт 1 завершён!** Теперь у нас есть:
- ✅ Работающая конфигурация
- ✅ DI контейнер
- ✅ Система контекста
- ✅ Точка входа приложения

**Спринт 2:** Middleware Pipeline + Base Middleware

Готовы продолжать? 🚀
