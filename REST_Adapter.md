# 🌐 Детальное Проектирование: REST Adapter (Starlette Integration)

REST Adapter — это **основной транспортный слой** фреймворка. Поскольку REST выбран основным протоколом, этот адаптер должен быть максимально производительным, надёжным и совместимым с экосистемой.

---

## 1. 📐 Архитектура REST Adapter

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    REST ADAPTER ARCHITECTURE                            │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  REST Adapter Layer                                                     │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Starlette Application                                            │  │
│  │  • Core ASGI application                                          │  │
│  │  • Middleware stack integration                                   │  │
│  │  • Exception handlers                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Router Manager                                                   │  │
│  │  • Route registration from @api.action                            │  │
│  │  • Path parameter parsing                                         │  │
│  │  • Method dispatching                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Request/Response Handlers                                        │  │
│  │  • Request normalization                                          │  │
│  │  • Response serialization                                         │  │
│  │  • Error formatting                                               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Streaming Support                                                │  │
│  │  • SSE (Server-Sent Events)                                       │  │
│  │  • WebSocket                                                      │  │
│  │  • File streaming                                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  OpenAPI Documentation                                            │  │
│  │  • Auto-generation from handlers                                  │  │
│  │  • Swagger UI / Redoc                                             │  │
│  │  • Schema validation                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 Starlette Integration

### 2.1. Почему Starlette?

| Критерий | Starlette | FastAPI | Flask | Django |
|----------|-----------|---------|-------|--------|
| **Async Native** | ✅ | ✅ | ⚠️ | ⚠️ |
| **Performance** | 🟢 Высокая | 🟢 Высокая | 🟡 Средняя | 🔴 Низкая |
| **Middleware** | ✅ ASGI стандарт | ✅ На основе Starlette | ✅ WSGI | ✅ Собственная |
| **WebSocket** | ✅ | ✅ | ❌ | ⚠️ |
| **SSE Support** | ✅ StreamingResponse | ✅ StreamingResponse | ❌ | ❌ |
| **OpenAPI** | ❌ (нужен слой) | ✅ Встроено | ❌ | ❌ |
| **Flexibility** | 🟢 Высокая | 🟡 Средняя | 🟢 Высокая | 🔴 Низкая |

**Решение:** Используем Starlette как основу, добавляем свой слой для OpenAPI и автоматической регистрации роутов.

### 2.2. Архитектура Интеграции

```
┌─────────────────────────────────────────────────────────────────────────┐
│  STARLETTE INTEGRATION LAYERS                                           │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 3: Framework API                                                 │
│  • @api.action декораторы                                               │
│  • Handler Registry                                                     │
│  • Business Logic                                                       │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 2: REST Adapter                                                  │
│  • Route registration                                                   │
│  • Request/Response handling                                            │
│  • OpenAPI generation                                                   │
│  • Streaming support                                                    │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 1: Starlette Core                                                │
│  • Starlette() application                                              │
│  • Router()                                                             │
│  • MiddlewareStack                                                      │
│  • ExceptionHandlers                                                    │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 0: ASGI Server                                                   │
│  • Uvicorn / Hypercorn / Daphne                                         │
│  • HTTP/WebSocket protocol handling                                     │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.3. Application Initialization

```python
# ============================================
# REST ADAPTER INITIALIZATION
# ============================================

