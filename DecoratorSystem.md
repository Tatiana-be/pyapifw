# 🎯 Детальное Проектирование: Decorator System

Система декораторов — это **основной интерфейс разработчика** для взаимодействия с фреймворком. От её качества зависит Developer Experience (DX) и скорость разработки.

---

## 1. 📐 Архитектура Системы Декораторов

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    DECORATOR SYSTEM ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  @api.action (Основной декоратор)                                       │
│  • Регистрирует функцию как API endpoint                                │
│  • Определяет метаданные (path, method, tags, etc.)                     │
│  • Подключает валидацию через Pydantic                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  @api.async_task (Фоновые задачи)                                       │
│  • Помечает функцию для выполнения в очереди                            │
│  • Автоматически создаёт endpoint для статуса                           │
│  • Интегрируется с Task Manager (Arq)                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  @api.stream (Streaming endpoints)                                      │
│  • Поддерживает SSE, WebSocket, gRPC streaming                          │
│  • Управляет подключением и lifecycle                                   │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Functional Decorators (Auth, Rate Limit, Cache, etc.)                  │
│  • @api.auth_required                                                   │
│  • @api.rate_limit                                                      │
│  • @api.cache                                                           │
│  • @api.deprecated                                                      │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Handler Registry                                                       │
│  • Хранит все зарегистрированные handlers                               │
│  • Предоставляет данные для адаптеров (REST/GraphQL/gRPC)               │
│  • Генерирует OpenAPI/Proto/GraphQL schemas                             │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎨 Основной Декоратор: @api.action

### 2.1. Параметры Декоратора

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `path` | `str` | ✅ | URL путь endpoint (для REST) |
| `method` | `str` | ❌ | HTTP метод (default: `GET`) |
| `tags` | `List[str]` | ❌ | Теги для документации |
| `summary` | `str` | ❌ | Краткое описание |
| `description` | `str` | ❌ | Полное описание (Markdown) |
| `response_model` | `Type` | ❌ | Pydantic модель ответа |
| `status_code` | `int` | ❌ | HTTP статус код (default: `200`) |
| `deprecated` | `bool` | ❌ | Пометить как устаревший |
| `include_in_schema` | `bool` | ❌ | Включить в OpenAPI (default: `True`) |
| `middlewares` | `List` | ❌ | Специфичные middleware для endpoint |
| `name` | `str` | ❌ | Уникальное имя handler (для GraphQL/gRPC) |

### 2.2. Примеры Использования

```python
# ============================================
# БАЗОВЫЙ ENDPOINT
# ============================================
@api.action(
    path="/users",
    method="GET",
    tags=["Users"],
    summary="Get all users",
    response_model=List[UserSchema]
)
async def get_users() -> List[UserSchema]:
    return await user_service.get_all()

# ============================================
# ENDPOINT С ПАРАМЕТРАМИ
# ============================================
@api.action(
    path="/users/{user_id}",
    method="GET",
    tags=["Users"],
    summary="Get user by ID"
)
async def get_user(user_id: str) -> UserSchema:
    return await user_service.get_by_id(user_id)

# ============================================
# ENDPOINT С ТЕЛОМ ЗАПРОСА
# ============================================
@api.action(
    path="/users",
    method="POST",
    tags=["Users"],
    summary="Create new user",
    status_code=201
)
async def create_user( CreateUserSchema) -> UserSchema:
    return await user_service.create(data)

# ============================================
# ENDPOINT С QUERY PARAMS
# ============================================
@api.action(
    path="/users",
    method="GET",
    tags=["Users"],
    summary="Search users"
)
async def search_users(
    q: str = "",
    limit: int = 10,
    offset: int = 0
) -> List[UserSchema]:
    return await user_service.search(q, limit, offset)
```

### 2.3. Внутренняя Структура Handler Metadata

