# 🏗 Детальное Проектирование: Core & DI System

Это фундамент всего фреймворка. От качества реализации зависит производительность, тестируемость и удобство использования.

---

## 1. 📐 Архитектура Core Модуля

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CORE MODULE ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  ServiceRunner (Application Entry Point)                                │
│  • Загрузка конфигурации                                                │
│  • Инициализация всех компонентов                                       │
│  • Запуск event loop                                                    │
│  • Graceful shutdown                                                    │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Dependency Injection Container                                         │
│  • Регистрация зависимостей                                             │
│  • Resolution (singleton, transient, scoped)                            │
│  • Context-aware dependencies                                           │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Context Manager (contextvars)                                          │
│  • Request context                                                      │
│  • User context                                                         │
│  • Task context                                                         │
│  • Propagation across async boundaries                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Lifecycle Hooks                                                        │
│  • on_startup                                                           │
│  • on_shutdown                                                          │
│  • on_request                                                           │
│  • on_response                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 ServiceRunner (Точка Входа)

### 2.1. Ответственность

| Задача | Описание |
|--------|----------|
| **Конфигурация** | Загрузка и валидация `config.yaml` + ENV variables |
| **Инициализация** | Создание DI контейнера, регистрация компонентов |
| **Адаптеры** | Запуск включенных интерфейсов (REST/GraphQL/gRPC) |
| **Event Loop** | Управление asyncio event loop |
| **Signals** | Обработка SIGINT, SIGTERM для graceful shutdown |
| **Health** | Мониторинг состояния приложения |

### 2.2. Жизненный Цикл ServiceRunner

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SERVICERUNNER LIFECYCLE                              │
└─────────────────────────────────────────────────────────────────────────┘

1. CREATE
   └─→ ServiceRunner.from_config("config.yaml")

2. INITIALIZE
   ├─→ Load configuration
   ├─→ Validate configuration
   ├─→ Create DI container
   └─→ Register core services

3. REGISTER
   ├─→ Scan for @api.action decorators
   ├─→ Register business logic handlers
   └─→ Enable selected adapters (REST/GraphQL/gRPC)

4. STARTUP
   ├─→ Run on_startup hooks
   ├─→ Initialize database connections
   ├─→ Connect to Redis
   ├─→ Start task worker (if enabled)
   └─→ Bind ports for enabled interfaces

5. RUN
   └─→ Event loop runs indefinitely

6. SHUTDOWN (on SIGINT/SIGTERM)
   ├─→ Stop accepting new requests
   ├─→ Wait for in-flight requests (timeout)
   ├─→ Run on_shutdown hooks
   ├─→ Close database connections
   ├─→ Close Redis connections
   └─→ Exit gracefully
```

### 2.3. Публичный Интерфейс (Концепт)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  class ServiceRunner                                                    │
├─────────────────────────────────────────────────────────────────────────┤
│  + from_config(config_path: str) → ServiceRunner                        │
│  + register_handler(func: Callable) → None                              │
│  + add_startup_hook(hook: Callable) → None                              │
│  + add_shutdown_hook(hook: Callable) → None                             │
│  + run() → None                                                         │
│  + shutdown() → None                                                    │
│  + get_container() → DIContainer                                        │
│  + get_config() → AppConfig                                             │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. 📦 Dependency Injection Container

### 3.1. Типы Жизненного Цикла Зависимостей

| Тип | Lifetime | Пример Использования |
|-----|----------|---------------------|
| **Singleton** | Один экземпляр на всё приложение | Config, Logger, Redis Pool |
| **Scoped** | Один экземпляр на запрос/задачу | DB Session, User Context, Transaction |
| **Transient** | Новый экземпляр каждый раз | Services, Validators, Handlers |

### 3.2. Архитектура DI Container

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      DI CONTAINER ARCHITECTURE                          │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  DIContainer                                                            │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Registry                                                         │  │
│  │  • Singleton bindings                                             │  │
│  │  • Scoped bindings                                                │  │
│  │  • Transient bindings                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Scope Manager                                                    │  │
│  │  • Create scope (per request/task)                                │  │
│  │  • Dispose scope                                                  │  │
│  │  • Track scoped instances                                         │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Resolver                                                         │  │
│  │  • Resolve by type                                                │  │
│  │  • Resolve by name                                                │  │
│  │  • Auto-wire dependencies                                         │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3. Регистрация Зависимостей

```
┌─────────────────────────────────────────────────────────────────────────┐
│  REGISTRATION PATTERNS                                                  │
└─────────────────────────────────────────────────────────────────────────┘

1. TYPE-BASED
   container.register(Database, PostgresDatabase)

2. FACTORY-BASED
   container.register_factory(Database, lambda: create_db(config))

3. INSTANCE-BASED (Singleton)
   container.register_instance(Config, config_instance)

4. MODULE-BASED (Auto-scan)
   container.register_module("app.dependencies")
```

### 3.4. Контекстные Зависимости (Scoped)

Для scoped зависимостей используем `contextvars`:

```
┌─────────────────────────────────────────────────────────────────────────┐
│  CONTEXTVAR-BASED SCOPED DEPENDENCIES                                   │
└─────────────────────────────────────────────────────────────────────────┘

