# 🧪 Детальное Проектирование: Testing Framework (Utilities + Fixtures + Mocks)

Testing Framework — это **инструментарий качества** фреймворка. Обеспечивает быстрое, надёжное и полное тестирование приложений с минимальными усилиями.

---

## 1. 📐 Архитектура Testing Framework

```
┌─────────────────────────────────────────────────────────────────────────┐
│                   TESTING FRAMEWORK ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Test Runner Integration (pytest)                                       │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  pytest plugins                                                   │  │
│  │  • Auto-discovery of tests                                        │  │
│  │  • Fixtures registration                                          │  │
│  │  • Markers (@pytest.mark)                                         │  │
│  │  • Coverage reporting                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Test Utilities Layer                                                   │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  TestClient                                                       │  │
│  │  • HTTP requests without server                                   │  │
│  │  • WebSocket testing                                              │  │
│  │  • Streaming testing                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Test Fixtures                                                    │  │
│  │  • Database fixtures                                              │  │
│  │  • Redis fixtures                                                 │  │
│  │  • Auth fixtures                                                  │  │
│  │  • Task fixtures                                                  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Mock Services                                                    │  │
│  │  • External API mocks                                             │  │
│  │  • Database mocks                                                 │  │
│  │  • Cache mocks                                                    │  │
│  │  • Task queue mocks                                               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Test Helpers Layer                                                     │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Assertion Helpers                                                │  │
│  │  • Response assertions                                            │  │
│  │  • Schema validation                                              │  │
│  │  • Error format validation                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Data Factories                                                   │  │
│  │  • Test data generation                                           │  │
│  │  • Faker integration                                              │  │
│  │  • Model factories                                                │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Test Configuration                                               │  │
│  │  • Test-specific config                                           │  │
│  │  • Environment isolation                                          │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 TestClient (API Testing)

### 2.1. TestClient Implementation

```python
# ============================================
# TEST CLIENT FOR API TESTING
# ============================================

from typing import Optional, Dict, Any, List
from httpx import AsyncClient, Response
from pyapifw.core.application import ServiceRunner
from pyapifw.config.models import AppConfig
import asyncio

class TestClient:
    """Клиент для тестирования API без запуска сервера"""
    
    def __init__(
        self,
        app: ServiceRunner = None,
        config: AppConfig = None,
        base_url: str = "http://testserver",
        headers: Dict[str, str] = None
    ):
        self.app = app
        self.config = config or self._create_test_config()
        self.base_url = base_url
        self.default_headers = headers or {}
        self._client: Optional[AsyncClient] = None
        self._cookies: Dict[str, str] = {}
    
    def _create_test_config(self) -> AppConfig:
        """Создать конфигурацию для тестов"""
        return AppConfig(
            environment="test",
            debug=True,
            server={"port": 0},  # No real port
            database={"enabled": False},
            redis={"enabled": False},
            security={"jwt_secret": "test-secret-key-min-32-characters-long"},
        )
    
    async def __aenter__(self) -> "TestClient":
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.stop()
    
    async def start(self) -> None:
        """Запустить тестовое приложение"""
        if self.app:
            await self.app.initialize()
        
        self._client = AsyncClient(
            base_url=self.base_url,
            headers=self.default_headers,
            cookies=self._cookies,
            follow_redirects=True,
        )
    
    async def stop(self) -> None:
        """Остановить тестовое приложение"""
        if self._client:
            await self._client.aclose()
        
        if self.app:
            await self.app.shutdown()
    
    # HTTP Methods
    async def get(
        self,
        path: str,
        headers: Dict[str, str] = None,
        params: Dict[str, Any] = None,
        **kwargs
    ) -> Response:
        """GET request"""
        return await self._client.get(
            path,
            headers=self._merge_headers(headers),
            params=params,
            **kwargs
        )
    
    async def post(
        self,
        path: str,
        json: Dict[str, Any] = None,
        data: Dict[str, Any] = None,
        headers: Dict[str, str] = None,
        **kwargs
    ) -> Response:
        """POST request"""
        return await self._client.post(
            path,
            json=json,
            data=data,
            headers=self._merge_headers(headers),
            **kwargs
        )
    
    async def put(
        self,
        path: str,
        json: Dict[str, Any] = None,
        headers: Dict[str, str] = None,
        **kwargs
    ) -> Response:
        """PUT request"""
        return await self._client.put(
            path,
            json=json,
            headers=self._merge_headers(headers),
            **kwargs
        )
    
    async def patch(
        self,
        path: str,
        json: Dict[str, Any] = None,
        headers: Dict[str, str] = None,
        **kwargs
    ) -> Response:
        """PATCH request"""
        return await self._client.patch(
            path,
            json=json,
            headers=self._merge_headers(headers),
            **kwargs
        )
    
    async def delete(
        self,
        path: str,
        headers: Dict[str, str] = None,
        **kwargs
    ) -> Response:
        """DELETE request"""
        return await self._client.delete(
            path,
            headers=self._merge_headers(headers),
            **kwargs
        )
    
    # Authentication Helpers
    def set_auth_token(self, token: str) -> None:
        """Установить токен аутентификации"""
        self.default_headers["Authorization"] = f"Bearer {token}"
    
    def clear_auth_token(self) -> None:
        """Очистить токен аутентификации"""
        self.default_headers.pop("Authorization", None)
    
    # Cookie Helpers
    def set_cookie(self, name: str, value: str) -> None:
        """Установить cookie"""
        self._cookies[name] = value
    
    def clear_cookies(self) -> None:
        """Очистить все cookies"""
        self._cookies.clear()
    
    # Header Helpers
    def set_header(self, name: str, value: str) -> None:
        """Установить заголовок"""
        self.default_headers[name] = value
    
    def _merge_headers(self, headers: Dict[str, str] = None) -> Dict[str, str]:
        """Объединить заголовки"""
        merged = self.default_headers.copy()
        if headers:
            merged.update(headers)
        return merged
    
    # Response Helpers
    async def get_json(self, path: str, **kwargs) -> Dict:
        """GET request и вернуть JSON"""
        response = await self.get(path, **kwargs)
        return response.json()
    
    async def post_json(self, path: str, json: Dict, **kwargs) -> Dict:
        """POST request и вернуть JSON"""
        response = await self.post(path, json=json, **kwargs)
        return response.json()