```
┌─────────────────────────────────────────────────────────────────────────┐
│  HANDLER METADATA STRUCTURE                                             │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  HandlerInfo                                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  name: str                      # Уникальное имя                       │
│  function: Callable             # Ссылка на функцию                    │
│  path: str                      # URL путь                             │
│  method: str                    # HTTP метод                           │
│  tags: List[str]                # Теги                                 │
│  summary: str                   # Краткое описание                     │
│  description: str               # Полное описание                      │
│  response_model: Type           # Pydantic модель ответа               │
│  request_model: Type            # Pydantic модель запроса              │
│  parameters: List[ParamInfo]    # Параметры функции                    │
│  middlewares: List[Callable]    # Специфичные middleware               │
│  deprecated: bool               # Флаг устаревания                     │
│  include_in_schema: bool        # Включить в документацию              │
│  status_code: int               # HTTP статус код                      │
│  created_at: datetime           # Время регистрации                    │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  ParamInfo                                                              │
├─────────────────────────────────────────────────────────────────────────┤
│  name: str                      # Имя параметра                        │
│  type: Type                     # Тип параметра                        │
│  location: str                  # path/query/header/body/cookie        │
│  required: bool                 # Обязательный или нет                 │
│  default: Any                   # Значение по умолчанию                │
│  description: str               # Описание параметра                   │
│  examples: List[Any]            # Примеры значений                     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. 🔄 Декоратор Асинхронных Задач: @api.async_task

### 3.1. Параметры Декоратора

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `name` | `str` | ❌ | Имя задачи (default: функция name) |
| `queue` | `str` | ❌ | Имя очереди (default: `default`) |
| `timeout` | `int` | ❌ | Таймаут выполнения в секундах |
| `max_retries` | `int` | ❌ | Максимум попыток (default: 3) |
| `retry_delay` | `int` | ❌ | Задержка между попытками в секундах |
| `result_ttl` | `int` | ❌ | Время хранения результата (seconds) |
| `status_endpoint` | `str` | ❌ | Путь для проверки статуса |

### 3.2. Примеры Использования

```python
# ============================================
# БАЗОВАЯ АСИНХРОННАЯ ЗАДАЧА
# ============================================
@api.async_task(
    queue="default",
    timeout=300,
    max_retries=3
)
async def export_users(format: str = "csv") -> TaskResult:
    """Экспорт всех пользователей в файл"""
    await user_service.export_all(format)
    return TaskResult(status="completed", data={"file_url": "/files/export.csv"})

# ============================================
# ЗАДАЧА С ПРОГРЕССОМ
# ============================================
@api.async_task(
    queue="critical",
    timeout=600,
    max_retries=5
)
async def process_large_dataset(dataset_id: str) -> TaskResult:
    """Обработка большого датасета с прогрессом"""
    total = await dataset_service.get_count(dataset_id)
    
    for i, item in enumerate(dataset_service.iterate(dataset_id)):
        await task_context.update_progress(i / total * 100)
        await process_item(item)
    
    return TaskResult(status="completed", data={"processed": total})

# ============================================
# ЗАДАЧА С ПЕРИОДИЧЕСКИМ ЗАПУСКОМ (CRON)
# ============================================
@api.async_task(
    name="daily_cleanup",
    queue="maintenance",
    cron="0 2 * * *"  # Каждый день в 2:00
)
async def cleanup_old_data() -> TaskResult:
    """Очистка старых данных"""
    deleted = await cleanup_service.remove_old_records(days=30)
    return TaskResult(status="completed", data={"deleted": deleted})
```

### 3.3. Автоматически Создаваемые Endpoints

```
┌─────────────────────────────────────────────────────────────────────────┐
│  AUTO-GENERATED TASK ENDPOINTS                                          │
└─────────────────────────────────────────────────────────────────────────┘

POST   /api/v1/tasks/{task_name}          # Запуск задачи
       → 202 Accepted
       → {"task_id": "...", "status": "pending"}

GET    /api/v1/tasks/{task_id}            # Проверка статуса
       → 200 OK
       → {"task_id": "...", "status": "running", "progress": 45.5}

DELETE /api/v1/tasks/{task_id}            # Отмена задачи
       → 204 No Content

GET    /api/v1/tasks/{task_id}/result     # Получение результата
       → 200 OK (если completed)
       → {"task_id": "...", "status": "completed", "data": {...}}