Request Context:
┌─────────────────────────────────────────────────────────────────────────┐
│  context_vars = {                                                       │
│    "request_id": "uuid-123",                                            │
│    "user_id": "user-456",                                               │
│    "db_session": <Session>,                                             │
│    "cache": <Redis>,                                                    │
│    "trace_id": "trace-789",                                             │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘

Access Pattern:
  db = container.get(Database)  # Returns scoped session for this request
```

---

## 4. 🔐 Context Manager (contextvars)

### 4.1. Структура Контекста

```
┌─────────────────────────────────────────────────────────────────────────┐
│  REQUEST CONTEXT STRUCTURE                                              │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  ApiContext                                                             │
├─────────────────────────────────────────────────────────────────────────┤
│  request: RequestContext                                                │
│    • id: str (UUID)                                                     │
│    • method: str                                                        │
│    • path: str                                                          │
│    • headers: Dict[str, str]                                            │
│    • query_params: Dict[str, str]                                       │
│    • client_ip: str                                                     │
│    • started_at: datetime                                               │
├─────────────────────────────────────────────────────────────────────────┤
│  user: UserContext (optional)                                           │
│    • id: str                                                            │
│    • roles: List[str]                                                   │
│    • scopes: List[str]                                                  │
│    • meta Dict                                                     │
├─────────────────────────────────────────────────────────────────────────┤
│  task: TaskContext (optional)                                           │
│    • id: str                                                            │
│    • name: str                                                          │
│    • status: str                                                        │
│    • progress: float                                                    │
├─────────────────────────────────────────────────────────────────────────┤
│  services: ServiceContext                                               │
│    • db: DatabaseSession                                                │
│    • cache: CacheClient                                                 │
│    • logger: Logger                                                     │
│    • metrics: MetricsClient                                             │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2. Propagation Across Async Boundaries

```
┌─────────────────────────────────────────────────────────────────────────┐
│  CONTEXT PROPAGATION CHALLENGE                                          │
└─────────────────────────────────────────────────────────────────────────┘

Problem: contextvars не всегда копируются при asyncio.create_task()

Solution:
┌─────────────────────────────────────────────────────────────────────────┐
│  ContextManager.copy_context()                                          │
│  • Captures current context                                             │
│  • Injects into new task                                                │
│  • Ensures propagation across async boundaries                          │
└─────────────────────────────────────────────────────────────────────────┘

Usage:
  async def background_task():
      ctx = ContextManager.get_current()
      # ctx is available here with all request data
```

### 4.3. Публичный API Контекста

```
┌─────────────────────────────────────────────────────────────────────────┐
│  class ContextManager                                                   │
├─────────────────────────────────────────────────────────────────────────┤
│  + get_current() → ApiContext                                           │
│  + set_current(ctx: ApiContext) → None                                  │
│  + copy_context() → ApiContext                                          │
│  + clear() → None                                                       │
│  + run_in_context(ctx: ApiContext, func: Callable) → Any                │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  class ApiContext                                                       │
├─────────────────────────────────────────────────────────────────────────┤
│  + request: RequestContext                                              │
│  + user: Optional[UserContext]                                          │
│  + task: Optional[TaskContext]                                          │
│  + get_service(T) → T                                                   │
│  + set_service(name: str, instance: Any) → None                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. 🔄 Lifecycle Hooks

### 5.1. Типы Хуков

| Хук | Когда Вызывается | Пример Использования |
|-----|------------------|---------------------|
| `on_startup` | После инициализации, до приёма запросов | Подключение к БД, кэшу |
| `on_shutdown` | Перед остановкой приложения | Закрытие соединений, cleanup |
| `on_request` | Перед обработкой каждого запроса | Логирование, начало трейса |
| `on_response` | После обработки запроса | Логирование, метрики |
| `on_error` | При возникновении ошибки | Alerting, error tracking |

### 5.2. Регистрация Хуков

```
┌─────────────────────────────────────────────────────────────────────────┐
│  HOOK REGISTRATION PATTERNS                                             │
└─────────────────────────────────────────────────────────────────────────┘

1. DECORATOR
   @app.on_startup
   async def init_database():
       await db.connect()

2. METHOD
   app.add_startup_hook(init_database)

3. MODULE (Auto-discovery)
   app.load_hooks_from_module("app.hooks")

4. CONFIG-BASED
   # config.yaml
   hooks:
     startup:
       - "app.hooks.init_db"
       - "app.hooks.init_cache"
```

### 5.3. Порядок Выполнения

```
┌─────────────────────────────────────────────────────────────────────────┐
│  STARTUP ORDER                                                          │
└─────────────────────────────────────────────────────────────────────────┘

1. Load configuration
2. Create DI container
3. Register core services
4. Run on_startup hooks (in order)
   ├─→ Database connections
   ├─→ Cache connections
   ├─→ External service clients
   └─→ Task worker initialization
5. Enable adapters (bind ports)
6. Start accepting requests

┌─────────────────────────────────────────────────────────────────────────┐
│  SHUTDOWN ORDER (REVERSE)                                               │
└─────────────────────────────────────────────────────────────────────────┘

1. Stop accepting new requests
2. Wait for in-flight requests (timeout: 30s)
3. Run on_shutdown hooks (reverse order)
   ├─→ Task worker shutdown
   ├─→ External service clients close
   ├─→ Cache connections close
   └─→ Database connections close
4. Exit
```

---

## 6. 📁 Структура Модуля Core

```
pyapifw/core/
├── __init__.py                 # Публичный API
├── application.py              # ServiceRunner класс
├── config.py                   # AppConfig (Pydantic Settings)
├── container.py                # DI Container
├── context.py                  # ApiContext, ContextManager
├── lifecycle.py                # HookManager
├── scope.py                    # ScopeManager для scoped зависимостей
└── exceptions.py               # Core exceptions
```

---

## 7. 🔧 Детали Реализации

### 7.1. DI Container Implementation Strategy

```
┌─────────────────────────────────────────────────────────────────────────┐
│  DI CONTAINER DESIGN DECISIONS                                          │
└─────────────────────────────────────────────────────────────────────────┘

1. TYPE HINTS BASED RESOLUTION
   • Use Python type hints for auto-wiring
   • container.get(Database) → resolves by type

2. NAMED DEPENDENCIES
   • Support multiple implementations of same type
   • container.get(Database, name="postgres")

3. LAZY INITIALIZATION
   • Dependencies created on first request
   • Not all singletons initialized at startup

4. CIRCULAR DEPENDENCY DETECTION
   • Track resolution stack
   • Raise clear error on circular deps

5. THREAD SAFETY
   • Singleton registry: threading.Lock
   • Scoped: contextvars (async-safe)
```

### 7.2. ContextVars Best Practices

```
┌─────────────────────────────────────────────────────────────────────────┐
│  CONTEXTVARS USAGE PATTERNS                                             │
└─────────────────────────────────────────────────────────────────────────┘

DO:
  ✓ Use contextvars for request-scoped data
  ✓ Copy context when creating background tasks
  ✓ Clear context after request completes
  ✓ Use context manager pattern for scope lifecycle

DON'T:
  ✗ Store large objects in context (memory leak risk)
  ✗ Modify context from multiple threads
  ✗ Rely on context outside request scope
  ✗ Forget to cleanup on errors
```

### 7.3. Graceful Shutdown Strategy

```
┌─────────────────────────────────────────────────────────────────────────┐
│  GRACEFUL SHUTDOWN FLOW                                                 │
└─────────────────────────────────────────────────────────────────────────┘

1. Signal received (SIGINT/SIGTERM)
2. Set shutdown flag (stop accepting new requests)
3. Return 503 for new requests with Retry-After header
4. Wait for in-flight requests (max 30s)
   ├─→ Track active requests counter
   └─→ Poll until zero or timeout
5. Cancel pending tasks (with cleanup)
6. Run shutdown hooks
7. Close all connections
8. Exit with code 0
```

---

## 8. 🧪 Тестирование Core

### 8.1. Unit Тесты

| Компонент | Что Тестируем |
|-----------|---------------|
| DI Container | Регистрация, разрешение, lifecycle |
| Context Manager | Создание, копирование, очистка |
| ServiceRunner | Startup/shutdown sequence |
| Lifecycle Hooks | Order of execution, error handling |

### 8.2. Integration Тесты

| Сценарий | Описание |
|----------|----------|
| Full lifecycle | Start → Request → Shutdown |
| Concurrent requests | Multiple requests with scoped deps |
| Background tasks | Context propagation to tasks |
| Error recovery | App survives handler errors |

### 8.3. Test Utilities

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TESTING UTILITIES                                                      │
└─────────────────────────────────────────────────────────────────────────┘

TestServiceRunner:
  • In-memory configuration
  • Mock adapters (no real ports)
  • Fast startup/shutdown

TestContainer:
  • Override dependencies for tests
  • Mock database, cache, external services

TestContext:
  • Create mock request context
  • Inject user context for auth tests
```

---

## 9. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Context leak** | Автоматическая очистка в middleware, finally блоки |
| **Circular dependencies** | Детекция при регистрации, clear error message |
| **Memory leak (singletons)** | Weak references где возможно, лимиты на кэш |
| **Async context propagation** | Явное копирование context при create_task |
| **Shutdown timeout** | Конфигурируемый таймаут, forced shutdown после |
| **DI performance** | Кэширование resolution path, slots для классов |

---

## 10. ✅ Чеклист Готовности Core

- [ ] ServiceRunner базовая реализация
- [ ] Конфигурация загрузка и валидация
- [ ] DI Container (singleton, scoped, transient)
- [ ] Context Manager с contextvars
- [ ] Lifecycle Hooks система
- [ ] Graceful shutdown реализация
- [ ] Error handling в core
- [ ] Unit тесты для всех компонентов
- [ ] Документация API
- [ ] Примеры использования


