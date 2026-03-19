# 🏗️ Скорректированная Архитектура PyApiFw v2.0

Интегрирую все P0 и P1 улучшения в единую архитектуру. Изменения выделены **🆕**.

---

## 1. 📐 Обновлённая Архитектурная Схема

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                              PYAPIFW v2.0 ARCHITECTURE                                  │
└─────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────┐
│  🆕 SECURITY LAYER (New)                                                                │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐                  │
│  │ HTTPS/TLS    │ │ Secrets Mgr  │ │ Audit Log    │ │ CSP/CSRF     │                  │
│  │ Enforcement  │ │ (Vault/AWS)  │ │ Middleware   │ │ (Optional)   │                  │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘                  │
└─────────────────────────────────────────────────────────────────────────────────────────┘
                                          ⬇
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│  CORE LAYER (Updated)                                                                   │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐   │
│  │ 🆕 Feature Flags         │ 🆕 Event Bus           │ 🆕 Hooks System             │   │
│  │ 🆕 Config Validation     │ 🆕 Domain Events       │ 🆕 Plugin Registry          │   │
│  └──────────────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────────────┘
                                          ⬇
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│  MIDDLEWARE PIPELINE (Updated)                                                          │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │ Trace   │ │ Audit   │ │ Auth    │ │ 🆕Cache │ │ 🆕Circuit│ │ Handler │ │ Metrics │   │
│  │         │ │         │ │         │ │         │ │ Breaker │ │         │ │         │   │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘   │
└─────────────────────────────────────────────────────────────────────────────────────────┘
                                          ⬇
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│  🆕 OBSERVABILITY LAYER (New)                                                           │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐                  │
│  │ Structured   │ │ Distributed  │ │ Custom       │ │ 🆕Performance│                  │
│  │ Logging      │ │ Tracing      │ │ Metrics      │ │ Profiling    │                  │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘                  │
└─────────────────────────────────────────────────────────────────────────────────────────┘
                                          ⬇
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│  DATA LAYER (Updated)                                                                   │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐   │
│  │ 🆕 Connection Pool Monitor  │ 🆕 Unit of Work  │ 🆕 Health Checks (DB/Cache)    │   │
│  └──────────────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🔐 Security Layer (Обновлено)

### 2.1. HTTPS Enforcement Middleware

```python
# 🆕 pyapifw/middleware/security/https.py

class HTTPSEnforcementMiddleware(BaseMiddleware):
    """Принудительное перенаправление на HTTPS"""
    
    name = "https_enforcement"
    priority = 1
    
    def __init__(self, config: SecurityConfig):
        self.enabled = config.ssl_enabled
        self.hsts_max_age = config.hsts_max_age
        self.exclude_paths = config.https_exclude_paths
    
    async def on_request(self, request, call_next):
        # Skip excluded paths
        if request.url.path in self.exclude_paths:
            return await call_next(request)
        
        # Check if HTTPS
        if not request.url.scheme == "https" and self.enabled:
            return RedirectResponse(
                url=request.url.replace(scheme="https"),
                status_code=301
            )
        
        response = await call_next(request)
        
        # Add HSTS header
        if self.enabled:
            response.headers["Strict-Transport-Security"] = (
                f"max-age={self.hsts_max_age}; includeSubDomains"
            )
        
        return response
```

### 2.2. Audit Logging Middleware

```python
# 🆕 pyapifw/middleware/security/audit.py

class AuditLoggingMiddleware(BaseMiddleware):
    """Аудит критических действий"""
    
    name = "audit_logging"
    priority = 3
    
    AUDIT_EVENTS = [
        "user.login",
        "user.logout",
        "user.password_change",
        "data.export",
        "admin.action",
        "permission.change",
    ]
    
    async def on_request(self, request, call_next):
        # Check if this is an auditable action
        audit_event = self._get_audit_event(request)
        
        if audit_event:
            # Log before action
            await self._log_audit(
                event=audit_event,
                action="started",
                request=request,
                user=context.user
            )
        
        response = await call_next(request)
        
        if audit_event:
            # Log after action
            await self._log_audit(
                event=audit_event,
                action="completed",
                request=request,
                user=context.user,
                status_code=response.status_code
            )
        
        return response
    
    async def _log_audit(self, event: str, action: str, **kwargs):
        """Асинхронная запись в audit log"""
        from pyapifw.logging import audit_logger
        
        audit_logger.info(
            event,
            extra={
                "audit": {
                    "event": event,
                    "action": action,
                    "user_id": kwargs.get("user", {}).get("id"),
                    "ip": kwargs.get("request", {}).get("client_ip"),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            }
        )
```