class RESTAdapter:
    def __init__(self, config: RESTConfig):
        self.config = config
        self.app = Starlette(
            debug=config.debug,
            middleware=self._build_middleware_stack(),
            exception_handlers=self._build_exception_handlers(),
            on_startup=self._get_startup_handlers(),
            on_shutdown=self._get_shutdown_handlers(),
        )
        self.router = APIRouter(prefix=config.path_prefix)
        self.app.mount(self.config.path_prefix, self.router)
    
    def _build_middleware_stack(self) -> List:
        """Build middleware stack from config"""
        middlewares = []
        
        # Tracing (first)
        if self.config.tracing.enabled:
            middlewares.append(Middleware(OpenTelemetryMiddleware))
        
        # CORS
        if self.config.cors.enabled:
            middlewares.append(Middleware(
                CORSMiddleware,
                allow_origins=self.config.cors.allow_origins,
                allow_credentials=self.config.cors.allow_credentials,
                allow_methods=self.config.cors.allow_methods,
                allow_headers=self.config.cors.allow_headers,
            ))
        
        # Custom middleware from framework
        for mw_config in self.config.middleware:
            middlewares.append(Middleware(
                mw_config.class,
                **mw_config.params
            ))
        
        return middlewares
    
    def register_handler(self, handler: HandlerInfo) -> None:
        """Register handler from @api.action decorator"""
        self.router.add_api_route(
            path=handler.path,
            endpoint=self._wrap_handler(handler),
            methods=[handler.method],
            response_model=handler.response_model,
            status_code=handler.status_code,
            tags=handler.tags,
            summary=handler.summary,
            description=handler.description,
            deprecated=handler.deprecated,
            include_in_schema=handler.include_in_schema,
        )
    
    def _wrap_handler(self, handler: HandlerInfo) -> Callable:
        """Wrap handler with framework logic"""
        async def wrapped_endpoint(request: Request, **path_params):
            # 1. Extract request data
            ctx = self._create_request_context(request, path_params)
            
            # 2. Run middleware pipeline
            response = await self._run_middleware_pipeline(ctx, handler)
            
            # 3. Serialize response
            return self._serialize_response(response, handler.response_model)
        
        return wrapped_endpoint
```

---

## 3. 🛣 Роутинг Система

### 3.1. Path Parameter Parsing

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PATH PARAMETER TYPES                                                   │
└─────────────────────────────────────────────────────────────────────────┘

Pattern                  │ Example              │ Captures
─────────────────────────┼──────────────────────┼────────────────────────
{param}                  │ /users/{user_id}     │ user_id = "123"
{param:path}             │ /files/{file_path}   │ file_path = "a/b/c.txt"
{param:int}              │ /items/{item_id:int} │ item_id = 42 (int)
{param:float}            │ /price/{amount:float}│ amount = 19.99 (float)
{param:uuid}             │ /orders/{order:uuid} │ order = UUID object
{param:slug}             │ /posts/{slug:slug}   │ slug = "my-post-title"
```

### 3.2. Route Registration Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ROUTE REGISTRATION FLOW                                                │
└─────────────────────────────────────────────────────────────────────────┘

1. DECORATOR APPLIED
   └─→ @api.action(path="/users/{user_id}", method="GET")

2. HANDLER INFO CREATED
   ├─→ Extract path parameters
   ├─→ Parse parameter types
   ├─→ Validate path syntax
   └─→ Create HandlerInfo object

3. ROUTE REGISTERED
   ├─→ Check for duplicates
   ├─→ Add to Starlette router
   └─→ Update route index

4. OPENAPI UPDATED
   ├─→ Add path to OpenAPI schema
   ├─→ Add parameters to schema
   └─→ Add responses to schema

5. READY FOR REQUESTS
   └─→ Route available for incoming requests
```

### 3.3. Route Conflicts Detection

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ROUTE CONFLICT DETECTION                                               │
└─────────────────────────────────────────────────────────────────────────┘

CONFLICT TYPES:

1. EXACT DUPLICATE
   /users (GET) + /users (GET) → ERROR

2. PARAMETER AMBIGUITY
   /users/{id} (GET) + /users/{user_id} (GET) → WARNING (same pattern)

3. SPECIFICITY CONFLICT
   /users/admin (GET) + /users/{id} (GET) → WARNING (static vs dynamic)

4. METHOD OVERLAP
   /users (GET, POST) → OK (different methods)

RESOLUTION:
  • Raise error on exact duplicates
  • Warn on ambiguity
  • Order routes by specificity (static before dynamic)
```

### 3.4. Route Index for Fast Lookup