```

---

## 4. 🌊 Декоратор Streaming: @api.stream

### 4.1. Параметры Декоратора

| Параметр | Тип | Обязательный | Описание |
|----------|-----|--------------|----------|
| `path` | `str` | ✅ | URL путь endpoint |
| `type` | `str` | ❌ | Тип стриминга (`sse`, `websocket`, `grpc`) |
| `interval` | `float` | ❌ | Интервал между событиями (сек) |
| `heartbeat` | `bool` | ❌ | Включить heartbeat ping |
| `heartbeat_interval` | `int` | ❌ | Интервал heartbeat (сек) |
| `max_connections` | `int` | ❌ | Максимум одновременных подключений |

### 4.2. Примеры Использования

```python
# ============================================
# SERVER-SENT EVENTS (SSE)
# ============================================
@api.stream(
    path="/notifications/{user_id}",
    type="sse",
    heartbeat=True,
    heartbeat_interval=30
)
async def notify_user(user_id: str) -> AsyncGenerator[StreamEvent, None]:
    """Стрим уведомлений для пользователя"""
    async for event in notification_service.subscribe(user_id):
        yield StreamEvent(
            type="notification",
            data=event,
            id=event.id,
            retry=3000
        )

# ============================================
# WEBSOCKET
# ============================================
@api.stream(
    path="/ws/chat/{room_id}",
    type="websocket",
    max_connections=1000
)
async def chat_room(room_id: str, ws: WebSocket) -> None:
    """WebSocket чат комната"""
    await ws.accept()
    
    async for message in ws.iter_text():
        response = await chat_service.process(room_id, message)
        await ws.send_json(response)

# ============================================
# GRPC SERVER STREAMING
# ============================================
@api.stream(
    path="/metrics/stream",
    type="grpc",
    heartbeat=False
)
async def stream_metrics() -> AsyncGenerator[MetricSchema, None]:
    """Стрим метрик в реальном времени"""
    async for metric in metrics_service.live_stream():
        yield metric
```

### 4.3. StreamEvent Структура

```
┌─────────────────────────────────────────────────────────────────────────┐
│  STREAM EVENT STRUCTURE                                                 │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  StreamEvent                                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  id: str                  # Уникальный ID события                       │
│  type: str                # Тип события (notification, error, etc.)     │
│   Any                # Данные события                              │
│  retry: int               # Время повторного подключения (ms)           │
│  created_at: datetime     # Время создания                              │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. 🛡 Функциональные Декораторы

### 5.1. @api.auth_required

```python
# ============================================
# ТРЕБУЕТ АУТЕНТИФИКАЦИИ
# ============================================
@api.action(path="/profile", method="GET")
@api.auth_required()
async def get_profile() -> UserSchema:
    return ctx.user.to_schema()

# ============================================
# ТРЕБУЕТ ОПРЕДЕЛЁННЫЕ РОЛИ
# ============================================
@api.action(path="/admin/users", method="DELETE")
@api.auth_required(roles=["admin"])
async def delete_user(user_id: str) -> None:
    await user_service.delete(user_id)

# ============================================
# ТРЕБУЕТ ОПРЕДЕЛЁННЫЕ SCOPE
# ============================================
@api.action(path="/payments", method="POST")
@api.auth_required(scopes=["payments:write"])
async def create_payment( PaymentSchema) -> PaymentSchema:
    return await payment_service.create(data)
```

### 5.2. @api.rate_limit

```python
# ============================================
# ЛИМИТ НА ENDPOINT
# ============================================
@api.action(path="/search", method="GET")
@api.rate_limit(requests=10, period=60)  # 10 запросов в минуту
async def search(q: str) -> List[ResultSchema]:
    return await search_service.search(q)

# ============================================
# ЛИМИТ ПО USER ID
# ============================================
@api.action(path="/api/call", method="POST")
@api.rate_limit(requests=100, period=3600, key="user_id")
async def api_call( ApiCallSchema) -> ApiResponse:
    return await api_service.call(data)
```

### 5.3. @api.cache

```python
# ============================================
# КЭШИРОВАНИЕ ОТВЕТА
# ============================================
@api.action(path="/products/{product_id}", method="GET")
@api.cache(ttl=300, key="product:{product_id}")
async def get_product(product_id: str) -> ProductSchema:
    return await product_service.get(product_id)

# ============================================
# КЭШ С УСЛОВИЯМИ
# ============================================
@api.action(path="/reports/{report_id}", method="GET")
@api.cache(ttl=3600, key="report:{report_id}", condition="user.is_premium")
async def get_report(report_id: str) -> ReportSchema:
    return await report_service.get(report_id)
```

### 5.4. @api.deprecated

```python
# ============================================
# ПОМЕТИТЬ КАК УСТАРЕВШИЙ
# ============================================
@api.action(path="/v1/users", method="GET")
@api.deprecated(version="2.0", message="Use /v2/users instead")
async def get_users_v1() -> List[UserSchema]:
    return await user_service.get_all()
```

