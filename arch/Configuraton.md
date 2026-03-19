# ⚙️ Детальное Проектирование: Configuration System (YAML/ENV + Secrets)

Configuration System — это **центр управления** фреймворком. Отвечает за загрузку, валидацию и безопасное хранение всех настроек приложения.

---

## 1. 📐 Архитектура Configuration System

```
┌─────────────────────────────────────────────────────────────────────────┐
│                  CONFIGURATION SYSTEM ARCHITECTURE                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Configuration Sources (Priority Order)                                 │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  1. Environment Variables (Highest Priority)                      │  │
│  │     • PYAPIFW_SERVER_PORT=8080                                    │  │
│  │     • DATABASE_URL=postgresql://...                               │  │
│  │     • Secrets from vault/secret manager                           │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  2. YAML Configuration File                                       │  │
│  │     • config.yaml                                                 │  │
│  │     • config.local.yaml (gitignored)                              │  │
│  │     • config.{environment}.yaml (prod, staging, dev)              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  3. Default Values (Lowest Priority)                              │  │
│  │     • Built-in defaults in Pydantic models                        │  │
│  │     • Framework defaults                                          │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Configuration Loader                                                   │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  YAML Parser                                                      │  │
│  │  • Load main config                                               │  │
│  │  • Load environment-specific config                               │  │
│  │  • Merge configs (deep merge)                                     │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Environment Variable Parser                                      │  │
│  │  • Load from os.environ                                           │  │
│  │  • Load from .env file                                            │  │
│  │  • Variable substitution in YAML (${VAR})                         │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Secrets Manager                                                  │  │
│  │  • AWS Secrets Manager                                            │  │
│  │  • HashiCorp Vault                                                │  │
│  │  • Azure Key Vault                                                │  │
│  │  • Local secrets file (encrypted)                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Configuration Validator (Pydantic Settings)                            │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Schema Validation                                                │  │
│  │  • Type checking                                                  │  │
│  │  • Required fields                                                │  │
│  │  • Value constraints                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Cross-Field Validation                                           │  │
│  │  • Dependent settings                                             │  │
│  │  • Conditional requirements                                       │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  AppConfig (Final Validated Configuration)                              │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Server Config                                                    │  │
│  │  Database Config                                                  │  │
│  │  Redis Config                                                     │  │
│  │  Security Config                                                  │  │
│  │  Middleware Config                                                │  │
│  │  Task System Config                                               │  │
│  │  Logging Config                                                   │  │
│  │  ...                                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 Configuration Loading Strategy

### 2.1. Priority Order (Override Chain)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  CONFIGURATION PRIORITY (Highest to Lowest)                             │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  1. Environment Variables                                               │
│     • PYAPIFW_* prefixed variables                                      │
│     • Direct variable names                                             │
│     • Highest priority (overrides everything)                           │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  2. Secrets Manager                                                     │
│     • AWS Secrets Manager                                               │
│     • HashiCorp Vault                                                   │
│     • Azure Key Vault                                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  3. Environment-Specific YAML                                           │
│     • config.production.yaml                                            │
│     • config.staging.yaml                                               │
│     • config.development.yaml                                           │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  4. Local YAML (gitignored)                                             │
│     • config.local.yaml                                                 │
│     • For developer-specific settings                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  5. Main YAML                                                           │
│     • config.yaml                                                       │
│     • Base configuration                                                │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  6. Default Values                                                      │
│     • Pydantic model defaults                                           │
│     • Framework built-in defaults                                       │
│     • Lowest priority                                                   │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2. Configuration File Discovery

```python
# ============================================
# CONFIG FILE DISCOVERY
# ============================================

CONFIG_FILE_SEARCH_ORDER = [
    # Environment-specific (highest priority after ENV vars)
    "config.{environment}.yaml",
    "config.{environment}.yml",
    
    # Local overrides (developer-specific)
    "config.local.yaml",
    "config.local.yml",
    
    # Main configuration
    "config.yaml",
    "config.yml",
    
    # Alternative locations
    "conf/config.yaml",
    "conf.yml",
    "/etc/pyapifw/config.yaml",
]

