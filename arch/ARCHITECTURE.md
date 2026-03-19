# 🏗 Финальная Архитектура Фреймворка (Python API Framework)

Создать фреймворк, где разработчик фокусируется **только на бизнес-логике**, а вся инфраструктура берётся на себя фреймворком.

---

## 1. 📐 Финальная Архитектурная Схема

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           КОНФИГУРАЦИЯ (config.yaml)                    │
│  interfaces: [rest, graphql, grpc] | tasks: arq+redis | auth: jwt      │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│                        ТОЧКА ВХОДА (main.py)                            │
│              ServiceRunner.from_config("config.yaml").run()             │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│                     СЛОЙ АДАПТЕРОВ (Pluggable)                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────┐  │
│  │   REST Adapter  │  │  GraphQL Adapter│  │     gRPC Adapter        │  │
│  │   (Starlette)   │  │  (Strawberry)   │  │     (grpc.aio)          │  │
│  │   Port: 8000    │  │  Port: 8001     │  │     Port: 9090          │  │
│  └────────┬────────┘  └────────┬────────┘  └───────────┬─────────────┘  │
└───────────┼────────────────────┼────────────────────────┼────────────────┘
            │                    │                        │
            └────────────────────┼────────────────────────┘
                                 ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│                      UNIFIED REQUEST LAYER                              │
│  • Normalization (Все протоколы → единый формат)                        │
│  • Validation (Pydantic V2)                                             │
│  • Context Propagation (Trace ID, User ID, Headers)                     │
└─────────────────────────────────────────────────────────────────────────┘
                                 ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│                      CORE FRAMEWORK LAYER                               │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Middleware Pipeline                                              │  │
│  │  [CORS] → [Auth] → [RateLimit] → [Logging] → [Metrics] → [Trace]  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Dependency Injection Container (contextvars based)               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Manager (Arq + Redis)                                       │  │
│  │  • Queue management                                               │  │
│  │  • Status tracking (pending/running/completed/failed)             │  │
│  │  • Result storage                                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Stream Manager                                                   │  │
│  │  • SSE (REST)                                                     │  │
│  │  • Subscription (GraphQL)                                         │  │
│  │  • Server Streaming (gRPC)                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                 ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│                   БИЗНЕС-ЛОГИКА (Разработчик)                           │
│  • @api.action декорированные функции                                   │
│  • Pydantic схемы (Input/Output)                                        │
│  • Сервисы (чистая логика)                                              │
│  • DB репозитории (выбор разработчика)                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                 ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│                   INFRASTRUCTURE LAYER                                  │
│  • Database (SQLAlchemy/Tortoise/Piccolo - на выбор)                    │
│  • Cache (Redis)                                                        │
│  • External Services (HTTP clients, etc.)                               │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 📦 Модульная Структура Фреймворка

```
pyapifw/
├── __init__.py                 # Публичный API фреймворка
├── core/
│   ├── __init__.py
│   ├── application.py          # ServiceRunner, основной класс
│   ├── config.py               # Конфигурация (Pydantic Settings)
│   ├── context.py              # ContextVars управление
│   ├── di.py                   # Dependency Injection контейнер
│   └── lifecycle.py            # Startup/Shutdown хуки
├── adapters/
│   ├── __init__.py
│   ├── base.py                 # Базовый класс адаптера
│   ├── rest/
│   │   ├── __init__.py
│   │   ├── adapter.py          # Starlette интеграция
│   │   ├── routes.py           # Роутинг логика
│   │   └── streaming.py        # SSE реализация
│   ├── graphql/
│   │   ├── __init__.py
│   │   ├── adapter.py          # Strawberry интеграция
│   │   └── schema.py           # Schema генерация
│   └── grpc/
│       ├── __init__.py
│       ├── adapter.py          # grpc.aio интеграция
│       └── proto_gen.py        # Динамическая .proto генерация
├── middleware/
│   ├── __init__.py
│   ├── auth.py                 # JWT Authentication
│   ├── cors.py                 # CORS обработка
│   ├── logging.py              # Structured logging
│   ├── metrics.py              # Prometheus метрики
│   ├── rate_limit.py           # Rate limiting
│   └── tracing.py              # OpenTelemetry tracing
├── tasks/
│   ├── __init__.py
│   ├── manager.py              # Task Manager (Arq)
│   ├── models.py               # TaskStatus, TaskResult модели
│   └── worker.py               # Worker процесс
├── schemas/
│   ├── __init__.py
│   ├── base.py                 # Базовые Pydantic модели
│   ├── errors.py               # Error response схемы
│   └── pagination.py           # Пагинация схемы
├── utils/
│   ├── __init__.py
│   ├── decorators.py           # @api.action и другие
│   ├── errors.py               # Unified error handling
│   └── helpers.py              # Утилиты
└── tests/                      # Тесты самого фреймворка
```