### 5.5. @api.validate

```python
# ============================================
# КАСТОМНАЯ ВАЛИДАЦИЯ
# ============================================
@api.action(path="/users", method="POST")
@api.validate(
    rules=[
        {"field": "email", "rule": "unique", "model": "User"},
        {"field": "password", "rule": "min_length", "value": 8},
        {"field": "age", "rule": "range", "min": 18, "max": 120}
    ]
)
async def create_user(data: CreateUserSchema) -> UserSchema:
    return await user_service.create(data)
```

---

## 6. 📦 Handler Registry

### 6.1. Архитектура Реестра

```
┌─────────────────────────────────────────────────────────────────────────┐
│  HANDLER REGISTRY ARCHITECTURE                                          │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  HandlerRegistry                                                        │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  handlers: Dict[str, HandlerInfo]                                 │  │
│  │  • Ключ: unique name (path + method или имя функции)              │  │
│  │  • Значение: HandlerInfo metadata                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  indexes: Dict[str, List[str]]                                    │  │
│  │  • by_tag: Dict[tag, [handler_names]]                             │  │
│  │  • by_path: Dict[path, [handler_names]]                           │  │
│  │  • by_type: Dict[type, [handler_names]] (action/task/stream)      │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  methods:                                                         │  │
│  │  • register(handler: HandlerInfo)                                 │  │
│  │  • get(name: str) → HandlerInfo                                   │  │
│  │  • get_by_path(path: str, method: str) → HandlerInfo              │  │
│  │  • get_by_tag(tag: str) → List[HandlerInfo]                       │  │
│  │  • get_all() → List[HandlerInfo]                                  │  │
│  │  • generate_openapi() → Dict                                      │  │
│  │  • generate_proto() → str                                         │  │
│  │  • generate_graphql_schema() → str                                │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### 6.2. Процесс Регистрации

```
┌─────────────────────────────────────────────────────────────────────────┐
│  HANDLER REGISTRATION FLOW                                              │
└─────────────────────────────────────────────────────────────────────────┘

1. DECORATOR APPLIED
   └─→ @api.action(...) декорирует функцию

2. METADATA EXTRACTION
   ├─→ Извлечение type hints (input/output)
   ├─→ Извлечение параметров функции
   ├─→ Создание HandlerInfo объекта
   └─→ Валидация метаданных

3. REGISTRY UPDATE
   ├─→ Проверка на дубликаты (path + method)
   ├─→ Генерация уникального имени
   ├─→ Добавление в handlers dict
   └─→ Обновление индексов

4. ADAPTER NOTIFICATION
   ├─→ REST Adapter: зарегистрировать роут
   ├─→ GraphQL Adapter: добавить поле в schema
   └─→ gRPC Adapter: добавить метод в servicer

5. DOCUMENTATION UPDATE
   └─→ Обновить OpenAPI/GraphQL/Proto схемы
```

### 6.3. Уникальные Имена Handlers

```
┌─────────────────────────────────────────────────────────────────────────┐
│  UNIQUE NAME GENERATION                                                 │
└─────────────────────────────────────────────────────────────────────────┘

REST:     "{method}:{path}"           → "GET:/users", "POST:/users"
GraphQL:  "{type}:{name}"             → "Query:users", "Mutation:createUser"
gRPC:     "{service}.{method}"        → "UserService.GetUser"
Task:     "task:{function_name}"      → "task:export_users"
Stream:   "stream:{path}"             → "stream:/notifications/{user_id}"

Internal: "{type}:{unique_id}"        → "action:uuid-123"
```

---

## 7. 🔍 Интроспекция и Type Hints

### 7.1. Извлечение Метаданных из Type Hints

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TYPE HINT INSPECTION                                                   │
└─────────────────────────────────────────────────────────────────────────┘

Функция:
  async def create_user(
       CreateUserSchema,
      user_id: str,
      limit: int = 10,
      active: bool = True
  ) -> UserSchema:

Извлечённые параметры:
┌─────────────────────────────────────────────────────────────────────────┐
│  Parameter       │ Type               │ Location │ Required │ Default   │
├─────────────────────────────────────────────────────────────────────────┤
│  data            │ CreateUserSchema   │ body     │ True     │ -         │
│  user_id         │ str                │ path     │ True     │ -         │
│  limit           │ int                │ query    │ False    │ 10        │
│  active          │ bool               │ query    │ False    │ True      │
└─────────────────────────────────────────────────────────────────────────┘

Return type: UserSchema (response_model)
```