ENVIRONMENT_PRIORITY = [
    "production",
    "staging",
    "development",
    "test",
]
```

### 2.3. Variable Substitution in YAML

```yaml
# ============================================
# YAML VARIABLE SUBSTITUTION
# ============================================

# config.yaml
server:
  host: "0.0.0.0"
  port: ${SERVER_PORT:-8000}  # Default value if not set
  debug: ${DEBUG:-false}

database:
  url: ${DATABASE_URL}  # Required (no default)
  password: ${DB_PASSWORD}  # From env or secrets
  
security:
  jwt_secret: ${JWT_SECRET}  # From secrets manager
  api_key: ${API_KEY:-}  # Optional (empty if not set)

# Supported syntax:
# ${VAR}           - Required variable
# ${VAR:-default}  - Variable with default
# ${VAR:+value}    - Use value if VAR is set
# ${VAR:?error}    - Error if VAR is not set
```

---

## 3. 📦 Pydantic Settings Models

### 3.1. Base Configuration Class

```python
# ============================================
# BASE CONFIGURATION CLASS
# ============================================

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


class BaseConfig(BaseSettings):
    """Базовый класс для всех конфигураций"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        env_prefix="PYAPIFW_",
        case_sensitive=False,
        extra="forbid",  # Запрет лишних полей
        validate_default=True,
    )
    
    # Общие поля
    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        description="Окружение приложения"
    )
    
    debug: bool = Field(
        default=False,
        description="Режим отладки"
    )
    
    @field_validator("environment", mode="before")
    @classmethod
    def parse_environment(cls, v):
        if isinstance(v, str):
            return v.lower()
        return v
    
    @model_validator(mode="after")
    def validate_production_settings(self):
        """Валидация продакшн настроек"""
        if self.environment == Environment.PRODUCTION:
            if self.debug:
                raise ValueError("Debug mode must be disabled in production")
        return self
```

### 3.2. Server Configuration

```python
# ============================================
# SERVER CONFIGURATION
# ============================================

class ServerConfig(BaseConfig):
    """Конфигурация сервера"""
    
    host: str = Field(default="0.0.0.0", description="Host для binding")
    port: int = Field(default=8000, ge=1, le=65535, description="Port")
    workers: int = Field(default=4, ge=1, le=32, description="Number of workers")
    timeout: int = Field(default=30, ge=1, le=300, description="Request timeout")
    keep_alive: bool = Field(default=True, description="Keep-alive connections")
    max_connections: int = Field(default=1000, ge=1, description="Max connections")
    
    # SSL/TLS
    ssl_enabled: bool = Field(default=False, description="Enable SSL")
    ssl_cert_path: Optional[str] = Field(None, description="SSL certificate path")
    ssl_key_path: Optional[str] = Field(None, description="SSL key path")
    
    @model_validator(mode="after")
    def validate_ssl_settings(self):
        if self.ssl_enabled:
            if not self.ssl_cert_path or not self.ssl_key_path:
                raise ValueError("SSL cert and key paths required when SSL enabled")
        return self
```

### 3.3. Database Configuration

```python
# ============================================
# DATABASE CONFIGURATION
# ============================================

class DatabaseType(str, Enum):
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"
    MSSQL = "mssql"


class DatabaseConfig(BaseConfig):
    """Конфигурация базы данных"""
    
    enabled: bool = Field(default=True, description="Enable database")
    type: DatabaseType = Field(default=DatabaseType.POSTGRESQL)
    url: Optional[str] = Field(None, description="Database URL")
    
    # Connection pooling
    pool_size: int = Field(default=10, ge=1, le=100)
    max_overflow: int = Field(default=20, ge=0, le=100)
    pool_timeout: int = Field(default=30, ge=1)
    pool_recycle: int = Field(default=3600, ge=0)
    
    # Connection settings
    echo: bool = Field(default=False, description="Echo SQL queries")
    auto_migrate: bool = Field(default=False, description="Auto run migrations")
    
    # SSL
    ssl_mode: Optional[str] = Field(None, description="SSL mode")
    
    @model_validator(mode="after")
    def validate_database_url(self):
        if self.enabled and not self.url:
            raise ValueError("Database URL is required when database is enabled")
        return self
    
    @property
    def connection_string(self) -> str:
        """Get formatted connection string"""
        if self.url:
            return self.url
        return None
```

### 3.4. Redis Configuration

```python
# ============================================
# REDIS CONFIGURATION
# ============================================

class RedisConfig(BaseConfig):
    """Конфигурация Redis"""
    
    enabled: bool = Field(default=True, description="Enable Redis")
    host: str = Field(default="localhost", description="Redis host")
    port: int = Field(default=6379, ge=1, le=65535, description="Redis port")
    db: int = Field(default=0, ge=0, le=15, description="Redis database")
    password: Optional[str] = Field(None, description="Redis password")
    
    # Connection pool
    pool_size: int = Field(default=10, ge=1, le=100)
    socket_timeout: float = Field(default=5.0, ge=0.1)
    socket_connect_timeout: float = Field(default=5.0, ge=0.1)
    
    # SSL
    ssl: bool = Field(default=False, description="Enable SSL")
    ssl_cert_reqs: Optional[str] = Field(None, description="SSL cert requirements")
    
    @property
    def url(self) -> str:
        """Generate Redis URL"""
        scheme = "rediss" if self.ssl else "redis"
        auth = f":{self.password}@" if self.password else ""
        return f"{scheme}://{auth}{self.host}:{self.port}/{self.db}"
```

### 3.5. Security Configuration

```python
# ============================================
# SECURITY CONFIGURATION
# ============================================

class SecurityConfig(BaseConfig):
    """Конфигурация безопасности"""
    
    # JWT
    jwt_secret: str = Field(..., description="JWT secret key")
    jwt_algorithm: str = Field(default="HS256", description="JWT algorithm")
    jwt_expire: int = Field(default=3600, ge=60, description="JWT expiry (seconds)")
    jwt_refresh_expire: int = Field(default=604800, ge=3600, description="Refresh token expiry")
    
    # API Keys
    api_key_header: str = Field(default="X-API-Key", description="API key header name")
    
    # CORS
    cors_allowed_origins: List[str] = Field(default=["*"], description="Allowed CORS origins")
    cors_allowed_methods: List[str] = Field(default=["GET", "POST", "PUT", "DELETE"], description="Allowed methods")
    cors_allowed_headers: List[str] = Field(default=["*"], description="Allowed headers")
    cors_allow_credentials: bool = Field(default=True, description="Allow credentials")
    
    # Rate limiting
    rate_limit_enabled: bool = Field(default=True, description="Enable rate limiting")
    rate_limit_default: str = Field(default="100/minute", description="Default rate limit")
    
    # Security headers
    security_headers_enabled: bool = Field(default=True, description="Enable security headers")
    
    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, v):
        if len(v) < 32:
            raise ValueError("JWT secret must be at least 32 characters")
        return v
```

### 3.6. Main Application Configuration

```python
# ============================================
# MAIN APPLICATION CONFIGURATION
# ============================================

from typing import Optional

class AppConfig(BaseConfig):
    """Основная конфигурация приложения"""
    
    # Application info
    app_name: str = Field(default="PyApiFw Application", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    app_description: str = Field(default="", description="Application description")
    
    # Sub-configurations
    server: ServerConfig = Field(default_factory=ServerConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    
    # Paths
    config_path: str = Field(default="config.yaml", description="Config file path")
    log_path: Optional[str] = Field(None, description="Log file path")
    data_path: Optional[str] = Field(None, description="Data directory path")
    
    # Feature flags
    features: Dict[str, bool] = Field(default_factory=dict, description="Feature flags")
    
    @classmethod
    def from_yaml(cls, config_path: str, environment: str = None) -> "AppConfig":
        """Load configuration from YAML file"""
        from pyapifw.config.loader import ConfigLoader
        return ConfigLoader.load(config_path, environment)
    
    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PRODUCTION
    
    @property
    def is_development(self) -> bool:
        return self.environment == Environment.DEVELOPMENT
```

---

## 4. 🔐 Secrets Management

### 4.1. Secrets Provider Interface

```python
# ============================================
# SECRETS PROVIDER INTERFACE
# ============================================

from abc import ABC, abstractmethod
from typing import Optional, Dict

class SecretsProvider(ABC):
    """Интерфейс для провайдеров секретов"""
    
    @abstractmethod
    async def get_secret(self, name: str) -> Optional[str]:
        """Получить секрет по имени"""
        pass
    
    @abstractmethod
    async def get_secrets(self, names: list) -> Dict[str, str]:
        """Получить несколько секретов"""
        pass
    
    @abstractmethod
    async def refresh_secrets(self) -> None:
        """Обновить кэш секретов"""
        pass


class LocalSecretsProvider(SecretsProvider):
    """Локальный провайдер секретов (для разработки)"""
    
    def __init__(self, secrets_file: str = ".secrets"):
        self.secrets_file = secrets_file
        self._secrets: Dict[str, str] = {}
        self._load_secrets()
    
    def _load_secrets(self):
        """Загрузить секреты из файла"""
        import os
        if os.path.exists(self.secrets_file):
            with open(self.secrets_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        self._secrets[key.strip()] = value.strip()
    
    async def get_secret(self, name: str) -> Optional[str]:
        return self._secrets.get(name)
    
    async def get_secrets(self, names: list) -> Dict[str, str]:
        return {name: self._secrets.get(name, "") for name in names}
    
    async def refresh_secrets(self) -> None:
        self._load_secrets()


class AWSSecretsProvider(SecretsProvider):
    """AWS Secrets Manager провайдер"""
    
    def __init__(self, region: str, secret_name: str):
        self.region = region
        self.secret_name = secret_name
        self._client = None
        self._secrets: Dict[str, str] = {}
    
    async def _get_client(self):
        if not self._client:
            import aioboto3
            session = aioboto3.Session()
            self._client = session.client("secretsmanager", region_name=self.region)
        return self._client
    
    async def get_secret(self, name: str) -> Optional[str]:
        client = await self._get_client()
        # Implementation depends on AWS SDK
        pass
    
    async def get_secrets(self, names: list) -> Dict[str, str]:
        # Fetch all secrets from AWS
        pass
    
    async def refresh_secrets(self) -> None:
        # Refresh from AWS
        pass


class VaultSecretsProvider(SecretsProvider):
    """HashiCorp Vault провайдер"""
    
    def __init__(self, url: str, token: str, mount_path: str = "secret"):
        self.url = url
        self.token = token
        self.mount_path = mount_path
        self._client = None
    
    async def get_secret(self, name: str) -> Optional[str]:
        # Implementation depends on Vault API
        pass
```

### 4.2. Secrets Manager Integration

```python
# ============================================
# SECRETS MANAGER
# ============================================

from typing import Optional, List

class SecretsManager:
    """Менеджер секретов с поддержкой нескольких провайдеров"""
    
    def __init__(self, providers: List[SecretsProvider] = None):
        self.providers = providers or []
        self._cache: Dict[str, str] = {}
        self._cache_ttl: int = 300  # 5 минут
    
    def add_provider(self, provider: SecretsProvider) -> None:
        """Добавить провайдера секретов"""
        self.providers.append(provider)
    
    async def get(self, name: str, required: bool = True) -> Optional[str]:
        """Получить секрет из кэша или провайдера"""
        
        # Check cache first
        if name in self._cache:
            return self._cache[name]
        
        # Try each provider
        for provider in self.providers:
            try:
                value = await provider.get_secret(name)
                if value:
                    self._cache[name] = value
                    return value
            except Exception as e:
                # Log error but continue to next provider
                pass
        
        if required:
            raise ValueError(f"Required secret '{name}' not found")
        return None
    
    async def get_all(self, names: List[str]) -> Dict[str, str]:
        """Получить несколько секретов"""
        results = {}
        for name in names:
            results[name] = await self.get(name)
        return results
    
    async def refresh(self) -> None:
        """Обновить кэш секретов"""
        self._cache.clear()
        for provider in self.providers:
            await provider.refresh_secrets()
    
    def inject_to_config(self, config: dict) -> dict:
        """Инжектировать секреты в конфигурацию"""
        import re
        
        # Find ${SECRET:name} patterns
        pattern = r'\$\{SECRET:([^}]+)\}'
        
        def replace_secret(match):
            secret_name = match.group(1)
            return self._cache.get(secret_name, match.group(0))
        
        # Recursive replacement in nested dict
        return self._replace_in_dict(config, pattern, replace_secret)
    
    def _replace_in_dict(self, obj, pattern, replacer):
        import re
        if isinstance(obj, dict):
            return {k: self._replace_in_dict(v, pattern, replacer) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._replace_in_dict(item, pattern, replacer) for item in obj]
        elif isinstance(obj, str):
            return re.sub(pattern, replacer, obj)
        return obj
```

### 4.3. Secrets File Format

```bash
# ============================================
# .secrets FILE FORMAT
# ============================================

# Local secrets file (should be gitignored)
# Format: KEY=VALUE

# Database
DATABASE_PASSWORD=super_secret_password
DATABASE_URL=postgresql://user:super_secret_password@localhost/mydb

# JWT
JWT_SECRET=your-super-secret-jwt-key-min-32-chars

# API Keys
API_KEY=sk-xxxxxxxxxxxxxxxxxxxx

# Redis
REDIS_PASSWORD=redis_secret_password

# AWS (if using)
AWS_ACCESS_KEY_ID=AKIAxxxxxxxxxxxx
AWS_SECRET_ACCESS_KEY=xxxxxxxxxxxxxxxxxxxx

# External Services
STRIPE_SECRET_KEY=sk_test_xxxxxxxxxxxx
SENDGRID_API_KEY=SG.xxxxxxxxxxxx
```

### 4.4. .gitignore for Secrets

```bash
# ============================================
# .gitignore ENTRIES
# ============================================

# Secrets files
.secrets
.secrets.*
*.secrets
secrets.json
secrets.yaml

# Environment files with secrets
.env.local
.env.*.local
*.local.env

# Generated configs with secrets
config.local.yaml
config.*.local.yaml

# IDE and editor files
.idea/
.vscode/
*.swp
*.swo

# Python
__pycache__/
*.pyc
.pytest_cache/
```

---

## 5. 📄 YAML Configuration Loader

### 5.1. Config Loader Implementation

```python
# ============================================
# CONFIGURATION LOADER
# ============================================

import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from pyapifw.config.models import AppConfig
from pyapifw.config.secrets import SecretsManager

class ConfigLoader:
    """Загрузчик конфигурации из YAML файлов"""
    
    def __init__(self, secrets_manager: SecretsManager = None):
        self.secrets_manager = secrets_manager or SecretsManager()
    
    @classmethod
    def load(
        cls,
        config_path: str = "config.yaml",
        environment: str = None,
        secrets_manager: SecretsManager = None
    ) -> AppConfig:
        """Загрузить конфигурацию"""
        
        loader = cls(secrets_manager)
        config_dict = loader._load_config_files(config_path, environment)
        
        # Inject secrets
        if loader.secrets_manager:
            config_dict = loader.secrets_manager.inject_to_config(config_dict)
        
        # Substitute environment variables
        config_dict = loader._substitute_env_vars(config_dict)
        
        # Validate and create AppConfig
        return AppConfig.model_validate(config_dict)
    
    def _load_config_files(
        self,
        main_path: str,
        environment: str = None
    ) -> Dict[str, Any]:
        """Загрузить и объединить конфигурационные файлы"""
        
        configs = []
        
        # 1. Main config
        if os.path.exists(main_path):
            configs.append(self._load_yaml(main_path))
        
        # 2. Environment-specific config
        if environment:
            env_path = self._get_env_config_path(main_path, environment)
            if os.path.exists(env_path):
                configs.append(self._load_yaml(env_path))
        
        # 3. Local config (developer overrides)
        local_path = self._get_local_config_path(main_path)
        if os.path.exists(local_path):
            configs.append(self._load_yaml(local_path))
        
        # Deep merge all configs
        return self._deep_merge(*configs)
    
    def _load_yaml(self, path: str) -> Dict[str, Any]:
        """Загрузить YAML файл"""
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    
    def _get_env_config_path(self, main_path: str, environment: str) -> str:
        """Получить путь к environment-specific конфигу"""
        base = Path(main_path).stem
        ext = Path(main_path).suffix
        return f"{base}.{environment}{ext}"
    
    def _get_local_config_path(self, main_path: str) -> str:
        """Получить путь к local конфигу"""
        base = Path(main_path).stem
        ext = Path(main_path).suffix
        return f"{base}.local{ext}"
    
    def _deep_merge(self, *dicts: Dict) -> Dict:
        """Глубокое объединение словарей"""
        result = {}
        
        for d in dicts:
            for key, value in d.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = self._deep_merge(result[key], value)
                else:
                    result[key] = value
        
        return result
    
    def _substitute_env_vars(self, obj: Any) -> Any:
        """Заменить переменные окружения в конфигурации"""
        import re
        
        pattern = r'\$\{([^}:]+)(?::-([^}]*))?\}'
        
        def replace(match):
            var_name = match.group(1)
            default = match.group(2)
            value = os.environ.get(var_name, default)
            
            if value is None:
                raise ValueError(f"Required environment variable '{var_name}' is not set")
            
            # Type conversion
            if value.lower() in ("true", "yes", "1"):
                return True
            elif value.lower() in ("false", "no", "0"):
                return False
            elif value.isdigit():
                return int(value)
            
            return value
        
        if isinstance(obj, dict):
            return {k: self._substitute_env_vars(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._substitute_env_vars(item) for item in obj]
        elif isinstance(obj, str):
            return re.sub(pattern, replace, obj)
        
        return obj
```

### 5.2. Environment Variable Loading

```python
# ============================================
# .ENV FILE LOADING
# ============================================

from dotenv import load_dotenv

class EnvLoader:
    """Загрузчик переменных окружения"""
    
    @staticmethod
    def load(
        env_file: str = ".env",
        override: bool = False
    ) -> None:
        """Загрузить переменные из .env файла"""
        
        # Search order for .env files
        env_files = [
            f".env.{os.environ.get('ENVIRONMENT', 'development')}",
            ".env.local",
            ".env",
        ]
        
        for file in env_files:
            if os.path.exists(file):
                load_dotenv(file, override=override)
    
    @staticmethod
    def get_prefixed_vars(prefix: str = "PYAPIFW_") -> Dict[str, str]:
        """Получить все переменные с префиксом"""
        return {
            k[len(prefix):]: v
            for k, v in os.environ.items()
            if k.startswith(prefix)
        }
```

---

## 6. 📁 Структура Модуля Configuration

```
pyapifw/config/
├── __init__.py                 # Публичный API
├── loader.py                   # ConfigLoader class
├── models.py                   # Pydantic configuration models
│   ├── __init__.py
│   ├── base.py                 # BaseConfig
│   ├── server.py               # ServerConfig
│   ├── database.py             # DatabaseConfig
│   ├── redis.py                # RedisConfig
│   ├── security.py             # SecurityConfig
│   └── app.py                  # AppConfig
├── secrets/
│   ├── __init__.py
│   ├── manager.py              # SecretsManager
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base.py             # SecretsProvider interface
│   │   ├── local.py            # LocalSecretsProvider
│   │   ├── aws.py              # AWSSecretsProvider
│   │   └── vault.py            # VaultSecretsProvider
│   └── encryption.py           # Secret encryption utilities
├── env.py                      # EnvLoader class
├── validation.py               # Configuration validation utilities
└── exceptions.py               # Configuration exceptions
```

---

## 7. 🧪 Тестирование Configuration System

### 7.1. Unit Тесты

```python
# ============================================
# CONFIGURATION UNIT TESTS
# ============================================

import pytest
from pyapifw.config.models import AppConfig, ServerConfig, Environment
from pyapifw.config.loader import ConfigLoader

class TestConfigModels:
    
    def test_server_config_defaults(self):
        config = ServerConfig()
        assert config.host == "0.0.0.0"
        assert config.port == 8000
        assert config.workers == 4
    
    def test_server_config_validation(self):
        with pytest.raises(ValueError):
            ServerConfig(port=70000)  # Invalid port
    
    def test_environment_parsing(self):
        config = AppConfig(environment="PRODUCTION")
        assert config.environment == Environment.PRODUCTION
    
    def test_production_debug_validation(self):
        with pytest.raises(ValueError):
            AppConfig(environment=Environment.PRODUCTION, debug=True)


class TestConfigLoader:
    
    def test_load_from_yaml(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("""
