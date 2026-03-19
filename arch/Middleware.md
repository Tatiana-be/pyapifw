# 🛡 Детальное Проектирование: Middleware Pipeline

Middleware Pipeline — это **сердце безопасности и наблюдаемости** фреймворка. Все cross-cutting concerns обрабатываются здесь, оставляя бизнес-логику чистой.

---

## 1. 📐 Архитектура Middleware Pipeline

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    MIDDLEWARE PIPELINE ARCHITECTURE                     │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  REQUEST FLOW (INBOUND)                                                 │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│  CORS    │ → │  Tracing │ → │ Logging  │ → │   Auth   │ → │   Rate   │
│ Middleware│  │ Middleware│  │ Middleware│  │ Middleware│  │  Limit   │
└──────────┘   └──────────┘   └──────────┘   └──────────┘   └──────────┘
     │              │              │              │              │
     └──────────────┴──────────────┴──────────────┴──────────────┘
                                    │
                                    ⬇
                          ┌──────────────────┐
                          │  Handler Action  │
                          │  (Business Logic)│
                          └──────────────────┘
                                    │
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  RESPONSE FLOW (OUTBOUND)                                               │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│  CORS    │ ← │  Tracing │ ← │ Logging  │ ← │   Auth   │ ← │   Rate   │
│ Middleware│  │ Middleware│  │ Middleware│  │ Middleware│  │  Limit   │
└──────────┘   └──────────┘   └──────────┘   └──────────┘   └──────────┘
```

---

## 2. 🎯 Базовый Класс Middleware

### 2.1. Интерфейс Middleware

```
┌─────────────────────────────────────────────────────────────────────────┐
│  BASE MIDDLEWARE CLASS                                                  │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  class BaseMiddleware                                                   │
├─────────────────────────────────────────────────────────────────────────┤
│  + name: str                      # Уникальное имя middleware          │
│  + priority: int                  # Порядок выполнения (меньше = раньше)│
│  + enabled: bool                  # Включено ли по умолчанию           │
│  + config: Dict                   # Конфигурация middleware            │
├─────────────────────────────────────────────────────────────────────────┤
│  + on_request(request, call_next) → Response                           │
│  + on_response(request, response) → Response                           │
│  + on_error(request, error) → Response                                 │
│  + initialize() → None           # Хук инициализации при старте        │
│  + cleanup() → None              # Хук очистки при остановке           │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2. Priority Order (Порядок Выполнения)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  MIDDLEWARE EXECUTION ORDER                                             │
└─────────────────────────────────────────────────────────────────────────┘

Priority │ Middleware              │ Reason
─────────┼─────────────────────────┼──────────────────────────────────────
   1     │ TracingMiddleware       │ Должен быть первым для полного трейса
   2     │ LoggingMiddleware       │ Логирование начала запроса
   3     │ CORSMiddleware          │ Early rejection of invalid origins
   4     │ SecurityHeadersMiddleware│ Установка security headers
   5     │ RateLimitMiddleware     │ Отклонение до аутентификации
   6     │ AuthenticationMiddleware│ Проверка токена перед авторизацией
   7     │ AuthorizationMiddleware │ Проверка прав после аутентификации
   8     │ CacheMiddleware         │ Проверка кэша перед handler
   9     │ CompressionMiddleware   │ Сжатие ответа
  10     │ MetricsMiddleware       │ Метрики в конце (после всего)
```

### 2.3. Middleware Registration

```
┌─────────────────────────────────────────────────────────────────────────┐
│  MIDDLEWARE REGISTRATION PATTERNS                                       │
└─────────────────────────────────────────────────────────────────────────┘

1. AUTO-REGISTER (from config)
   # config.yaml
   middleware:
     - tracing
     - logging
     - cors
     - auth
     - rate_limit

2. MANUAL REGISTER
   app.add_middleware(CustomMiddleware, priority=5, config={...})