---

## 3. 🎯 Публичный API для Разработчика

### 3.1. Декораторы (Основной интерфейс)

| Декоратор | Назначение | Параметры |
|-----------|------------|-----------|
| `@api.action` | Основной endpoint | `path`, `method`, `tags`, `summary` |
| `@api.async_task` | Фоновая задача | `queue`, `timeout`, `retry` |
| `@api.stream` | Streaming endpoint | `type` (sse/ws), `interval` |
| `@api.auth_required` | Требует авторизации | `roles`, `scopes` |
| `@api.rate_limit` | Лимит запросов | `requests`, `period` |
| `@api.deprecated` | Пометить как устаревший | `version`, `message` |

### 3.2. Базовые Классы

```
┌─────────────────────────────────────────────────────────────┐
│                    Framework Base Classes                   │
├─────────────────────────────────────────────────────────────┤
│  ApiAction          # Базовый класс для действий            │
│  ApiSchema          # Базовый Pydantic модель               │
│  ApiResponse        # Унифицированный ответ                 │
│  ApiError           # Унифицированная ошибка                │
│  TaskResult         # Результат асинхронной задачи          │
│  StreamEvent        # Событие для стриминга                 │
└─────────────────────────────────────────────────────────────┘
```

### 3.3. Контекстные Объекты (доступ через dependency injection)

| Объект | Описание | Доступ |
|--------|----------|--------|
| `request_context` | Исходный запрос (headers, method) | `ctx.request` |
| `user_context` | Авторизованный пользователь | `ctx.user` |
| `task_context` | Информация о текущей задаче | `ctx.task` |
| `db_session` | Сессия БД (если подключена) | `ctx.db` |
| `cache` | Redis cache клиент | `ctx.cache` |
| `logger` | Structured logger с контекстом | `ctx.logger` |

---

## 4. ⚙️ Конфигурационная Схема (config.yaml)