server:
  port: 9000
database:
  enabled: false
""")
        
        config = ConfigLoader.load(str(config_file))
        assert config.server.port == 9000
        assert config.database.enabled == False
    
    def test_env_var_substitution(self, monkeypatch):
        monkeypatch.setenv("TEST_PORT", "9999")
        
        config_dict = {"server": {"port": "${TEST_PORT}"}}
        loader = ConfigLoader()
        result = loader._substitute_env_vars(config_dict)
        
        assert result["server"]["port"] == 9999
    
    def test_deep_merge(self):
        loader = ConfigLoader()
        
        base = {"server": {"port": 8000, "host": "0.0.0.0"}}
        override = {"server": {"port": 9000}}
        
        result = loader._deep_merge(base, override)
        
        assert result["server"]["port"] == 9000
        assert result["server"]["host"] == "0.0.0.0"
```

### 7.2. Integration Тесты

```python
# ============================================
# CONFIGURATION INTEGRATION TESTS
# ============================================

import os
import tempfile

class TestConfigIntegration:
    
    def test_full_config_load(self):
        """Тест полной загрузки конфигурации"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write("""
app_name: "Test App"
environment: "test"
debug: true

server:
  port: 8765

database:
  enabled: true
  url: "sqlite:///test.db"

security:
  jwt_secret: "test-secret-key-min-32-characters-long"