```

### 2.2. WebSocket TestClient

```python
# ============================================
# WEBSOCKET TEST CLIENT
# ============================================

from contextlib import asynccontextmanager
from typing import AsyncGenerator

class WebSocketTestClient:
    """Клиент для тестирования WebSocket соединений"""
    
    def __init__(self, test_client: TestClient):
        self.test_client = test_client
    
    @asynccontextmanager
    async def connect(self, path: str) -> AsyncGenerator["WebSocketSession", None]:
        """Подключиться к WebSocket"""
        session = WebSocketSession(self.test_client, path)
        try:
            await session.connect()
            yield session
        finally:
            await session.close()


class WebSocketSession:
    """Сессия WebSocket для тестирования"""
    
    def __init__(self, test_client: TestClient, path: str):
        self.test_client = test_client
        self.path = path
        self._messages: List[Any] = []
    
    async def connect(self) -> None:
        """Установить соединение"""
        # Implementation depends on WebSocket library
        pass
    
    async def send(self, data: Any) -> None:
        """Отправить сообщение"""
        self._messages.append(data)
    
    async def receive(self) -> Any:
        """Получить сообщение"""
        # Implementation depends on WebSocket library
        pass
    
    async def receive_json(self) -> Dict:
        """Получить JSON сообщение"""
        data = await self.receive()
        import json
        return json.loads(data)
    
    async def close(self) -> None:
        """Закрыть соединение"""
        pass
```

### 2.3. Streaming TestClient

```python
# ============================================
# STREAMING TEST CLIENT
# ============================================

from typing import AsyncIterator

class StreamingTestClient:
    """Клиент для тестирования streaming endpoints"""
    
    def __init__(self, test_client: TestClient):
        self.test_client = test_client
    
    async def stream_sse(
        self,
        path: str,
        **kwargs
    ) -> AsyncIterator[Dict]:
        """Тестирование SSE stream"""
        async with self.test_client._client.stream("GET", path, **kwargs) as response:
            async for line in response.aiter_lines():
                if line.startswith("data:"):
                    import json
                    data = line[5:].strip()
                    yield json.loads(data)
    
    async def stream_websocket(
        self,
        path: str,
        **kwargs
    ) -> AsyncIterator[Dict]:
        """Тестирование WebSocket stream"""
        ws_client = WebSocketTestClient(self.test_client)
        async with ws_client.connect(path) as session:
            async for message in session:
                yield message
```

---

## 3. 🔧 Test Fixtures

### 3.1. Pytest Plugin Registration

```python
# ============================================
# PYTEST PLUGIN (conftest.py)
# ============================================

import pytest
from pyapifw.testing import TestClient, TestDatabase, TestRedis
from pyapifw.core.application import ServiceRunner
from pyapifw.config.models import AppConfig

@pytest.fixture(scope="session")
def event_loop():
    """Создать event loop для сессии"""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def test_config():
    """Конфигурация для тестов"""
    return AppConfig(
        environment="test",
        debug=True,
        server={"port": 0},
        database={
            "enabled": True,
            "url": "sqlite:///test.db",
            "echo": False,
        },
        redis={
            "enabled": True,
            "host": "localhost",
            "port": 6379,
            "db": 15,  # Test database
        },
        security={
            "jwt_secret": "test-secret-key-min-32-characters-long",
        },
    )