```
┌─────────────────────────────────────────────────────────────────────────┐
│  ROUTE INDEX STRUCTURE                                                  │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  RouteIndex                                                             │
├─────────────────────────────────────────────────────────────────────────┤
│  static_routes: Dict[str, Dict[str, HandlerInfo]]                       │
│    • Key: path (e.g., "/users")                                         │
│    • Value: {method: handler}                                           │
├─────────────────────────────────────────────────────────────────────────┤
│  dynamic_routes: List[RoutePattern]                                     │
│    • Sorted by specificity                                              │
│    • Regex compiled patterns                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  methods:                                                               │
│    • get(path, method) → HandlerInfo                                    │
│    • match(path, method) → HandlerInfo + params                         │
│    • get_all() → List[HandlerInfo]                                      │
│    • get_by_tag(tag) → List[HandlerInfo]                                │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. 📥 Request Handling

### 4.1. Request Normalization

```
┌─────────────────────────────────────────────────────────────────────────┐
│  REQUEST NORMALIZATION FLOW                                             │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Raw HTTP    │────→│  Parse       │────→│  Normalize   │
│  Request     │     │  Headers     │     │  to Context  │
└──────────────┘     └──────────────┘     └──────────────┘
                            │                    │
                            ⬇                    ⬇
                     ┌──────────────┐     ┌──────────────┐
                     │  Extract     │     │  Validate    │
                     │  Body        │     │  Input       │
                     └──────────────┘     └──────────────┘
```

### 4.2. Request Data Extraction

```python
# ============================================
# REQUEST DATA EXTRACTION
# ============================================

class RequestExtractor:
    @staticmethod
    async def extract(request: Request, handler: HandlerInfo) -> RequestData:
        """Extract all request data into normalized format"""
        
        data = RequestData(
            method=request.method,
            path=request.url.path,
            query_params=dict(request.query_params),
            headers=dict(request.headers),
            path_params={},
            body=None,
            cookies=dict(request.cookies),
            client_ip=request.client.host if request.client else None,
        )
        
        # Extract path parameters
        data.path_params = request.path_params
        
        # Extract body based on content-type
        content_type = request.headers.get("content-type", "")
        
        if "application/json" in content_type:
            data.body = await request.json()
        elif "application/x-www-form-urlencoded" in content_type:
            data.body = dict(await request.form())
        elif "multipart/form-data" in content_type:
            data.body = await request.form()
        elif "text/plain" in content_type:
            data.body = await request.body()
        
        # Validate against request model
        if handler.request_model:
            data.body = await RequestValidator.validate(
                data.body,
                handler.request_model,
                handler.parameters
            )
        
        return data
```

### 4.3. Parameter Binding

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PARAMETER BINDING STRATEGY                                             │
└─────────────────────────────────────────────────────────────────────────┘

Function Signature:
  async def get_user(
      user_id: str,              # → path_params
      q: str = "",               # → query_params
      limit: int = 10,           # → query_params
      x_api_key: str,            # → headers (x-api-key)
      session: str = Cookie(),   # → cookies
      data: CreateUserSchema     # → body
  ) -> UserSchema:

Binding Rules:
┌─────────────────────────────────────────────────────────────────────────┐
│  Parameter Type      │ Source          │ Required │ Default            │
├─────────────────────────────────────────────────────────────────────────┤
│  Path parameter      │ path_params     │ Yes      │ -                  │
│  Simple type + default│ query_params    │ No       │ Default value      │
│  Pydantic model      │ body            │ Yes      │ -                  │
│  Header (x_ prefix)  │ headers         │ By type  │ -                  │
│  Cookie()            │ cookies         │ By type  │ Default value      │
│  Request             │ raw request     │ -        │ -                  │
│  Context             │ app context     │ -        │ -                  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. 📤 Response Handling

### 5.1. Response Serialization

```
┌─────────────────────────────────────────────────────────────────────────┐
│  RESPONSE SERIALIZATION FLOW                                            │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Handler     │────→│  Pydantic    │────→│  JSON        │
│  Return      │     │  Serialize   │     │  Encode      │
└──────────────┘     └──────────────┘     └──────────────┘
                            │                    │
                            ⬇                    ⬇
                     ┌──────────────┐     ┌──────────────┐
                     │  Apply       │     │  Add         │
                     │  Response    │     │  Headers     │
                     │  Model       │     │              │
                     └──────────────┘     └──────────────┘
```

### 5.2. Response Types

```python
# ============================================
# RESPONSE TYPE HANDLING
# ============================================