""")
            config_path = f.name
        
        try:
            config = ConfigLoader.load(config_path)
            
            assert config.app_name == "Test App"
            assert config.environment == Environment.DEVELOPMENT
            assert config.server.port == 8765
            assert config.database.enabled == True
        finally:
            os.unlink(config_path)
    
    def test_secrets_injection(self):
        """Тест инжекции секретов"""
        # Create secrets file
        with tempfile.NamedTemporaryFile(mode="w", suffix="", delete=False) as f:
            f.write("JWT_SECRET=test-secret-from-file\n")
            secrets_path = f.name
        
        try:
            # Test secrets loading
            # Implementation depends on secrets manager setup
            pass
        finally:
            os.unlink(secrets_path)
```

### 7.3. Test Fixtures

```python
# ============================================
# CONFIGURATION TEST FIXTURES
# ============================================

import pytest

@pytest.fixture
def test_config_file(tmp_path):
    """Создать тестовый конфигурационный файл"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text("""
app_name: "Test Application"
environment: "test"
debug: true

server:
  port: 8765

database:
  enabled: false

security:
  jwt_secret: "test-secret-key-min-32-characters-long"
""")
    return str(config_file)


@pytest.fixture
def test_env_file(tmp_path, monkeypatch):
    """Создать тестовый .env файл"""
    env_file = tmp_path / ".env"
    env_file.write_text("""