### 2.3. Enhanced Secrets Manager

```python
# 🆕 pyapifw/config/secrets/manager.py

class SecretsManager:
    """Менеджер секретов с поддержкой множественных провайдеров"""
    
    def __init__(self, config: SecretsConfig):
        self.providers: List[SecretsProvider] = []
        self._cache: Dict[str, CachedSecret] = {}
        self._cache_ttl = config.cache_ttl
        
        # Register providers based on config
        self._init_providers(config)
    
    def _init_providers(self, config: SecretsConfig):
        """Инициализация провайдеров по приоритету"""
        
        # 1. Local secrets (dev)
        if config.local_enabled:
            self.providers.append(LocalSecretsProvider(config.local_path))
        
        # 2. Environment variables
        self.providers.append(EnvSecretsProvider())
        
        # 3. HashiCorp Vault
        if config.vault_enabled:
            self.providers.append(
                VaultSecretsProvider(
                    url=config.vault_url,
                    token=config.vault_token,
                    mount_path=config.vault_mount
                )
            )
        
        # 4. AWS Secrets Manager
        if config.aws_enabled:
            self.providers.append(
                AWSSecretsProvider(
                    region=config.aws_region,
                    secret_name=config.aws_secret_name
                )
            )
        
        # 5. Azure Key Vault
        if config.azure_enabled:
            self.providers.append(
                AzureKeyVaultProvider(
                    vault_url=config.azure_vault_url,
                    credential=config.azure_credential
                )
            )
    
    async def get(self, name: str, required: bool = True) -> Optional[str]:
        """Получить секрет с кэшированием"""
        
        # Check cache
        cached = self._cache.get(name)
        if cached and not cached.is_expired:
            return cached.value
        
        # Try each provider in priority order
        for provider in self.providers:
            try:
                value = await provider.get_secret(name)
                if value:
                    # Cache the value
                    self._cache[name] = CachedSecret(
                        value=value,
                        expires_at=datetime.utcnow() + timedelta(seconds=self._cache_ttl)
                    )
                    return value
            except Exception as e:
                logger.warning(f"Secrets provider {provider.name} failed: {e}")
        
        if required:
            raise SecretsNotFoundError(f"Required secret '{name}' not found")
        return None
    
    async def refresh(self, name: str = None) -> None:
        """Обновить кэш секретов"""
        if name:
            self._cache.pop(name, None)
            await self.get(name)
        else:
            self._cache.clear()
            for provider in self.providers:
                await provider.refresh_secrets()
```

---

## 3. ⚡ Performance Layer (Обновлено)

### 3.1. Response Cache Middleware