class ResponseSerializer:
    @staticmethod
    def serialize(data: Any, response_model: Type) -> Response:
        """Serialize response based on type"""
        
        # Pydantic model
        if is_pydantic_model(data):
            return JSONResponse(
                content=data.model_dump(mode="json"),
                status_code=status_code
            )
        
        # List of models
        if isinstance(data, list) and response_model:
            return JSONResponse(
                content=[item.model_dump(mode="json") for item in data],
                status_code=status_code
            )
        
        # Dict (already serializable)
        if isinstance(data, dict):
            return JSONResponse(content=data, status_code=status_code)
        
        # Streaming response
        if isinstance(data, AsyncGenerator):
            return StreamingResponse(
                content=data,
                media_type="text/event-stream"
            )
        
        # File response
        if isinstance(data, bytes):
            return Response(content=data, media_type="application/octet-stream")
        
        # Plain text
        if isinstance(data, str):
            return Response(content=data, media_type="text/plain")
        
        # Default
        return JSONResponse(content=data, status_code=status_code)
```

### 5.3. Response Headers

```
┌─────────────────────────────────────────────────────────────────────────┐
│  STANDARD RESPONSE HEADERS                                              │
└─────────────────────────────────────────────────────────────────────────┘

Header                    │ Value                          │ Source
──────────────────────────┼────────────────────────────────┼─────────────
Content-Type              │ application/json               │ Auto
Content-Length            │ Calculated                     │ Auto
X-Request-ID              │ UUID from context              │ Tracing
X-Response-Time           │ Duration in ms                 │ Metrics
Cache-Control             │ Based on @api.cache            │ Cache MW
RateLimit-*               │ Based on rate limit            │ RateLimit MW
Security-*                │ Security policy                │ Security MW
```

---

## 6. 🌊 Streaming Support

### 6.1. Server-Sent Events (SSE)

```python
# ============================================
# SSE IMPLEMENTATION
# ============================================

class SSEHandler:
    @staticmethod
    async def stream(
        generator: AsyncGenerator,
        event_type: str = "message",
        heartbeat_interval: int = 30
    ) -> StreamingResponse:
        """Create SSE streaming response"""
        
        async def sse_generator():
            # Send initial connection event
            yield f"event: connected\ndata: {{}}\n\n"
            
            # Heartbeat task
            async def heartbeat():
                while True:
                    await asyncio.sleep(heartbeat_interval)
                    yield f"event: heartbeat\ndata: {{\"ts\": {time.time()}}}\n\n"
            
            # Start heartbeat
            heartbeat_task = asyncio.create_task(heartbeat())
            
            try:
                async for event in generator:
                    yield f"event: {event_type}\ndata: {json.dumps(event)}\n\n"
            finally:
                heartbeat_task.cancel()
        
        return StreamingResponse(
            content=sse_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",  # Disable nginx buffering
            }
        )
```

### 6.2. WebSocket Support

```python
# ============================================
# WEBSOCKET IMPLEMENTATION
# ============================================

class WebSocketHandler:
    @staticmethod
    async def handle(
        websocket: WebSocket,
        handler: Callable,
        context: ApiContext
    ) -> None:
        """Handle WebSocket connection"""
        
        await websocket.accept()
        
        try:
            # Inject into context
            context.set("websocket", websocket)
            
            # Call handler
            await handler(websocket)
            
        except WebSocketDisconnect:
            context.logger.info("WebSocket disconnected")
        except Exception as e:
            context.logger.error("WebSocket error", exc_info=e)
            await websocket.close(code=1011)
        finally:
            await websocket.close()
```

### 6.3. File Streaming

```python
# ============================================
# FILE STREAMING IMPLEMENTATION
# ============================================

class FileStreamingHandler:
    @staticmethod
    async def stream_file(
        file_path: str,
        filename: str,
        media_type: str = "application/octet-stream"
    ) -> StreamingResponse:
        """Stream file with proper headers"""
        
        async def file_generator():
            with open(file_path, "rb") as f:
                while chunk := f.read(8192):
                    yield chunk
        
        return StreamingResponse(
            content=file_generator(),
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "X-File-Name": filename,
            }
        )
```

---

## 7. 📚 OpenAPI Documentation

### 7.1. Auto-Generation

```
┌─────────────────────────────────────────────────────────────────────────┐
│  OPENAPI GENERATION FLOW                                                │
└─────────────────────────────────────────────────────────────────────────┘

1. SCAN HANDLERS
   └─→ Get all registered @api.action handlers

2. BUILD PATHS
   ├─→ Convert path to OpenAPI format
   ├─→ Add parameters (path, query, header, body)
   └─→ Add responses (200, 400, 401, 403, 500)