PYAPIFW_SERVER_PORT=9999
PYAPIFW_DEBUG=true
DATABASE_URL=sqlite:///test.db
""")
    
    monkeypatch.setenv("PYAPIFW_SERVER_PORT", "9999")
    monkeypatch.setenv("PYAPIFW_DEBUG", "true")
    
    return str(env_file)


@pytest.fixture
def test_secrets_file(tmp_path):
    """Создать тестовый файл секретов"""
    secrets_file = tmp_path / ".secrets"
    secrets_file.write_text("""
JWT_SECRET=test-jwt-secret
DATABASE_PASSWORD=test-db-password
REDIS_PASSWORD=test-redis-password
""")
    return str(secrets_file)
```

---

## 8. ⚙️ Пример Конфигурационного Файла

```yaml
# ============================================
# config.yaml (Полный пример)
# ============================================

# Application Info
app_name: "My API Service"
app_version: "1.0.0"
app_description: "API Service built with PyApiFw"
environment: ${ENVIRONMENT:-development}
debug: ${DEBUG:-false}

# Server Configuration
server:
  host: "0.0.0.0"
  port: ${SERVER_PORT:-8000}
  workers: 4
  timeout: 30
  keep_alive: true
  max_connections: 1000
  
  ssl:
    enabled: ${SSL_ENABLED:-false}
    cert_path: ${SSL_CERT_PATH:-}
    key_path: ${SSL_KEY_PATH:-}

# Database Configuration
database:
  enabled: true
  type: "postgresql"
  url: ${DATABASE_URL}
  pool_size: 10
  max_overflow: 20
  echo: ${DB_ECHO:-false}
  auto_migrate: false

# Redis Configuration
redis:
  enabled: true
  host: ${REDIS_HOST:-localhost}
  port: ${REDIS_PORT:-6379}
  db: 0
  password: ${SECRET:REDIS_PASSWORD}
  ssl: false

# Security Configuration
security:
  jwt_secret: ${SECRET:JWT_SECRET}
  jwt_algorithm: "HS256"
  jwt_expire: 3600
  jwt_refresh_expire: 604800
  
  cors:
    allowed_origins:
      - ${FRONTEND_URL:-http://localhost:3000}
    allowed_methods:
      - GET
      - POST
      - PUT
      - DELETE
    allow_credentials: true
  
  rate_limit:
    enabled: true
    default: "100/minute"
  
  security_headers:
    enabled: true

# Task System Configuration
tasks:
  enabled: true
  backend: "arq"
  
  redis:
    host: ${REDIS_HOST:-localhost}
    port: ${REDIS_PORT:-6379}
    db: 1
  
  queues:
    default:
      max_jobs: 10
      timeout: 300
      max_retries: 3
    critical:
      max_jobs: 20
      timeout: 600
      max_retries: 5
  
  result_ttl: 86400

# Logging Configuration
logging:
  level: ${LOG_LEVEL:-INFO}
  format: "json"
  output: "stdout"
  
  request_logging:
    enabled: true
    log_body: false
  
  file_logging:
    enabled: ${FILE_LOG_ENABLED:-false}
    path: ${LOG_PATH:-/var/log/pyapifw/app.log}
    rotation:
      max_bytes: 10485760  # 10MB
      backup_count: 5

# Observability Configuration
observability:
  metrics:
    enabled: true
    backend: "prometheus"
    path: "/metrics"
  
  tracing:
    enabled: ${TRACING_ENABLED:-false}
    backend: "otel"
    endpoint: ${OTEL_ENDPOINT:-}
    sample_rate: 1.0

# Documentation Configuration
documentation:
  openapi:
    enabled: true
    path: "/openapi.json"
    swagger_ui: "/docs"
    redoc: "/redoc"
  
  info:
    title: "My API Service"
    version: "1.0.0"
    contact:
      name: "API Support"
      email: "support@example.com"

# Feature Flags
features:
  new_dashboard: false
  beta_api: false
  experimental_features: ${ENABLE_EXPERIMENTAL:-false}
```

---

## 9. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Секреты в логах** | Автоматическая фильтрация чувствительных полей |
| **Отсутствующие переменные** | Явная валидация при старте, fail-fast |
| **Конфликты конфигов** | Четкий приоритет источников, логирование overrides |
| **Производительность загрузки** | Кэширование распарсенной конфигурации |
| **Hot reload** | Опциональный watch режим для dev окружения |
| **Сложная валидация** | Pydantic model validators, custom validation |
| **Разные форматы** | Поддержка YAML, JSON, TOML через плагины |

---

## 10. ✅ Чеклист Готовности Configuration System

- [ ] Pydantic Settings модели для всех компонентов
- [ ] YAML загрузчик с deep merge
- [ ] Environment variable substitution
- [ ] Secrets Manager с провайдерами
- [ ] Local/AWS/Vault secrets providers
- [ ] Configuration validation
- [ ] Environment-specific configs
- [ ] .env file loading
- [ ] Config file discovery
- [ ] Unit тесты
- [ ] Integration тесты
- [ ] Документация API