3. ENDPOINT-SPECIFIC
   @api.action(path="/admin", method="POST")
   @api.middleware(CustomAuthMiddleware)
   async def admin_action(): ...

4. CONDITIONAL
   @api.middleware_if("config.feature_flag", CustomMiddleware)
```

---

## 3. 🔐 Authentication Middleware

### 3.1. Поддерживаемые Методы Аутентификации

| Метод | Описание | Конфигурация |
|-------|----------|--------------|
| **JWT** | JSON Web Tokens | `secret_key`, `algorithm`, `expire` |
| **OAuth2** | OAuth 2.0 Flow | `client_id`, `client_secret`, `token_url` |
| **API Key** | API Key в header | `header_name`, `key_validation` |
| **Basic Auth** | Username/Password | `realm`, `validator` |
| **Session** | Session-based auth | `session_cookie`, `store` |

### 3.2. JWT Authentication Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│  JWT AUTHENTICATION FLOW                                                │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Client     │────→│   Request    │────→│  Middleware  │
│              │     │   (Bearer)   │     │   Extract    │
└──────────────┘     └──────────────┘     └──────────────┘
                                                 │
                                                 ⬇
                                          ┌──────────────┐
                                          │   Validate   │
                                          │   Signature  │
                                          └──────────────┘
                                                 │
                                                 ⬇
                                          ┌──────────────┐
                                          │   Check      │
                                          │   Expiry     │
                                          └──────────────┘
                                                 │
                                                 ⬇
                                          ┌──────────────┐
                                          │   Extract    │
                                          │   Claims     │
                                          └──────────────┘
                                                 │
                                                 ⬇
                                          ┌──────────────┐
                                          │  Populate    │
                                          │  user_context│
                                          └──────────────┘
```

### 3.3. Конфигурация Auth Middleware

```yaml
# config.yaml
middleware:
  authentication:
    enabled: true
    priority: 6
    
    jwt:
      enabled: true
      secret_key: "${JWT_SECRET}"
      algorithm: "HS256"
      token_expire: 3600
      refresh_expire: 604800
      issuer: "pyapifw"
      audience: "pyapifw-api"
      
      validation:
        verify_signature: true
        verify_exp: true
        verify_iat: true
        leeway: 60  # seconds
        
    api_key:
      enabled: false
      header_name: "X-API-Key"
      validation: "database"  # или "static"
      
    oauth2:
      enabled: false
      providers:
        google:
          client_id: "${GOOGLE_CLIENT_ID}"
          client_secret: "${GOOGLE_CLIENT_SECRET}"
          token_url: "https://oauth2.googleapis.com/token"
          userinfo_url: "https://www.googleapis.com/oauth2/v2/userinfo"
          scopes: ["openid", "email", "profile"]
```

### 3.4. User Context Population

```
┌─────────────────────────────────────────────────────────────────────────┐
│  USER CONTEXT STRUCTURE                                                 │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  UserContext                                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  id: str                  # User ID из токена                          │
│  email: str               # Email пользователя                         │
│  roles: List[str]         # Роли пользователя                          │
│  scopes: List[str]        # OAuth scopes                               │
│  permissions: List[str]   # Вычисленные permissions                    │
│  metadata: Dict           # Дополнительные данные из токена            │
│  is_authenticated: bool   # Флаг аутентификации                        │
│  token_claims: Dict       # Исходные claims из токена                  │
│  authenticated_at: datetime # Время аутентификации                      │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.5. Пример Использования

```python
# ============================================
# PUBLIC ENDPOINT (NO AUTH)
# ============================================
@api.action(path="/public/info", method="GET")
async def public_info() -> InfoSchema:
    return InfoSchema(version="1.0.0")

# ============================================
# AUTHENTICATED ENDPOINT
# ============================================
@api.action(path="/profile", method="GET")
@api.auth_required()
async def get_profile() -> UserSchema:
    # ctx.user доступен через context
    return ctx.user.to_schema()