```python
# 🆕 pyapifw/middleware/performance/cache.py

class ResponseCacheMiddleware(BaseMiddleware):
    """Кэширование ответов с инвалидацией по тегам"""
    
    name = "response_cache"
    priority = 8
    
    def __init__(self, config: CacheConfig):
        self.redis = config.redis_client
        self.default_ttl = config.default_ttl
        self.tag_prefix = "cache:tags:"
    
    async def on_request(self, request, call_next):
        # Check if caching is enabled for this endpoint
        cache_config = self._get_cache_config(request)
        
        if not cache_config or not cache_config.enabled:
            return await call_next(request)
        
        # Generate cache key
        cache_key = self._generate_cache_key(request, cache_config.key_pattern)
        
        # Try to get from cache
        if cache_config.skip_cache_check:
            response = None
        else:
            cached = await self.redis.get(cache_key)
            if cached:
                return self._deserialize_response(cached)
        
        # Call handler
        response = await call_next(request)
        
        # Cache successful responses
        if response.status_code < 400:
            await self._cache_response(
                cache_key=cache_key,
                response=response,
                ttl=cache_config.ttl or self.default_ttl,
                tags=cache_config.tags
            )
        
        return response
    
    async def _cache_response(self, cache_key: str, response, ttl: int, tags: List[str]):
        """Кэшировать ответ с тегами для инвалидации"""
        
        # Store response
        await self.redis.setex(
            cache_key,
            ttl,
            self._serialize_response(response)
        )
        
        # Store tag associations for invalidation
        for tag in tags:
            await self.redis.sadd(f"{self.tag_prefix}{tag}", cache_key)
            await self.redis.expire(f"{self.tag_prefix}{tag}", ttl)
    
    async def invalidate_by_tag(self, tag: str) -> int:
        """Инвалидировать кэш по тегу"""
        cache_keys = await self.redis.smembers(f"{self.tag_prefix}{tag}")
        if cache_keys:
            await self.redis.delete(*cache_keys)
            await self.redis.delete(f"{self.tag_prefix}{tag}")
        return len(cache_keys)
```

### 3.2. Circuit Breaker Middleware

```python
# 🆕 pyapifw/middleware/performance/circuit_breaker.py

class CircuitBreakerMiddleware(BaseMiddleware):
    """Circuit breaker для внешних сервисов"""
    
    name = "circuit_breaker"
    priority = 7
    
    def __init__(self, config: CircuitBreakerConfig):
        self.breakers: Dict[str, CircuitBreaker] = {}
        self.default_config = config.default
    
    def get_breaker(self, service_name: str) -> CircuitBreaker:
        """Получить или создать circuit breaker для сервиса"""
        if service_name not in self.breakers:
            self.breakers[service_name] = CircuitBreaker(
                failure_threshold=self.default_config.failure_threshold,
                recovery_timeout=self.default_config.recovery_timeout,
                half_open_requests=self.default_config.half_open_requests
            )
        return self.breakers[service_name]
    
    async def on_request(self, request, call_next):
        # Get service name from context or headers
        service_name = context.get("target_service", "default")
        breaker = self.get_breaker(service_name)
        
        # Check circuit state
        if breaker.state == "open":
            # Return fallback response
            return await self._get_fallback_response(service_name, request)
        
        try:
            response = await call_next(request)
            
            # Record success
            if response.status_code < 500:
                await breaker.record_success()
            
            return response
            
        except Exception as e:
            # Record failure
            await breaker.record_failure()
            
            # Check if circuit should open
            if breaker.state == "open":
                logger.warning(f"Circuit breaker opened for {service_name}")
            
            raise


class CircuitBreaker:
    """Реализация circuit breaker паттерна"""
    
    def __init__(self, failure_threshold: int, recovery_timeout: float, half_open_requests: int):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_requests = half_open_requests
        
        self._failures = 0
        self._last_failure_time: Optional[float] = None
        self._state = "closed"
        self._half_open_successes = 0
        self._lock = asyncio.Lock()
    
    @property
    def state(self) -> str:
        return self._state
    
    async def record_success(self) -> None:
        async with self._lock:
            if self._state == "half-open":
                self._half_open_successes += 1
                if self._half_open_successes >= self.half_open_requests:
                    self._state = "closed"
                    self._failures = 0
                    self._half_open_successes = 0
            elif self._state == "closed":
                self._failures = max(0, self._failures - 1)
    
    async def record_failure(self) -> None:
        async with self._lock:
            self._failures += 1
            self._last_failure_time = asyncio.get_event_loop().time()
            
            if self._failures >= self.failure_threshold:
                self._state = "open"
                logger.info(f"Circuit breaker opened after {self._failures} failures")
    
    async def check_state(self) -> None:
        """Проверить и обновить состояние"""
        async with self._lock:
            if self._state == "open" and self._last_failure_time:
                elapsed = asyncio.get_event_loop().time() - self._last_failure_time
                if elapsed >= self.recovery_timeout:
                    self._state = "half-open"
                    self._half_open_successes = 0
```