@pytest.fixture(scope="session")
def test_app(test_config):
    """Создать тестовое приложение"""
    app = ServiceRunner.from_config(test_config)
    yield app


@pytest.fixture
async def client(test_app):
    """TestClient fixture"""
    async with TestClient(app=test_app) as client:
        yield client


@pytest.fixture
async def test_db(test_config):
    """Test database fixture"""
    db = TestDatabase(test_config.database)
    await db.create()
    yield db
    await db.drop()


@pytest.fixture
async def test_redis(test_config):
    """Test Redis fixture"""
    redis = TestRedis(test_config.redis)
    await redis.flush()
    yield redis
    await redis.flush()


@pytest.fixture
def auth_token():
    """Сгенерировать тестовый JWT токен"""
    from pyapifw.testing import generate_test_token
    return generate_test_token(
        user_id="test-user-123",
        email="test@example.com",
        roles=["user"]
    )


@pytest.fixture
def admin_auth_token():
    """Сгенерировать тестовый JWT токен админа"""
    from pyapifw.testing import generate_test_token
    return generate_test_token(
        user_id="admin-user-123",
        email="admin@example.com",
        roles=["admin"]
    )


@pytest.fixture
def authenticated_client(client, auth_token):
    """TestClient с аутентификацией"""
    client.set_auth_token(auth_token)
    return client


@pytest.fixture
def admin_client(client, admin_auth_token):
    """TestClient с аутентификацией админа"""
    client.set_auth_token(admin_auth_token)
    return client
```

### 3.2. Database Test Fixtures

```python
# ============================================
# DATABASE TEST FIXTURES
# ============================================

from typing import AsyncGenerator, Type
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

class TestDatabase:
    """Утилиты для тестирования базы данных"""
    
    def __init__(self, config: dict):
        self.config = config
        self.engine = None
        self.session_factory = None
    
    async def create(self) -> None:
        """Создать тестовую базу данных"""
        self.engine = create_async_engine(
            self.config["url"],
            echo=self.config.get("echo", False),
        )
        
        # Create all tables
        async with self.engine.begin() as conn:
            from app.models import Base
            await conn.run_sync(Base.metadata.create_all)
        
        self.session_factory = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    async def drop(self) -> None:
        """Удалить тестовую базу данных"""
        async with self.engine.begin() as conn:
            from app.models import Base
            await conn.run_sync(Base.metadata.drop_all)
        
        await self.engine.dispose()
    
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """Создать сессию для теста"""
        async with self.session_factory() as session:
            yield session
            await session.rollback()  # Always rollback
    
    async def truncate_all(self) -> None:
        """Очистить все таблицы"""
        async with self.engine.begin() as conn:
            from app.models import Base
            for table in reversed(Base.metadata.sorted_tables):
                await conn.execute(table.delete())


@pytest.fixture
async def db_session(test_db):
    """Сессия базы данных для тестов"""
    async for session in test_db.session():
        yield session


@pytest.fixture
async def clean_db(test_db):
    """Очистить БД после каждого теста"""
    yield
    await test_db.truncate_all()
```

### 3.3. Redis Test Fixtures

```python
# ============================================
# REDIS TEST FIXTURES
# ============================================

from redis.asyncio import Redis

class TestRedis:
    """Утилиты для тестирования Redis"""
    
    def __init__(self, config: dict):
        self.config = config
        self.client: Redis = None
    
    async def connect(self) -> None:
        """Подключиться к Redis"""
        self.client = Redis(
            host=self.config["host"],
            port=self.config["port"],
            db=self.config.get("db", 15),
            decode_responses=True,
        )
    
    async def disconnect(self) -> None:
        """Отключиться от Redis"""
        if self.client:
            await self.client.close()
    
    async def flush(self) -> None:
        """Очистить тестовую базу Redis"""
        if self.client:
            await self.client.flushdb()
    
    async def get(self, key: str) -> str:
        """Получить значение из Redis"""
        return await self.client.get(key)
    
    async def set(self, key: str, value: str, ttl: int = None) -> None:
        """Установить значение в Redis"""
        if ttl:
            await self.client.setex(key, ttl, value)
        else:
            await self.client.set(key, value)


@pytest.fixture
async def redis_client(test_redis):
    """Redis клиент для тестов"""
    await test_redis.connect()
    yield test_redis.client
    await test_redis.disconnect()
```

### 3.4. Task System Test Fixtures

```python
# ============================================
# TASK SYSTEM TEST FIXTURES
# ============================================