# ============================================
# ROLE-BASED ACCESS
# ============================================
@api.action(path="/admin/users", method="GET")
@api.auth_required(roles=["admin", "superadmin"])
async def list_users() -> List[UserSchema]:
    return await user_service.get_all()

# ============================================
# SCOPE-BASED ACCESS
# ============================================
@api.action(path="/payments", method="POST")
@api.auth_required(scopes=["payments:write"])
async def create_payment( PaymentSchema) -> PaymentSchema:
    return await payment_service.create(data)

# ============================================
# PERMISSION-BASED ACCESS
# ============================================
@api.action(path="/documents/{doc_id}", method="DELETE")
@api.auth_required(permissions=["documents:delete"])
async def delete_document(doc_id: str) -> None:
    await document_service.delete(doc_id)
```

---

## 4. 📝 Logging Middleware

### 4.1. Structured Logging Format

```
┌─────────────────────────────────────────────────────────────────────────┐
│  LOG ENTRY STRUCTURE                                                    │
└─────────────────────────────────────────────────────────────────────────┘

{
  "timestamp": "2024-01-15T10:30:00.123Z",
  "level": "INFO",
  "logger": "pyapifw.request",
  "trace_id": "abc-123-def-456",
  "span_id": "span-789",
  "service": "user-api",
  "environment": "production",
  "request": {
    "id": "req-uuid-123",
    "method": "POST",
    "path": "/api/v1/users",
    "query_params": {"limit": "10"},
    "headers": {
      "user-agent": "Mozilla/5.0...",
      "content-type": "application/json"
    },
    "client_ip": "192.168.1.100",
    "started_at": "2024-01-15T10:30:00.100Z"
  },
  "response": {
    "status_code": 201,
    "duration_ms": 45,
    "size_bytes": 256
  },
  "user": {
    "id": "user-456",
    "email": "user@example.com"
  },
  "message": "Request completed successfully"
}
```

### 4.2. Конфигурация Logging Middleware

```yaml
# config.yaml
middleware:
  logging:
    enabled: true
    priority: 2
    
    format: "json"  # или "console"
    level: "INFO"
    output: "stdout"
    
    request:
      log_body: false  # Не логировать тело запроса (безопасность)
      log_headers: true
      log_query_params: true
      sensitive_fields: ["password", "token", "secret", "authorization"]
      
    response:
      log_body: false
      log_status: true
      log_duration: true
      
    correlation:
      header_name: "X-Request-ID"
      generate_if_missing: true
      
    sampling:
      enabled: false
      rate: 0.1  # 10% запросов
```

### 4.3. Log Levels by Status Code

```
┌─────────────────────────────────────────────────────────────────────────┐
│  LOG LEVEL MAPPING                                                      │
└─────────────────────────────────────────────────────────────────────────┘

Status Code Range │ Log Level │ Description
──────────────────┼───────────┼───────────────────────────────────────────
2xx               │ INFO      │ Successful requests
3xx               │ INFO      │ Redirects
4xx (401, 403)    │ WARNING   │ Auth/Permission issues
4xx (other)       │ WARNING   │ Client errors
5xx               │ ERROR     │ Server errors
Exception         │ ERROR     │ Unhandled exceptions
```

### 4.4. Пример Использования

```python
# ============================================
# CUSTOM LOGGING IN HANDLER
# ============================================
@api.action(path="/users", method="POST")
async def create_user( CreateUserSchema) -> UserSchema:
    # ctx.logger доступен через context
    ctx.logger.info("Creating user", extra={"email": data.email})
    
    user = await user_service.create(data)
    
    ctx.logger.info("User created", extra={"user_id": user.id})
    
    return user

# ============================================
# LOG WITH CONTEXT
# ============================================
@api.action(path="/payments", method="POST")
async def create_payment( PaymentSchema) -> PaymentSchema:
    with ctx.logger.context(amount=data.amount, currency=data.currency):
        payment = await payment_service.create(data)
        ctx.logger.info("Payment processed")
    
    return payment