### 3.3. Enhanced Health Checks

```python
# 🆕 pyapifw/core/health.py

class HealthCheckManager:
    """Менеджер проверок здоровья"""
    
    def __init__(self):
        self.checks: Dict[str, HealthCheck] = {}
    
    def register(self, name: str, check: HealthCheck):
        """Зарегистрировать проверку"""
        self.checks[name] = check
    
    async def liveness(self) -> HealthStatus:
        """Liveness probe - приложение живо"""
        return HealthStatus(
            status="healthy",
            checks={name: await check.check() for name, check in self.checks.items()}
        )
    
    async def readiness(self) -> HealthStatus:
        """Readiness probe - приложение готово принимать запросы"""
        checks = {}
        all_healthy = True
        
        for name, check in self.checks.items():
            result = await check.check()
            checks[name] = result
            if result.status != "healthy":
                all_healthy = False
        
        return HealthStatus(
            status="healthy" if all_healthy else "unhealthy",
            checks=checks
        )
    
    async def startup(self) -> HealthStatus:
        """Startup probe - приложение завершило инициализацию"""
        # Run all startup checks
        return await self.readiness()


class DatabaseHealthCheck(HealthCheck):
    """Проверка здоровья БД"""
    
    def __init__(self, db_session):
        self.db_session = db_session
    
    async def check(self) -> HealthCheckResult:
        try:
            await self.db_session.execute(text("SELECT 1"))
            return HealthCheckResult(status="healthy", latency_ms=...)
        except Exception as e:
            return HealthCheckResult(status="unhealthy", error=str(e))


class RedisHealthCheck(HealthCheck):
    """Проверка здоровья Redis"""
    
    def __init__(self, redis_client):
        self.redis_client = redis_client
    
    async def check(self) -> HealthCheckResult:
        try:
            await self.redis_client.ping()
            return HealthCheckResult(status="healthy", latency_ms=...)
        except Exception as e:
            return HealthCheckResult(status="unhealthy", error=str(e))


class ExternalServiceHealthCheck(HealthCheck):
    """Проверка здоровья внешнего сервиса"""
    
    def __init__(self, name: str, url: str, timeout: float = 5.0):
        self.name = name
        self.url = url
        self.timeout = timeout
    
    async def check(self) -> HealthCheckResult:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.url, timeout=self.timeout) as resp:
                    if resp.status == 200:
                        return HealthCheckResult(status="healthy")
                    return HealthCheckResult(status="degraded", error=f"Status: {resp.status}")
        except Exception as e:
            return HealthCheckResult(status="unhealthy", error=str(e))
```

---

## 4. 🛠 Developer Experience (Обновлено)

### 4.1. Enhanced Configuration Validation