```yaml
# ============================================
# НАСТРОЙКИ СЕРВЕРА
# ============================================
server:
  host: "0.0.0.0"
  debug: false
  workers: 4
  timeout: 30

# ============================================
# ИНТЕРФЕЙСЫ (протоколы)
# ============================================
interfaces:
  rest:
    enabled: true
    port: 8000
    path_prefix: "/api/v1"
    cors:
      allow_origins: ["*"]
      allow_credentials: true
    streaming:
      enabled: true
      type: "sse"  # или "websocket"
  
  graphql:
    enabled: false
    port: 8001
    path: "/graphql"
    playground: true
  
  grpc:
    enabled: false
    port: 9090
    proto_path: "./protos"
    reflection: true

# ============================================
# БЕЗОПАСНОСТЬ
# ============================================
security:
  auth:
    type: "jwt"
    secret_key: "${JWT_SECRET}"
    algorithm: "HS256"
    token_expire: 3600
    refresh_expire: 604800
  
  rate_limit:
    enabled: true
    default: "100/minute"
    storage: "redis"
  
  cors:
    allow_origins: ["https://example.com"]
    allow_methods: ["GET", "POST", "PUT", "DELETE"]
    allow_headers: ["*"]

# ============================================
# АСИНХРОННЫЕ ЗАДАЧИ
# ============================================
tasks:
  enabled: true
  backend: "arq"
  redis:
    host: "localhost"
    port: 6379
    db: 0
    password: "${REDIS_PASSWORD}"
  
  queues:
    default:
      max_retries: 3
      timeout: 300
    critical:
      max_retries: 5
      timeout: 600
  
  status_storage: "redis"  # или "database"
  result_ttl: 86400  # 24 часа

# ============================================
# БАЗА ДАННЫХ (опционально)
# ============================================
database:
  enabled: true
  type: "postgresql"  # postgresql, mysql, sqlite
  url: "${DATABASE_URL}"
  pool_size: 10
  echo: false
  auto_migrate: false

# ============================================
# КЭШИРОВАНИЕ
# ============================================
cache:
  enabled: true
  backend: "redis"
  redis:
    host: "localhost"
    port: 6379
    db: 1
  default_ttl: 300

# ============================================
# НАБЛЮДАЕМОСТЬ (Observability)
# ============================================
observability:
  logging:
    level: "INFO"
    format: "json"  # или "console"
    output: "stdout"
  
  metrics:
    enabled: true
    backend: "prometheus"
    path: "/metrics"
  
  tracing:
    enabled: false
    backend: "otel"
    endpoint: "${OTEL_ENDPOINT}"
    sample_rate: 1.0

# ============================================
# ДОКУМЕНТАЦИЯ
# ============================================
documentation:
  openapi:
    enabled: true
    path: "/openapi.json"
    swagger_ui: "/docs"
    redoc: "/redoc"
  
  info:
    title: "My API Service"
    version: "1.0.0"
    description: "API Service built with PyApiFw"
```

---

## 5. 🔄 Детальный Жизненный Цикл Запроса

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        REQUEST LIFECYCLE                                │
└─────────────────────────────────────────────────────────────────────────┘

1. ПРИЁМ ЗАПРОСА
   │
   ├─→ Адаптер принимает запрос (REST/GraphQL/gRPC)
   ├─→ Создание уникального Request ID (UUID)
   └─→ Инициализация ContextVars

2. PRE-MIDDLEWARE
   │
   ├─→ CORS обработка
   ├─→ Request logging (start)
   ├─→ Metrics (request counter)
   └─→ Tracing (span start)

3. АУТЕНТИФИКАЦИЯ
   │
   ├─→ Проверка токена (JWT/OAuth)
   ├─→ Извлечение user_id, roles, scopes
   └─→ Заполнение user_context

4. АВТОРИЗАЦИЯ
   │
   ├─→ Проверка прав доступа (@api.auth_required)
   └─→ Проверка rate limits

5. ВАЛИДАЦИЯ
   │
   ├─→ Pydantic валидация входных данных
   ├─→ Schema validation для всех протоколов
   └─→ При ошибке → Unified Error Response

6. ВЫПОЛНЕНИЕ БИЗНЕС-ЛОГИКИ
   │
   ├─→ Dependency Injection (db_session, cache, etc.)
   ├─→ Вызов @api.action функции
   │
   ├─→ [Если async_task]
   │   ├─→ enqueue в Arq
   │   ├─→ return 202 + task_id
   │   └─→ [конец здесь]
   │
   └─→ [Если stream]
       ├─→ инициализация Stream Manager
       └─→ async generator execution

7. POST-MIDDLEWARE
   │
   ├─→ Response logging (end + duration)
   ├─→ Metrics (latency, status code)
   └─→ Tracing (span end)

8. ОТВЕТ КЛИЕНТУ
   │
   ├─→ Сериализация в формат протокола
   ├─→ Установка headers
   └─→ Отправка ответа