```

---

## 5. 🚦 Rate Limit Middleware

### 5.1. Стратегии Rate Limiting

| Стратегия | Описание | Use Case |
|-----------|----------|----------|
| **Fixed Window** | Счётчик за фиксированный период | Простые лимиты |
| **Sliding Window** | Скользящее окно | Более точные лимиты |
| **Token Bucket** | Токены пополняются со временем | Burst allowance |
| **Leaky Bucket** | Очередь с постоянной скоростью | Rate smoothing |

### 5.2. Конфигурация Rate Limit Middleware

```yaml
# config.yaml
middleware:
  rate_limit:
    enabled: true
    priority: 5
    
    backend: "redis"  # или "memory"
    
    redis:
      host: "localhost"
      port: 6379
      db: 2
      password: "${REDIS_PASSWORD}"
    
    default:
      limit: 100
      period: 60  # seconds
      strategy: "sliding_window"
    
    by_endpoint:
      "/api/v1/search":
        limit: 10
        period: 60
      "/api/v1/auth/login":
        limit: 5
        period: 300  # 5 попыток в 5 минут
      "/api/v1/export":
        limit: 3
        period: 3600  # 3 экспорта в час
    
    by_user_tier:
      free:
        limit: 100
        period: 3600
      premium:
        limit: 1000
        period: 3600
      enterprise:
        limit: 10000
        period: 3600
    
    key_generation:
      default: "ip"  # ip, user_id, api_key, custom
      custom_function: "app.utils.rate_limit_key"
    
    response:
      include_headers: true  # X-RateLimit-* headers
      retry_after: true
```

### 5.3. Rate Limit Headers

```
┌─────────────────────────────────────────────────────────────────────────┐
│  RATE LIMIT RESPONSE HEADERS                                            │
└─────────────────────────────────────────────────────────────────────────┘

X-RateLimit-Limit: 100        # Максимум запросов
X-RateLimit-Remaining: 45     # Осталось запросов
X-RateLimit-Reset: 1642234567 # Время сброса (Unix timestamp)
Retry-After: 60               # Секунд до следующего запроса (при 429)
```

### 5.4. Пример Использования

```python
# ============================================
# DEFAULT RATE LIMIT (from config)
# ============================================
@api.action(path="/users", method="GET")
async def get_users() -> List[UserSchema]:
    return await user_service.get_all()

# ============================================
# ENDPOINT-SPECIFIC RATE LIMIT
# ============================================
@api.action(path="/search", method="GET")
@api.rate_limit(limit=10, period=60)  # 10 запросов в минуту
async def search(q: str) -> List[ResultSchema]:
    return await search_service.search(q)

# ============================================
# USER-BASED RATE LIMIT
# ============================================
@api.action(path="/api/call", method="POST")
@api.rate_limit(limit=100, period=3600, key="user_id")
async def api_call( ApiCallSchema) -> ApiResponse:
    return await api_service.call(data)

# ============================================
# TIER-BASED RATE LIMIT
# ============================================
@api.action(path="/export", method="POST")
@api.rate_limit(
    limit_by="user_tier",
    tiers={"free": 3, "premium": 10, "enterprise": 100},
    period=3600
)
async def export_data( ExportSchema) -> TaskResult:
    return await export_service.start(data)
```

---

## 6. 🛡 Additional Middleware

### 6.1. CORS Middleware

```yaml
# config.yaml
middleware:
  cors:
    enabled: true
    priority: 3
    
    allow_origins: ["https://example.com"]
    allow_methods: ["GET", "POST", "PUT", "DELETE", "PATCH"]
    allow_headers: ["*"]
    allow_credentials: true
    expose_headers: ["X-Request-ID", "X-RateLimit-Remaining"]
    max_age: 600