```python
# 🆕 pyapifw/config/validator.py

class ConfigValidator:
    """Валидация конфигурации с подробными ошибками"""
    
    @staticmethod
    def validate(config: AppConfig) -> ValidationResult:
        """Валидировать конфигурацию перед запуском"""
        
        errors = []
        warnings = []
        
        # 1. Required fields
        if config.environment == "production":
            if config.debug:
                errors.append(ConfigError(
                    field="debug",
                    message="Debug mode must be disabled in production",
                    suggestion="Set debug: false or ENVIRONMENT=development"
                ))
            
            if not config.security.jwt_secret or len(config.security.jwt_secret) < 32:
                errors.append(ConfigError(
                    field="security.jwt_secret",
                    message="JWT secret must be at least 32 characters in production",
                    suggestion="Generate a secure secret: openssl rand -hex 32"
                ))
        
        # 2. Database configuration
        if config.database.enabled and not config.database.url:
            errors.append(ConfigError(
                field="database.url",
                message="Database URL is required when database is enabled",
                suggestion="Set DATABASE_URL environment variable"
            ))
        
        # 3. Redis configuration
        if config.redis.enabled and not config.redis.host:
            errors.append(ConfigError(
                field="redis.host",
                message="Redis host is required when Redis is enabled",
                suggestion="Set REDIS_HOST environment variable"
            ))
        
        # 4. Security warnings
        if config.environment == "production":
            if "*" in config.security.cors_allowed_origins:
                warnings.append(ConfigWarning(
                    field="security.cors_allowed_origins",
                    message="Wildcard CORS origin in production",
                    suggestion="Specify explicit origins for security"
                ))
        
        # 5. Resource limits
        if config.environment == "production":
            if config.server.workers > 8:
                warnings.append(ConfigWarning(
                    field="server.workers",
                    message="High worker count may cause memory issues",
                    suggestion="Consider using 2-4 workers per CPU core"
                ))
        
        return ValidationResult(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )
    
    @staticmethod
    def print_validation_result(result: ValidationResult):
        """Вывести результат валидации"""
        from rich.console import Console
        from rich.panel import Panel
        
        console = Console()
        
        if result.valid:
            console.print(Panel(
                "[green]✓ Configuration validation passed[/green]",
                title="Config Validation",
                border_style="green"
            ))
        else:
            console.print(Panel(
                "[red]✗ Configuration validation failed[/red]",
                title="Config Validation",
                border_style="red"
            ))
            
            for error in result.errors:
                console.print(f"[red]ERROR[/red] {error.field}: {error.message}")
                if error.suggestion:
                    console.print(f"  [dim]💡 {error.suggestion}[/dim]")
        
        for warning in result.warnings:
            console.print(f"[yellow]WARNING[/yellow] {warning.field}: {warning.message}")
            if warning.suggestion:
                console.print(f"  [dim]💡 {warning.suggestion}[/dim]")
```

### 4.2. Debug Middleware

```python
# 🆕 pyapifw/middleware/debug.py

class DebugMiddleware(BaseMiddleware):
    """Отладочная информация в development режиме"""
    
    name = "debug"
    priority = 10  # Last in pipeline
    
    def __init__(self, config: AppConfig):
        self.enabled = config.debug
        self.sql_debug = config.debug_sql
        self.timing_debug = config.debug_timing
    
    async def on_request(self, request, call_next):
        if not self.enabled:
            return await call_next(request)
        
        start_time = time.perf_counter()
        
        # Enable SQL debugging
        if self.sql_debug:
            from pyapifw.db import enable_sql_logging
            enable_sql_logging()
        
        response = await call_next(request)
        
        # Calculate timing
        duration_ms = (time.perf_counter() - start_time) * 1000
        
        # Add debug headers
        if self.timing_debug:
            response.headers["X-Request-Duration"] = f"{duration_ms:.2f}ms"
            response.headers["X-Request-ID"] = context.request.id
        
        # Add SQL query info
        if self.sql_debug:
            queries = get_sql_queries()
            response.headers["X-SQL-Queries"] = str(len(queries))
            response.headers["X-SQL-Duration"] = f"{sum(q.duration for q in queries):.2f}ms"
        
        return response
```

---

## 5. 🔌 Extensibility Layer (Новое)

### 5.1. Event System