class MockTaskWorker:
    """Мок воркера задач для тестирования"""
    
    def __init__(self):
        self.executed_tasks = []
        self.failed_tasks = []
    
    async def execute_task(self, task_name: str, args: list, kwargs: dict):
        """Выполнить задачу напрямую (без очереди)"""
        self.executed_tasks.append({
            "name": task_name,
            "args": args,
            "kwargs": kwargs
        })
    
    async def simulate_completion(self, task_id: str, result: dict):
        """Симулировать завершение задачи"""
        pass
    
    async def simulate_failure(self, task_id: str, error: str):
        """Симулировать ошибку задачи"""
        self.failed_tasks.append({
            "task_id": task_id,
            "error": error
        })


@pytest.fixture
def mock_worker():
    """Мок воркера для тестов"""
    return MockTaskWorker()


@pytest.fixture
def task_test_helper():
    """Утилиты для тестирования задач"""
    from pyapifw.testing import TaskTestHelper
    return TaskTestHelper()
```

---

## 4. 🎭 Mock Services

### 4.1. External API Mock

```python
# ============================================
# EXTERNAL API MOCK
# ============================================

from typing import Dict, Any, Optional
from unittest.mock import AsyncMock, MagicMock

class MockExternalAPI:
    """Мок для внешних API"""
    
    def __init__(self):
        self._responses: Dict[str, Any] = {}
        self._errors: Dict[str, Exception] = {}
        self._call_count: Dict[str, int] = {}
        self._calls: list = []
    
    def set_response(self, endpoint: str, response: Any, status_code: int = 200):
        """Установить ответ для endpoint"""
        self._responses[endpoint] = {"status": status_code, "data": response}
    
    def set_error(self, endpoint: str, error: Exception):
        """Установить ошибку для endpoint"""
        self._errors[endpoint] = error
    
    def reset(self):
        """Сбросить мок"""
        self._responses.clear()
        self._errors.clear()
        self._call_count.clear()
        self._calls.clear()
    
    async def request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Симулировать запрос к внешнему API"""
        self._calls.append({
            "method": method,
            "endpoint": endpoint,
            "kwargs": kwargs
        })
        
        self._call_count[endpoint] = self._call_count.get(endpoint, 0) + 1
        
        if endpoint in self._errors:
            raise self._errors[endpoint]
        
        if endpoint in self._responses:
            return self._responses[endpoint]
        
        # Default response
        return {"status": 200, "data": {}}
    
    def get_call_count(self, endpoint: str) -> int:
        """Получить количество вызовов endpoint"""
        return self._call_count.get(endpoint, 0)
    
    def get_calls(self) -> list:
        """Получить все вызовы"""
        return self._calls.copy()


@pytest.fixture
def mock_external_api():
    """Мок внешнего API для тестов"""
    return MockExternalAPI()
```

### 4.2. Email Service Mock

```python
# ============================================
# EMAIL SERVICE MOCK
# ============================================

class MockEmailService:
    """Мок сервиса отправки email"""
    
    def __init__(self):
        self.sent_emails = []
    
    async def send(
        self,
        to: str,
        subject: str,
        body: str,
        html: str = None
    ) -> dict:
        """Симулировать отправку email"""
        email = {
            "to": to,
            "subject": subject,
            "body": body,
            "html": html,
            "sent_at": datetime.utcnow().isoformat()
        }
        self.sent_emails.append(email)
        return {"status": "sent", "id": f"email-{len(self.sent_emails)}"}
    
    def get_sent_emails(self) -> list:
        """Получить все отправленные emails"""
        return self.sent_emails.copy()
    
    def clear(self) -> None:
        """Очистить историю"""
        self.sent_emails.clear()


@pytest.fixture
def mock_email():
    """Мок email сервиса"""
    return MockEmailService()
```

### 4.3. Payment Service Mock

```python
# ============================================
# PAYMENT SERVICE MOCK
# ============================================

class MockPaymentService:
    """Мок платежного сервиса"""
    
    def __init__(self):
        self.transactions = []
        self._should_fail = False
    
    def set_fail_mode(self, should_fail: bool):
        """Включить/выключить режим ошибок"""
        self._should_fail = should_fail
    
    async def create_payment(self, amount: float, currency: str, **kwargs) -> dict:
        """Симулировать создание платежа"""
        if self._should_fail:
            raise ExternalServiceError("Payment service unavailable")
        
        transaction = {
            "id": f"txn-{len(self.transactions) + 1}",
            "amount": amount,
            "currency": currency,
            "status": "completed",
            "created_at": datetime.utcnow().isoformat()
        }
        self.transactions.append(transaction)
        return transaction
    
    async def refund_payment(self, transaction_id: str) -> dict:
        """Симулировать возврат платежа"""
        return {
            "id": f"refund-{transaction_id}",
            "transaction_id": transaction_id,
            "status": "completed"
        }


@pytest.fixture
def mock_payment():
    """Мок платежного сервиса"""
    return MockPaymentService()
```

### 4.4. Storage Service Mock

```python
# ============================================
# STORAGE SERVICE MOCK
# ============================================

class MockStorageService:
    """Мок сервиса хранения файлов"""
    
    def __init__(self):
        self.files = {}
    
    async def upload(self, file_name: str, content: bytes) -> str:
        """Симулировать загрузку файла"""
        url = f"https://storage.example.com/files/{file_name}"
        self.files[file_name] = {
            "url": url,
            "size": len(content),
            "uploaded_at": datetime.utcnow().isoformat()
        }
        return url
    
    async def download(self, file_name: str) -> bytes:
        """Симулировать скачивание файла"""
        if file_name not in self.files:
            raise NotFoundError(resource="File", identifier=file_name)
        return b"file content"
    
    async def delete(self, file_name: str) -> None:
        """Симулировать удаление файла"""
        if file_name in self.files:
            del self.files[file_name]


@pytest.fixture
def mock_storage():
    """Мок storage сервиса"""
    return MockStorageService()
```

---

## 5. 📊 Assertion Helpers

### 5.1. Response Assertions

```python
# ============================================
# RESPONSE ASSERTION HELPERS
# ============================================

from httpx import Response
from typing import Optional, List, Dict, Any

class ResponseAssertions:
    """Хелперы для_assertions ответов"""
    
    @staticmethod
    def assert_status(response: Response, expected: int) -> None:
        """Проверить статус код"""
        assert response.status_code == expected, (
            f"Expected status {expected}, got {response.status_code}"
        )
    
    @staticmethod
    def assert_ok(response: Response) -> None:
        """Проверить успешный ответ (2xx)"""
        assert 200 <= response.status_code < 300, (
            f"Expected success status, got {response.status_code}"
        )
    
    @staticmethod
    def assert_created(response: Response) -> None:
        """Проверить статус 201 Created"""
        ResponseAssertions.assert_status(response, 201)
    
    @staticmethod
    def assert_no_content(response: Response) -> None:
        """Проверить статус 204 No Content"""
        ResponseAssertions.assert_status(response, 204)
    
    @staticmethod
    def assert_bad_request(response: Response) -> None:
        """Проверить статус 400 Bad Request"""
        ResponseAssertions.assert_status(response, 400)
    
    @staticmethod
    def assert_unauthorized(response: Response) -> None:
        """Проверить статус 401 Unauthorized"""
        ResponseAssertions.assert_status(response, 401)
    
    @staticmethod
    def assert_forbidden(response: Response) -> None:
        """Проверить статус 403 Forbidden"""
        ResponseAssertions.assert_status(response, 403)
    
    @staticmethod
    def assert_not_found(response: Response) -> None:
        """Проверить статус 404 Not Found"""
        ResponseAssertions.assert_status(response, 404)
    
    @staticmethod
    def assert_error(response: Response, code: str) -> None:
        """Проверить код ошибки в ответе"""
        data = response.json()
        assert "error" in data, "Response should contain 'error' key"
        assert data["error"]["code"] == code, (
            f"Expected error code {code}, got {data['error']['code']}"
        )
    
    @staticmethod
    def assert_validation_error(response: Response, fields: List[str] = None) -> None:
        """Проверить ошибку валидации"""
        ResponseAssertions.assert_status(response, 400)
        data = response.json()
        
        assert data["error"]["code"] == "VALIDATION_ERROR"
        
        if fields:
            error_fields = [d["field"] for d in data["error"]["details"]]
            for field in fields:
                assert field in error_fields, f"Expected error for field: {field}"
    
    @staticmethod
    def assert_json_schema(response: Response, schema: Dict) -> None:
        """Проверить соответствие JSON схеме"""
        import jsonschema
        data = response.json()
        jsonschema.validate(instance=data, schema=schema)
    
    @staticmethod
    def assert_header(response: Response, name: str, value: str) -> None:
        """Проверить заголовок"""
        assert name in response.headers, f"Header {name} not found"
        assert response.headers[name] == value, (
            f"Expected header {name}={value}, got {response.headers[name]}"
        )
    
    @staticmethod
    def assert_trace_id(response: Response) -> None:
        """Проверить наличие trace_id"""
        data = response.json()
        if "error" in data:
            assert "trace_id" in data["error"], "trace_id should be in error response"
        assert "X-Request-ID" in response.headers, "X-Request-ID header should be present"
```

### 5.2. Data Assertions

```python
# ============================================
# DATA ASSERTION HELPERS
# ============================================

class DataAssertions:
    """Хелперы для_assertions данных"""
    
    @staticmethod
    def assert_has_keys(data: Dict, keys: List[str]) -> None:
        """Проверить наличие ключей"""
        for key in keys:
            assert key in data, f"Key {key} not found in data"
    
    @staticmethod
    def assert_has_only_keys(data: Dict, keys: List[str]) -> None:
        """Проверить что есть только указанные ключи"""
        DataAssertions.assert_has_keys(data, keys)
        assert set(data.keys()) == set(keys), (
            f"Expected only keys {keys}, got {list(data.keys())}"
        )
    
    @staticmethod
    def assert_field_equals(data: Dict, field: str, value: Any) -> None:
        """Проверить значение поля"""
        assert field in data, f"Field {field} not found"
        assert data[field] == value, f"Expected {field}={value}, got {data[field]}"
    
    @staticmethod
    def assert_field_exists(data: Dict, field: str) -> None:
        """Проверить существование поля"""
        assert field in data, f"Field {field} not found"
    
    @staticmethod
    def assert_field_not_exists(data: Dict, field: str) -> None:
        """Проверить отсутствие поля"""
        assert field not in data, f"Field {field} should not exist"
    
    @staticmethod
    def assert_list_length(data: List, length: int) -> None:
        """Проверить длину списка"""
        assert len(data) == length, f"Expected length {length}, got {len(data)}"
    
    @staticmethod
    def assert_list_not_empty(data: List) -> None:
        """Проверить что список не пустой"""
        assert len(data) > 0, "List should not be empty"
    
    @staticmethod
    def assert_contains(data: List, item: Any) -> None:
        """Проверить что список содержит элемент"""
        assert item in data, f"Item {item} not found in list"
```

---

## 6. 🏭 Data Factories

### 6.1. Factory Base Class

```python
# ============================================
# DATA FACTORY BASE CLASS
# ============================================

from typing import Type, Dict, Any, Optional
from datetime import datetime, timedelta
import faker

class BaseFactory:
    """Базовый класс для фабрик данных"""
    
    fake = faker.Faker()
    fake.seed_instance(0)  # Reproducible tests
    
    @classmethod
    def build(cls, **overrides) -> Dict[str, Any]:
        """Создать словарь данных"""
        data = cls._base_data()
        data.update(overrides)
        return data
    
    @classmethod
    def create(cls, **overrides) -> Any:
        """Создать объект модели"""
        data = cls.build(**overrides)
        return cls._model_class(**data)
    
    @classmethod
    def create_batch(cls, count: int, **overrides) -> list:
        """Создать несколько объектов"""
        return [cls.create(**overrides) for _ in range(count)]
    
    @classmethod
    def _base_data(cls) -> Dict[str, Any]:
        """Базовые данные (переопределить в подклассах)"""
        raise NotImplementedError


class UserFactory(BaseFactory):
    """Фабрика для создания пользователей"""
    
    _model_class = None  # Set to your User model
    
    @classmethod
    def _base_data(cls) -> Dict[str, Any]:
        return {
            "email": cls.fake.email(),
            "password": "Password123!",
            "username": cls.fake.user_name(),
            "full_name": cls.fake.name(),
            "role": "user",
            "is_active": True,
        }
    
    @classmethod
    def admin(cls, **overrides) -> Dict[str, Any]:
        """Создать админа"""
        return cls.build(role="admin", **overrides)
    
    @classmethod
    def inactive(cls, **overrides) -> Dict[str, Any]:
        """Создать неактивного пользователя"""
        return cls.build(is_active=False, **overrides)


class ProductFactory(BaseFactory):
    """Фабрика для создания продуктов"""
    
    _model_class = None
    
    @classmethod
    def _base_data(cls) -> Dict[str, Any]:
        return {
            "name": cls.fake.catch_phrase(),
            "description": cls.fake.text(max_nb_chars=200),
            "price": round(cls.fake.pyfloat(min_value=1, max_value=1000), 2),
            "sku": cls.fake.ean13(),
            "stock": cls.fake.random_int(min=0, max=100),
        }
    
    @classmethod
    def out_of_stock(cls, **overrides) -> Dict[str, Any]:
        """Создать продукт без stock"""
        return cls.build(stock=0, **overrides)


class OrderFactory(BaseFactory):
    """Фабрика для создания заказов"""
    
    _model_class = None
    
    @classmethod
    def _base_data(cls) -> Dict[str, Any]:
        return {
            "user_id": cls.fake.uuid4(),
            "status": "pending",
            "total": round(cls.fake.pyfloat(min_value=10, max_value=5000), 2),
            "items": [],
            "created_at": datetime.utcnow() - timedelta(days=cls.fake.random_int(0, 30)),
        }
    
    @classmethod
    def completed(cls, **overrides) -> Dict[str, Any]:
        """Создать завершённый заказ"""
        return cls.build(status="completed", **overrides)
    
    @classmethod
    def cancelled(cls, **overrides) -> Dict[str, Any]:
        """Создать отменённый заказ"""
        return cls.build(status="cancelled", **overrides)
```

### 6.2. Factory Fixtures

```python
# ============================================
# FACTORY FIXTURES
# ============================================

@pytest.fixture
def user_factory():
    """Фабрика пользователей"""
    return UserFactory


@pytest.fixture
def product_factory():
    """Фабрика продуктов"""
    return ProductFactory


@pytest.fixture
def order_factory():
    """Фабрика заказов"""
    return OrderFactory


@pytest.fixture
def test_user(user_factory, db_session):
    """Создать тестового пользователя в БД"""
    from app.models import User
    user_data = user_factory.build()
    user = User(**user_data)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user
```

---

## 7. 📁 Структура Модуля Testing

```
pyapifw/testing/
├── __init__.py                 # Публичный API
├── client/
│   ├── __init__.py
│   ├── http.py                 # TestClient
│   ├── websocket.py            # WebSocketTestClient
│   └── streaming.py            # StreamingTestClient
├── fixtures/
│   ├── __init__.py
│   ├── conftest.py             # Pytest fixtures
│   ├── database.py             # Database fixtures
│   ├── redis.py                # Redis fixtures
│   ├── auth.py                 # Auth fixtures
│   └── tasks.py                # Task fixtures
├── mocks/
│   ├── __init__.py
│   ├── external_api.py         # External API mock
│   ├── email.py                # Email service mock
│   ├── payment.py              # Payment service mock
│   └── storage.py              # Storage service mock
├── assertions/
│   ├── __init__.py
│   ├── response.py             # Response assertions
│   └── data.py                 # Data assertions
├── factories/
│   ├── __init__.py
│   ├── base.py                 # BaseFactory
│   ├── user.py                 # UserFactory
│   ├── product.py              # ProductFactory
│   └── order.py                # OrderFactory
├── utils/
│   ├── __init__.py
│   ├── tokens.py               # Token generation
│   ├── data.py                 # Data utilities
│   └── time.py                 # Time utilities
└── pytest_plugin.py            # Pytest plugin registration
```

---

## 8. ⚙️ Конфигурация Testing

```yaml
# config.test.yaml
testing:
  # Database
  database:
    enabled: true
    url: "sqlite:///test.db"
    echo: false
    auto_rollback: true  # Always rollback after test
  
  # Redis
  redis:
    enabled: true
    host: "localhost"
    port: 6379
    db: 15  # Test database
  
  # Test isolation
  isolation:
    transaction_per_test: true
    flush_redis_per_test: true
    mock_external_services: true
  
  # Coverage
  coverage:
    enabled: true
    source: ["app"]
    omit: ["*/tests/*", "*/migrations/*"]
    fail_under: 80
  
  # Parallel execution
  parallel:
    enabled: false
    workers: 4
  
  # Reporting
  reporting:
    junit_xml: "test-results.xml"
    html_report: "htmlcov/"
```

---

## 9. 🧪 Примеры Тестов

### 9.1. Unit Test Example

```python
# ============================================
# UNIT TEST EXAMPLE
# ============================================

import pytest
from app.services import UserService
from app.schemas import UserCreateSchema

class TestUserService:
    
    @pytest.mark.asyncio
    async def test_create_user(self, db_session, user_factory):
        """Тест создания пользователя"""
        service = UserService(db_session)
        user_data = user_factory.build()
        
        user = await service.create(UserCreateSchema(**user_data))
        
        assert user.email == user_data["email"]
        assert user.username == user_data["username"]
        assert user.id is not None
    
    @pytest.mark.asyncio
    async def test_create_duplicate_email(self, db_session, user_factory):
        """Тест создания пользователя с дублирующимся email"""
        service = UserService(db_session)
        user_data = user_factory.build()
        
        # Create first user
        await service.create(UserCreateSchema(**user_data))
        
        # Try to create duplicate
        with pytest.raises(ConflictError):
            await service.create(UserCreateSchema(**user_data))
    
    @pytest.mark.asyncio
    async def test_get_user_by_id(self, db_session, user_factory, test_user):
        """Тест получения пользователя по ID"""
        service = UserService(db_session)
        
        user = await service.get_by_id(test_user.id)
        
        assert user.id == test_user.id
        assert user.email == test_user.email
```

### 9.2. Integration Test Example

```python
# ============================================
# INTEGRATION TEST EXAMPLE
# ============================================

import pytest
from pyapifw.testing import TestClient, ResponseAssertions

class TestUserAPI:
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, client: TestClient, user_factory):
        """Тест успешного создания пользователя"""
        user_data = user_factory.build()
        
        response = await client.post("/api/v1/users", json=user_data)
        
        ResponseAssertions.assert_created(response)
        
        data = response.json()
        assert data["email"] == user_data["email"]
        assert "id" in data
        ResponseAssertions.assert_trace_id(response)
    
    @pytest.mark.asyncio
    async def test_create_user_validation_error(self, client: TestClient):
        """Тест ошибки валидации при создании"""
        response = await client.post("/api/v1/users", json={
            "email": "invalid",
            "password": "weak"
        })
        
        ResponseAssertions.assert_validation_error(
            response,
            fields=["email", "password"]
        )
    
    @pytest.mark.asyncio
    async def test_get_user_authenticated(
        self,
        authenticated_client: TestClient,
        test_user
    ):
        """Тест получения пользователя с аутентификацией"""
        response = await authenticated_client.get(f"/api/v1/users/{test_user.id}")
        
        ResponseAssertions.assert_ok(response)
        
        data = response.json()
        assert data["id"] == test_user.id
    
    @pytest.mark.asyncio
    async def test_get_user_unauthenticated(self, client: TestClient, test_user):
        """Тест получения пользователя без аутентификации"""
        response = await client.get(f"/api/v1/users/{test_user.id}")
        
        ResponseAssertions.assert_unauthorized(response)
    
    @pytest.mark.asyncio
    async def test_delete_user_admin_only(
        self,
        admin_client: TestClient,
        authenticated_client: TestClient,
        test_user
    ):
        """Тест удаления пользователя (только админ)"""
        # Admin can delete
        response = await admin_client.delete(f"/api/v1/users/{test_user.id}")
        ResponseAssertions.assert_no_content(response)
        
        # Regular user cannot delete
        response = await authenticated_client.delete(f"/api/v1/users/{test_user.id}")
        ResponseAssertions.assert_forbidden(response)
```

### 9.3. Task Test Example

```python
# ============================================
# TASK TEST EXAMPLE
# ============================================

import pytest
from pyapifw.testing import TestClient, MockTaskWorker

class TestTaskAPI:
    
    @pytest.mark.asyncio
    async def test_submit_task(self, client: TestClient):
        """Тест отправки задачи"""
        response = await client.post("/api/v1/tasks/export_users", json={
            "kwargs": {"format": "csv"}
        })
        
        ResponseAssertions.assert_status(response, 202)
        
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "queued"
    
    @pytest.mark.asyncio
    async def test_task_execution(
        self,
        client: TestClient,
        mock_worker: MockTaskWorker
    ):
        """Тест выполнения задачи"""
        # Submit task
        submit_response = await client.post("/api/v1/tasks/export_users", json={})
        task_id = submit_response.json()["task_id"]
        
        # Execute with mock worker
        await mock_worker.execute_task("export_users", [], {"format": "csv"})
        
        # Check status
        status_response = await client.get(f"/api/v1/tasks/{task_id}")
        assert status_response.json()["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_task_cancellation(self, client: TestClient):
        """Тест отмены задачи"""
        # Submit task
        submit_response = await client.post("/api/v1/tasks/export_users", json={})
        task_id = submit_response.json()["task_id"]
        
        # Cancel
        cancel_response = await client.delete(f"/api/v1/tasks/{task_id}")
        ResponseAssertions.assert_status(cancel_response, 204)
        
        # Verify cancelled
        status_response = await client.get(f"/api/v1/tasks/{task_id}")
        assert status_response.json()["status"] == "cancelled"
```

---

## 10. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Медленные тесты** | Параллельное выполнение, mock внешних сервисов |
| **Неизолированные тесты** | Transaction per test, flush Redis между тестами |
| **Flaky тесты** | Фиксированные seed для Faker, стабильные моки |
| **Сложная настройка** | Готовые fixtures, auto-discovery |
| **Покрытие кода** | Coverage reporting, fail_under threshold |
| **Тестовые данные** | Factories с overrides, reusable fixtures |

---

## 11. ✅ Чеклист Готовности Testing Framework

- [ ] TestClient (HTTP, WebSocket, Streaming)
- [ ] Pytest plugin с fixtures
- [ ] Database test fixtures
- [ ] Redis test fixtures
- [ ] Auth fixtures (tokens)
- [ ] Task system fixtures
- [ ] Mock services (External API, Email, Payment, Storage)
- [ ] Response assertions
- [ ] Data assertions
- [ ] Data factories (User, Product, Order)
- [ ] Token generation utilities
- [ ] Test configuration
- [ ] Example tests (Unit, Integration, Task)
- [ ] Coverage reporting
- [ ] Документация API

---

## 12. 📝 Финальные Следующие Шаги

Testing Framework спроектирован. Все основные компоненты фреймворка теперь спроектированы:

1. ✅ Core & DI System
2. ✅ Decorator System
3. ✅ Middleware Pipeline
4. ✅ REST Adapter
5. ✅ Validation Layer
6. ✅ Task System
7. ✅ Configuration System
8. ✅ Error Handling System
9. ✅ Testing Framework