```

### 6.2. Security Headers Middleware

```yaml
# config.yaml
middleware:
  security_headers:
    enabled: true
    priority: 4
    
    headers:
      X-Content-Type-Options: "nosniff"
      X-Frame-Options: "DENY"
      X-XSS-Protection: "1; mode=block"
      Strict-Transport-Security: "max-age=31536000; includeSubDomains"
      Content-Security-Policy: "default-src 'self'"
      Referrer-Policy: "strict-origin-when-cross-origin"
      Permissions-Policy: "geolocation=(), microphone=()"
```

### 6.3. Metrics Middleware (Prometheus)

```yaml
# config.yaml
middleware:
  metrics:
    enabled: true
    priority: 10
    
    backend: "prometheus"
    endpoint: "/metrics"
    
    collect:
      - http_requests_total
      - http_request_duration_seconds
      - http_requests_in_progress
      - http_request_size_bytes
      - http_response_size_bytes
```

### 6.4. Tracing Middleware (OpenTelemetry)

```yaml
# config.yaml
middleware:
  tracing:
    enabled: true
    priority: 1
    
    backend: "otel"
    exporter: "otlp"
    endpoint: "${OTEL_ENDPOINT}"
    
    sampling:
      rate: 1.0  # 100% sampling
    
    propagate:
      headers:
        - traceparent
        - tracestate
        - x-request-id
```

---

## 7. 🔄 Middleware Execution Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│  COMPLETE REQUEST LIFECYCLE WITH MIDDLEWARE                             │
└─────────────────────────────────────────────────────────────────────────┘

1. REQUEST RECEIVED
   └─→ Create Request ID

2. TRACING MIDDLEWARE (Priority 1)
   ├─→ Extract/Generate trace_id
   ├─→ Start span
   └─→ Inject into context

3. LOGGING MIDDLEWARE (Priority 2)
   ├─→ Log request start
   ├─→ Record start time
   └─→ Inject logger into context

4. CORS MIDDLEWARE (Priority 3)
   ├─→ Check origin
   └─→ Add CORS headers

5. SECURITY HEADERS (Priority 4)
   └─→ Add security headers

6. RATE LIMIT MIDDLEWARE (Priority 5)
   ├─→ Generate key (ip/user_id)
   ├─→ Check limit
   └─→ Return 429 if exceeded

7. AUTHENTICATION MIDDLEWARE (Priority 6)
   ├─→ Extract token
   ├─→ Validate token
   ├─→ Populate user_context
   └─→ Return 401 if invalid

8. AUTHORIZATION MIDDLEWARE (Priority 7)
   ├─→ Check roles/scopes
   └─→ Return 403 if denied

9. CACHE MIDDLEWARE (Priority 8)
   ├─→ Check cache key
   └─→ Return cached response if hit

10. HANDLER EXECUTION
    └─→ Business logic

11. RESPONSE MIDDLEWARE (Reverse Order)
    ├─→ Metrics collection
    ├─→ Response logging
    ├─→ Compression
    └─→ Add response headers

12. RESPONSE SENT
    └─→ Cleanup context
```

---

## 8. 🧩 Custom Middleware Support

### 8.1. Creating Custom Middleware

```python
# ============================================
# CUSTOM MIDDLEWARE EXAMPLE
# ============================================
from pyapifw.middleware import BaseMiddleware
from pyapifw.context import context

class CustomHeaderMiddleware(BaseMiddleware):
    name = "custom_header"
    priority = 15
    enabled = True
    
    def __init__(self, config: dict):
        self.header_name = config.get("header_name", "X-Custom")
        self.header_value = config.get("header_value", "default")
    
    async def on_request(self, request, call_next):
        # Pre-processing
        context.set("custom_value", self.header_value)
        
        response = await call_next(request)
        
        # Post-processing
        response.headers[self.header_name] = self.header_value
        
        return response
    
    async def on_error(self, request, error):
        # Error handling
        context.logger.error("Custom middleware error", exc_info=error)

# ============================================
# REGISTRATION
# ============================================
# config.yaml
middleware:
  custom:
    - name: "custom_header"
      class: "app.middleware.CustomHeaderMiddleware"
      config:
        header_name: "X-My-Header"
        header_value: "my-value"
```