```python
# 🆕 pyapifw/core/events.py

class EventBus:
    """Внутренняя шина событий для loose coupling"""
    
    _instance: Optional["EventBus"] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._subscribers = defaultdict(list)
            cls._instance._async_subscribers = defaultdict(list)
        return cls._instance
    
    def subscribe(self, event_type: str, handler: Callable):
        """Подписаться на событие (синхронно)"""
        self._subscribers[event_type].append(handler)
    
    def subscribe_async(self, event_type: str, handler: Callable):
        """Подписаться на событие (асинхронно)"""
        self._async_subscribers[event_type].append(handler)
    
    def emit(self, event_type: str, data: Dict = None, **kwargs):
        """Эмитить событие (синхронные подписчики)"""
        event = Event(type=event_type, data=data or {}, **kwargs)
        
        for handler in self._subscribers.get(event_type, []):
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Event handler failed: {e}", exc_info=True)
    
    async def emit_async(self, event_type: str, data: Dict = None, **kwargs):
        """Эмитить событие (асинхронные подписчики)"""
        event = Event(type=event_type, data=data or {}, **kwargs)
        
        tasks = []
        for handler in self._async_subscribers.get(event_type, []):
            tasks.append(handler(event))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    def clear(self):
        """Очистить все подписки (для тестов)"""
        self._subscribers.clear()
        self._async_subscribers.clear()


# 🆕 Декораторы для событий

def emit_event(event_type: str):
    """Декоратор для эмиссии события после выполнения функции"""
    
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            result = await func(*args, **kwargs)
            
            # Emit event with result
            event_data = {
                "function": func.__name__,
                "args": args,
                "kwargs": kwargs,
                "result": result
            }
            
            event_bus = EventBus()
            await event_bus.emit_async(event_type, event_data)
            
            return result
        
        return wrapper
    
    return decorator


def on_event(event_type: str):
    """Декоратор для подписки на событие"""
    
    def decorator(handler: Callable):
        event_bus = EventBus()
        
        if asyncio.iscoroutinefunction(handler):
            event_bus.subscribe_async(event_type, handler)
        else:
            event_bus.subscribe(event_type, handler)
        
        return handler
    
    return decorator


# 🆕 Пример использования

@emit_event("user.created")
async def create_user( CreateUserSchema):
    user = await user_service.create(data)
    return user


@on_event("user.created")
async def send_welcome_email(event: Event):
    user_email = event.data["result"].email
    await email_service.send_welcome(user_email)


@on_event("user.created")
async def track_analytics(event: Event):
    await analytics.track("user_signup", event.data)
```

### 5.2. Hooks System

```python
# 🆕 pyapifw/core/hooks.py

class HookPoint(str, Enum):
    """Точки расширения в жизненном цикле"""
    ON_STARTUP = "on_startup"
    ON_SHUTDOWN = "on_shutdown"
    PRE_VALIDATION = "pre_validation"
    POST_VALIDATION = "post_validation"
    PRE_HANDLER = "pre_handler"
    POST_HANDLER = "post_handler"
    PRE_SERIALIZATION = "pre_serialization"
    POST_SERIALIZATION = "post_serialization"
    ON_ERROR = "on_error"


class HookManager:
    """Менеджер хуков расширения"""
    
    def __init__(self):
        self._hooks: Dict[HookPoint, List[Callable]] = defaultdict(list)
    
    def register(self, hook_point: HookPoint, handler: Callable, priority: int = 0):
        """Зарегистрировать хук"""
        self._hooks[hook_point].append((priority, handler))
        self._hooks[hook_point].sort(key=lambda x: x[0], reverse=True)
    
    async def execute(self, hook_point: HookPoint, context: Dict = None):
        """Выполнить все хуки для точки"""
        results = []
        
        for priority, handler in self._hooks.get(hook_point, []):
            try:
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(context)
                else:
                    result = handler(context)
                results.append(result)
            except Exception as e:
                logger.error(f"Hook {handler.__name__} failed: {e}", exc_info=True)
        
        return results
    
    def clear(self):
        """Очистить все хуки"""
        self._hooks.clear()


# 🆕 Пример использования

hook_manager = HookManager()

@hook_manager.register(HookPoint.PRE_VALIDATION, priority=10)
async def log_request_body(context: Dict):
    logger.info(f"Request body: {context.get('body')}")

@hook_manager.register(HookPoint.POST_HANDLER, priority=5)
async def track_request_duration(context: Dict):
    duration = time.perf_counter() - context["start_time"]
    metrics.histogram("request_duration", duration)
```

---

## 6. 📈 Observability Layer (Обновлено)

### 6.1. Enhanced Structured Logging