3. BUILD SCHEMAS
   ├─→ Extract Pydantic models
   ├─→ Generate JSON Schema
   └─→ Add to components/schemas

4. BUILD TAGS
   └─→ Group by handler tags

5. GENERATE DOCUMENT
   └─→ Create OpenAPI 3.0 JSON
```

### 7.2. OpenAPI Configuration

```yaml
# config.yaml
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
      contact:
        name: "API Support"
        email: "support@example.com"
    
    servers:
      - url: "https://api.example.com/v1"
        description: "Production"
      - url: "https://staging-api.example.com/v1"
        description: "Staging"
    
    security_schemes:
      jwt:
        type: http
        scheme: bearer
        bearer_format: JWT
      api_key:
        type: apiKey
        in: header
        name: X-API-Key
```

### 7.3. Documentation Endpoints

```
┌─────────────────────────────────────────────────────────────────────────┐
│  DOCUMENTATION ENDPOINTS                                                │
└─────────────────────────────────────────────────────────────────────────┘

GET /openapi.json          → OpenAPI 3.0 JSON schema
GET /docs                  → Swagger UI interactive docs
GET /redoc                 → ReDoc documentation
GET /elements              → Stoplight Elements (optional)
```

---

## 8. 📁 Структура Модуля REST Adapter

```
pyapifw/adapters/rest/
├── __init__.py                 # Публичный API
├── adapter.py                  # RESTAdapter класс
├── router.py                   # RouterManager, route registration
├── request.py                  # RequestExtractor, parameter binding
├── response.py                 # ResponseSerializer, response types
├── streaming.py                # SSE, WebSocket, file streaming
├── openapi.py                  # OpenAPI generation
├── config.py                   # RESTConfig (Pydantic)
├── exceptions.py               # REST-specific exceptions
└── docs/
    ├── swagger.py              # Swagger UI HTML
    └── redoc.py                # ReDoc HTML
```

---

## 9. 🧪 Тестирование REST Adapter

### 9.1. Unit Тесты

| Компонент | Что Тестируем |
|-----------|---------------|
| Router | Route registration, conflict detection |
| RequestExtractor | Parameter binding, body parsing |
| ResponseSerializer | Type handling, serialization |
| OpenAPI Generator | Schema generation, completeness |

### 9.2. Integration Тесты

| Сценарий | Описание |
|----------|----------|
| Full request flow | Request → Handler → Response |
| Path parameters | Dynamic route matching |
| Query parameters | Optional/required params |
| Request body | JSON, form-data, multipart |
| Error responses | 400, 401, 403, 404, 500 |
| Streaming | SSE, WebSocket connections |
| Documentation | OpenAPI schema validity |

### 9.3. Test Client

```python
# ============================================
# TEST CLIENT FOR REST ADAPTER
# ============================================

from pyapifw.testing import TestClient

# Create test client
client = TestClient(app)

# Test GET request
response = client.get("/users")
assert response.status_code == 200
assert response.json() == [{"id": 1, "name": "John"}]

# Test POST request
response = client.post("/users", json={"name": "Jane"})
assert response.status_code == 201
assert response.json()["name"] == "Jane"

# Test with auth
response = client.get("/profile", headers={"Authorization": "Bearer token"})
assert response.status_code == 200

# Test streaming
with client.stream("GET", "/notifications") as response:
    for line in response.iter_lines():
        print(line)
```

---

## 10. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Route conflicts** | Validation at registration time, clear errors |
| **Large request bodies** | Size limits, streaming upload support |
| **Memory leaks (streaming)** | Proper cleanup, timeout on connections |
| **OpenAPI performance** | Cache generated schema, lazy generation |
| **CORS preflight caching** | Proper Access-Control-Max-Age header |
| **Connection timeouts** | Configurable timeouts, keep-alive settings |

---

## 11. ✅ Чеклист Готовности REST Adapter

- [ ] Starlette integration базовая
- [ ] Router с path parameter parsing
- [ ] Request extraction и binding
- [ ] Response serialization
- [ ] Streaming support (SSE, WebSocket)
- [ ] OpenAPI auto-generation
- [ ] Swagger UI / ReDoc
- [ ] Error handling и formatting
- [ ] Test client
- [ ] Unit тесты
- [ ] Integration тесты
- [ ] Документация API