```

---

## 6. 🚨 Стратегия Обработки Ошибок

### 6.1. Унифицированный Формат Ошибки

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Input validation failed",
    "details": [
      {"field": "email", "message": "Invalid email format"}
    ],
    "trace_id": "abc-123-def",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

### 6.2. Иерархия Ошибок Фреймворка

```
ApiError (базовый)
├── AuthenticationError (401)
├── AuthorizationError (403)
├── ValidationError (400)
├── NotFoundError (404)
├── ConflictError (409)
├── RateLimitError (429)
├── InternalError (500)
└── ServiceUnavailableError (503)
```

### 6.3. Трансляция Ошибок между Протоколами

| Фреймворк Ошибка | REST HTTP | gRPC Status | GraphQL Error |
|------------------|-----------|-------------|---------------|
| AuthenticationError | 401 | UNAUTHENTICATED | extensions.code |
| AuthorizationError | 403 | PERMISSION_DENIED | extensions.code |
| ValidationError | 400 | INVALID_ARGUMENT | extensions.code |
| NotFoundError | 404 | NOT_FOUND | extensions.code |
| InternalError | 500 | INTERNAL | extensions.code |
| RateLimitError | 429 | RESOURCE_EXHAUSTED | extensions.code |

---

## 7. 📊 Асинхронные Задачи (Task System)

### 7.1. Архитектура

```
┌─────────────────────────────────────────────────────────────────┐
│                     TASK SYSTEM ARCHITECTURE                    │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   API Request│────→│  Task Manager│────→│  Redis Queue │
│   (HTTP)     │     │  (Arq)       │     │  (Arq)       │
└──────────────┘     └──────────────┘     └──────────────┘
                            │
                            ⬇
                     ┌──────────────┐
                     │  Task Worker │
                     │  (Separate   │
                     │   Process)   │
                     └──────────────┘
                            │
                            ⬇
                     ┌──────────────┐
                     │  Task Result │
                     │  Storage     │
                     │  (Redis/DB)  │
                     └──────────────┘
                            │
                            ⬇
                     ┌──────────────┐
                     │  Status API  │
                     │  GET /tasks/ │
                     │  {task_id}   │
                     └──────────────┘
```

### 7.2. Статусы Задач

| Статус | Описание |
|--------|----------|
| `PENDING` | Задача в очереди, ожидает выполнения |
| `RUNNING` | Задача выполняется |
| `COMPLETED` | Задача завершена успешно |
| `FAILED` | Задача завершена с ошибкой |
| `RETRYING` | Задача будет повторена |
| `CANCELLED` | Задача отменена пользователем |

### 7.3. API для Задач

```
POST   /api/v1/users/export     → 202 {task_id: "..."}
GET    /api/v1/tasks/{task_id}  → 200 {status, result, progress}
DELETE /api/v1/tasks/{task_id}  → 204 (cancel)
```

---

## 8. 🌊 Streaming Система

### 8.1. Поддерживаемые Типы

| Тип | REST | GraphQL | gRPC |
|-----|------|---------|------|
| Server-Sent Events | ✅ | ❌ | ❌ |
| WebSocket | ✅ | ✅ (Subscriptions) | ❌ |
| Server Streaming | ❌ | ❌ | ✅ |
| Bidirectional | ❌ | ❌ | ✅ |

### 8.2. Интерфейс для Разработчика

```python
# Концепт (не код)
@api.stream(type="sse")
async def notify_user(user_id: str) -> AsyncGenerator[StreamEvent, None]:
    async for event in notification_service.subscribe(user_id):
        yield StreamEvent(type="notification", data=event)