```python
# 🆕 pyapifw/logging/structured.py

class StructuredLogger:
    """Структурированный логгер с контекстом"""
    
    def __init__(self, name: str, config: LoggingConfig):
        self.logger = logging.getLogger(name)
        self.config = config
        
        # Setup JSON formatter
        formatter = JsonFormatter(
            include_timestamp=True,
            include_level=True,
            include_logger=True,
            include_context=True
        )
        
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(config.level)
    
    def _add_context(self, extra: Dict = None) -> Dict:
        """Добавить контекст к лог записи"""
        context = {
            "request_id": getattr(context, "request", {}).get("id"),
            "user_id": getattr(context, "user", {}).get("id"),
            "trace_id": getattr(context, "trace", {}).get("id"),
            "service": self.config.service_name,
            "environment": self.config.environment,
        }
        
        if extra:
            context.update(extra)
        
        return {k: v for k, v in context.items() if v is not None}
    
    def info(self, message: str, **kwargs):
        self.logger.info(message, extra=self._add_context(kwargs.get("extra")))
    
    def error(self, message: str, **kwargs):
        self.logger.error(message, extra=self._add_context(kwargs.get("extra")), exc_info=kwargs.get("exc_info"))
    
    def warning(self, message: str, **kwargs):
        self.logger.warning(message, extra=self._add_context(kwargs.get("extra")))
    
    def debug(self, message: str, **kwargs):
        if self.config.level == "DEBUG":
            self.logger.debug(message, extra=self._add_context(kwargs.get("extra")))
```

### 6.2. Custom Metrics Decorator

```python
# 🆕 pyapifw/metrics/decorators.py

def track_metric(
    name: str,
    type: str = "counter",
    labels: List[str] = None,
    description: str = None
):
    """Декоратор для отслеживания метрик"""
    
    def decorator(func: Callable):
        # Register metric
        if type == "counter":
            metric = Counter(name, description or func.__doc__, labels or [])
        elif type == "gauge":
            metric = Gauge(name, description or func.__doc__, labels or [])
        elif type == "histogram":
            metric = Histogram(name, description or func.__doc__, labels or [])
        else:
            raise ValueError(f"Unknown metric type: {type}")
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.perf_counter()
            
            try:
                result = await func(*args, **kwargs)
                
                # Record success
                if type == "counter":
                    metric.labels(**_extract_labels(kwargs, labels)).inc()
                elif type == "histogram":
                    duration = time.perf_counter() - start_time
                    metric.labels(**_extract_labels(kwargs, labels)).observe(duration)
                
                return result
                
            except Exception as e:
                # Record error
                error_metric = Counter(f"{name}_errors", f"Errors in {func.__name__}", labels or ["error_type"])
                error_metric.labels(**_extract_labels(kwargs, labels), error_type=type(e).__name__).inc()
                raise
        
        return wrapper
    
    return decorator


# 🆕 Пример использования

@track_metric(
    name="user_creation_total",
    type="counter",
    labels=["source"],
    description="Total user creations"
)
async def create_user( CreateUserSchema, source: str = "api"):
    return await user_service.create(data)


@track_metric(
    name="api_request_duration",
    type="histogram",
    labels=["method", "endpoint"],
    description="API request duration in seconds"
)
async def handle_request(method: str, endpoint: str):
    # Handler logic
    pass
```

---

## 7. 📊 Обновлённая Структура Проекта