### 7.2. Обработка Pydantic Моделей

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PYDANTIC MODEL PROCESSING                                              │
└─────────────────────────────────────────────────────────────────────────┘

1. REQUEST MODEL (Input)
   ├─→ Извлечение полей модели
   ├─→ Валидация правил (required, constraints)
   ├─→ Генерация JSON Schema
   └─→ Использование для валидации запроса

2. RESPONSE MODEL (Output)
   ├─→ Извлечение полей модели
   ├─→ Генерация JSON Schema
   ├─→ Использование для сериализации ответа
   └─→ Включение в OpenAPI документацию

3. NESTED MODELS
   └─→ Рекурсивное извлечение схем
```

### 7.3. Special Types Handling

```
┌─────────────────────────────────────────────────────────────────────────┐
│  SPECIAL TYPE HANDLING                                                  │
└─────────────────────────────────────────────────────────────────────────┘

Type                          │ Interpretation
──────────────────────────────┼──────────────────────────────────────────
Path[...]                     │ Path parameter (REST)
Query[...]                    │ Query parameter (REST)
Header[...]                   │ Header parameter (REST)
Body[...]                     │ Request body (REST)
Cookie[...]                   │ Cookie parameter (REST)
AsyncGenerator[T, None]       │ Streaming response
TaskResult                    │ Async task response
WebSocket                     │ WebSocket connection
Request                       │ Raw HTTP request
Response                      │ Raw HTTP response
```

---

## 8. 📁 Структура Модуля Decorators

```
pyapifw/decorators/
├── __init__.py                 # Публичный API (api.action, api.task, etc.)
├── action.py                   # @api.action декоратор
├── task.py                     # @api.async_task декоратор
├── stream.py                   # @api.stream декоратор
├── auth.py                     # @api.auth_required декоратор
├── rate_limit.py               # @api.rate_limit декоратор
├── cache.py                    # @api.cache декоратор
├── validate.py                 # @api.validate декоратор
├── deprecated.py               # @api.deprecated декоратор
├── registry.py                 # HandlerRegistry класс
├── metadata.py                 # HandlerInfo, ParamInfo классы
├── inspector.py                # Type hint inspection utilities
└── exceptions.py               # Decorator-related exceptions
```

---

## 9. 🧪 Тестирование Decorator System

### 9.1. Unit Тесты

| Компонент | Что Тестируем |
|-----------|---------------|
| Decorators | Регистрация, валидация параметров |
| Registry | Добавление, поиск, индексы |
| Inspector | Извлечение type hints, параметров |
| Metadata | Создание HandlerInfo объектов |

### 9.2. Integration Тесты

| Сценарий | Описание |
|----------|----------|
| Multiple decorators | Комбинация @api.action + @api.auth + @api.rate_limit |
| Duplicate paths | Обработка коллизий путей |
| Type validation | Валидация type hints |
| Schema generation | OpenAPI/Proto/GraphQL генерация |

### 9.3. Test Utilities

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TESTING UTILITIES                                                      │
└─────────────────────────────────────────────────────────────────────────┘

TestRegistry:
  • In-memory registry
  • Mock handler registration
  • Schema generation validation

MockHandler:
  • Fake handler functions for testing
  • Pre-defined metadata
  • Response simulation
```

---

## 10. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Дубликаты путей** | Валидация при регистрации, clear error message |
| **Сложные type hints** | Рекурсивная инспекция, кэширование результатов |
| **Порядок декораторов** | Документировать правильный порядок, wrapper функция |
| **Производительность инспекции** | Кэширование metadata, lazy inspection |
| **Конфликты имён** | Авто-генерация уникальных имён с префиксами |
| **Мутация функций** | Использовать functools.wraps для сохранения metadata |

---

## 11. ✅ Чеклист Готовности Decorator System

- [ ] @api.action базовая реализация
- [ ] @api.async_task реализация
- [ ] @api.stream реализация
- [ ] Функциональные декораторы (auth, rate_limit, cache)
- [ ] HandlerRegistry с индексами
- [ ] Type hint inspector
- [ ] Pydantic model processing
- [ ] OpenAPI schema generation
- [ ] Unit тесты для декораторов
- [ ] Документация API
- [ ] Примеры использования