### 8.2. Middleware Dependencies

```
┌─────────────────────────────────────────────────────────────────────────┐
│  MIDDLEWARE DEPENDENCIES                                                │
└─────────────────────────────────────────────────────────────────────────┘

class AuthMiddleware(BaseMiddleware):
    # Объявляем зависимости от других middleware
    depends_on = ["logging", "tracing"]
    
    # Middleware которые должны выполняться после
    required_before = ["authorization"]
```

---

## 9. 📁 Структура Модуля Middleware

```
pyapifw/middleware/
├── __init__.py                 # Публичный API
├── base.py                     # BaseMiddleware класс
├── manager.py                  # MiddlewareManager (pipeline builder)
├── auth/
│   ├── __init__.py
│   ├── jwt.py                  # JWT Authentication
│   ├── oauth2.py               # OAuth2 Authentication
│   ├── api_key.py              # API Key Authentication
│   └── session.py              # Session Authentication
├── logging/
│   ├── __init__.py
│   ├── request.py              # Request logging
│   ├── structured.py           # Structured logger
│   └── formatters.py           # Log formatters
├── rate_limit/
│   ├── __init__.py
│   ├── middleware.py           # Rate limit middleware
│   ├── backends.py             # Redis/Memory backends
│   └── strategies.py           # Fixed/Sliding/Token bucket
├── cors.py                     # CORS middleware
├── security.py                 # Security headers
├── metrics.py                  # Prometheus metrics
├── tracing.py                  # OpenTelemetry tracing
├── cache.py                    # Response caching
├── compression.py              # Gzip/Brotli compression
└── exceptions.py               # Middleware exceptions
```

---

## 10. 🧪 Тестирование Middleware

### 10.1. Unit Тесты

| Компонент | Что Тестируем |
|-----------|---------------|
| BaseMiddleware | Lifecycle hooks, error handling |
| AuthMiddleware | Token validation, user context |
| LoggingMiddleware | Log format, correlation ID |
| RateLimitMiddleware | Limit enforcement, key generation |

### 10.2. Integration Тесты

| Сценарий | Описание |
|----------|----------|
| Full pipeline | Request через все middleware |
| Auth failure | 401 при invalid token |
| Rate limit exceeded | 429 при превышении лимита |
| Middleware order | Правильный порядок выполнения |

### 10.3. Test Utilities

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TESTING UTILITIES                                                      │
└─────────────────────────────────────────────────────────────────────────┘

TestMiddlewarePipeline:
  • In-memory pipeline
  • Mock dependencies
  • Request/Response simulation

MockToken:
  • Generate valid/invalid JWT tokens
  • Custom claims
  • Expiry manipulation
```

---

## 11. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Middleware order conflicts** | Priority system + dependency declaration |
| **Performance overhead** | Async middleware, caching, sampling |
| **Context leakage** | Automatic cleanup in finally blocks |
| **Rate limit bypass** | Consistent key generation, Redis atomic ops |
| **Token validation performance** | Cache public keys, use HS256 for internal |
| **Log volume** | Sampling, async logging, log levels |

---

## 12. ✅ Чеклист Готовности Middleware Pipeline

- [ ] BaseMiddleware класс реализован
- [ ] MiddlewareManager с priority system
- [ ] Authentication middleware (JWT, API Key)
- [ ] Logging middleware (structured, correlation ID)
- [ ] Rate limit middleware (Redis backend)
- [ ] CORS middleware
- [ ] Security headers middleware
- [ ] Metrics middleware (Prometheus)
- [ ] Tracing middleware (OpenTelemetry)
- [ ] Custom middleware support
- [ ] Unit тесты для всех middleware
- [ ] Integration тесты pipeline
- [ ] Документация API