```
pyapifw/
├── __init__.py
├── core/
│   ├── application.py          # 🆕 Feature flags, Event bus
│   ├── config.py               # 🆕 Enhanced validation
│   ├── context.py
│   ├── di.py                   # 🆕 Connection pool monitoring
│   ├── events.py               # 🆕 NEW: Event system
│   ├── hooks.py                # 🆕 NEW: Hooks system
│   └── health.py               # 🆕 NEW: Health checks
├── middleware/
│   ├── base.py
│   ├── manager.py
│   ├── security/
│   │   ├── https.py            # 🆕 NEW: HTTPS enforcement
│   │   ├── audit.py            # 🆕 NEW: Audit logging
│   │   ├── auth.py
│   │   └── csrf.py             # 🆕 Optional: CSRF protection
│   ├── performance/
│   │   ├── cache.py            # 🆕 NEW: Response caching
│   │   ├── circuit_breaker.py  # 🆕 NEW: Circuit breaker
│   │   └── rate_limit.py
│   ├── observability/
│   │   ├── logging.py          # 🆕 Enhanced structured logging
│   │   ├── tracing.py          # 🆕 OpenTelemetry integration
│   │   └── metrics.py          # 🆕 Custom metrics
│   └── debug.py                # 🆕 NEW: Debug middleware
├── config/
│   ├── loader.py
│   ├── models.py
│   ├── validator.py            # 🆕 NEW: Config validation
│   └── secrets/
│       ├── manager.py          # 🆕 Enhanced secrets manager
│       └── providers/
│           ├── vault.py        # 🆕 HashiCorp Vault
│           ├── aws.py          # 🆕 AWS Secrets Manager
│           └── azure.py        # 🆕 Azure Key Vault
├── metrics/
│   ├── __init__.py
│   ├── registry.py
│   └── decorators.py           # 🆕 Custom metric decorators
├── logging/
│   ├── __init__.py
│   ├── structured.py           # 🆕 Enhanced structured logging
│   └── audit.py                # 🆕 Audit logger
├── db/
│   ├── __init__.py
│   ├── pool.py                 # 🆕 Pool monitoring
│   └── unit_of_work.py         # 🆕 Unit of Work pattern
├── decorators/
│   ├── action.py
│   ├── event.py                # 🆕 Event decorators
│   ├── feature_flag.py         # 🆕 Feature flag decorator
│   └── cache.py                # 🆕 Cache decorator
├── adapters/
│   ├── rest/
│   ├── graphql/
│   └── grpc/
├── testing/
├── cli/
├── docs/
└── deploy/
    ├── docker/
    ├── k8s/
    ├── helm/
    └── ci/
```

---

## 8. ✅ Обновлённый Чеклист Реализации

### Phase 1 (P0 — Критично)
- [ ] HTTPS enforcement middleware
- [ ] Enhanced secrets manager (Vault, AWS, Azure)
- [ ] Connection pooling + monitoring
- [ ] Health checks (liveness/readiness/startup)
- [ ] Structured logging with context
- [ ] Configuration validation with suggestions
- [ ] Docker/K8s optimizations

### Phase 2 (P1 — Высокий приоритет)
- [ ] Audit logging middleware
- [ ] Response caching middleware
- [ ] Circuit breaker middleware
- [ ] Event bus system
- [ ] Hooks system
- [ ] OpenTelemetry tracing
- [ ] Custom metrics decorators
- [ ] Multi-environment configs
- [ ] Feature flags system

### Phase 3 (P2 — Опционально)
- [ ] Debug middleware
- [ ] Unit of Work pattern
- [ ] Domain events
- [ ] Performance profiling
- [ ] SDK code generation
- [ ] Plugin system

---

## 9. 🎯 Итоговые Изменения

| Компонент | Статус | Изменения |
|-----------|--------|-----------|
| **Security** | 🆕 Enhanced | HTTPS, Audit, Secrets (Vault/AWS/Azure) |
| **Performance** | 🆕 Enhanced | Cache, Circuit Breaker, Pool Monitoring |
| **DX** | 🆕 Enhanced | Config Validation, Debug Middleware |
| **Extensibility** | 🆕 New | Event Bus, Hooks System |
| **Observability** | 🆕 Enhanced | Structured Logging, Tracing, Custom Metrics |
| **Business Logic** | 🆕 Enhanced | Unit of Work, Domain Events |
| **Config/Deploy** | 🆕 Enhanced | Multi-env, Feature Flags, K8s |

---

**Архитектура скорректирована и готова к реализации!** 🚀

Все P0 и P1 улучшения интегрированы, сохраняя баланс между функциональностью и сложностью. Ядро осталось чистым, расширимость обеспечена через события и хуки.