```

### 8.3. Управление Подключениями

- Connection pooling
- Heartbeat/ping-pong
- Auto-reconnect поддержка
- Backpressure handling

---

## 9. 🔐 Система Безопасности

### 9.1. Authentication Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────→│   JWT Token │────→│  Framework  │
│             │     │   (Bearer)  │     │  Validator  │
└─────────────┘     └─────────────┘     └─────────────┘
                                              │
                                              ⬇
                                       ┌─────────────┐
                                       │  user_context│
                                       │  populated   │
                                       └─────────────┘
```

### 9.2. RBAC Модель

```yaml
roles:
  admin:
    permissions: ["*"]
  user:
    permissions: ["users:read", "users:update:self"]
  guest:
    permissions: ["public:read"]
```

### 9.3. Security Headers (Auto)

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`
- `Content-Security-Policy: default-src 'self'`

---

## 10. 📈 Observability

### 10.1. Логирование

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "trace_id": "abc-123-def",
  "span_id": "span-456",
  "method": "POST",
  "path": "/api/v1/users",
  "status": 201,
  "duration_ms": 45,
  "user_id": "user-789"
}
```

### 10.2. Метрики (Prometheus)

| Метрика | Тип | Описание |
|---------|-----|----------|
| `http_requests_total` | Counter | Всего запросов |
| `http_request_duration_seconds` | Histogram | Длительность запросов |
| `http_requests_in_progress` | Gauge | Запросов в обработке |
| `task_queue_size` | Gauge | Размер очереди задач |
| `task_completed_total` | Counter | Завершённых задач |
| `errors_total` | Counter | Всего ошибок |

### 10.3. Трейсинг (OpenTelemetry)

- Auto-instrumentation для HTTP клиентов
- Context propagation между сервисами
- Export to Jaeger/Zipkin/Tempo

---

## 11. 🧪 Стратегия Тестирования

### 11.1. Уровни Тестирования

```
┌─────────────────────────────────────────────────────────────┐
│                    TESTING PYRAMID                          │
├─────────────────────────────────────────────────────────────┤
│                     E2E Tests (10%)                         │
│              (Full stack, multiple services)                │
├─────────────────────────────────────────────────────────────┤
│                  Integration Tests (20%)                    │
│         (API endpoints, database, external services)        │
├─────────────────────────────────────────────────────────────┤
│                    Unit Tests (70%)                         │
│         (Business logic, services, utilities)               │
└─────────────────────────────────────────────────────────────┘
```

### 11.2. Тестовые Утилиты Фреймворка

| Утилита | Назначение |
|---------|------------|
| `TestClient` | REST запросы без сервера |
| `TaskTestHelper` | Мок задач и очередей |
| `DatabaseTestFixtures` | Изоляция БД |
| `AuthTestHelper` | Генерация тестовых токенов |
| `MockAdapter` | Тестирование без реальных адаптеров |

---

## 12. 🚀 Roadmap Реализации

| Фаза | Спринт | Компоненты | Критерий Готовности |
|------|--------|------------|---------------------|
| **Phase 1** | 1-2 | Core, REST Adapter, Config, DI | Hello World API работает |
| **Phase 2** | 3-4 | Middleware, Auth, Validation, Error Handling | Полноценный REST API |
| **Phase 3** | 5-6 | Task System, Redis Integration | Async tasks работают |
| **Phase 4** | 7-8 | Streaming (SSE), Logging, Metrics | Observability готово |
| **Phase 5** | 9-10 | GraphQL Adapter, gRPC Adapter | Multi-protocol готово |
| **Phase 6** | 11-12 | Documentation, Testing Tools, Docker | Production ready |

---

## 13. ✅ Чеклист Готовности MVP

- [ ] REST адаптер полностью функционален
- [ ] Конфигурация через YAML/ENV работает
- [ ] @api.action декоратор регистрирует endpoints
- [ ] Pydantic валидация работает
- [ ] JWT аутентификация работает
- [ ] Unified error handling реализован
- [ ] Structured logging настроен
- [ ] OpenAPI документация генерируется
- [ ] Task system (Arq) интегрирован
- [ ] Docker template готов


