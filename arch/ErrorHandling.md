# 🚨 Детальное Проектирование: Error Handling System (Global Exception Handlers + Recovery)

Error Handling System — это **система безопасности и стабильности** фреймворка. Обеспечивает единообразную обработку ошибок, логирование, восстановление и информативные ответы клиенту.

---

## 1. 📐 Архитектура Error Handling System

```
┌─────────────────────────────────────────────────────────────────────────┐
│                  ERROR HANDLING SYSTEM ARCHITECTURE                     │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Exception Layer (Raised by Code)                                       │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Framework Exceptions                                             │  │
│  │  • ValidationError                                                │  │
│  │  • AuthenticationError                                            │  │
│  │  • AuthorizationError                                             │  │
│  │  • NotFoundError                                                  │  │
│  │  • RateLimitError                                                 │  │
│  │  • InternalError                                                  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Custom Application Exceptions                                    │  │
│  │  • BusinessRuleException                                          │  │
│  │  • ResourceConflictException                                      │  │
│  │  • ExternalServiceException                                       │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Exception Handler Registry                                             │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Handler Mapping                                                  │  │
│  │  • Exception Type → Handler Function                              │  │
│  │  • Priority ordering                                              │  │
│  │  • Fallback handler                                               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Global Exception Handler                                               │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Exception Capture                                                │  │
│  │  • Catch all unhandled exceptions                                 │  │
│  │  • Extract context (request, user, trace)                         │  │
│  │  • Classify error severity                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Error Processing                                                 │  │
│  │  • Log error (structured)                                         │  │
│  │  • Send to error tracking (Sentry, etc.)                          │  │
│  │  • Trigger alerts (if critical)                                   │  │
│  │  • Apply recovery strategy                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Response Formatting                                              │  │
│  │  • Protocol-specific translation                                  │  │
│  │  • Unified error format                                           │  │
│  │  • Security filtering (no sensitive data)                         │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Error Response (Client)                                                │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  REST: HTTP Status + JSON Body                                    │  │
│  │  GraphQL: errors array + extensions                               │  │
│  │  gRPC: Status Code + ErrorInfo                                    │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 Exception Hierarchy

### 2.1. Base Exception Classes

```python
# ============================================
# EXCEPTION HIERARCHY
# ============================================

from typing import Optional, Dict, Any, List
from datetime import datetime
import traceback

class ApiError(Exception):
    """Базовый класс всех API ошибок"""
    
    def __init__(
        self,
        message: str,
        code: str,
        status_code: int = 500,
        details: Optional[List[Dict]] = None,
        documentation_url: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
        internal_data: Optional[Dict] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []
        self.documentation_url = documentation_url
        self.headers = headers or {}
        self.internal_data = internal_data or {}
        self.timestamp = datetime.utcnow()
        self.trace_id: Optional[str] = None
        
        super().__init__(self.message)
    
    def to_dict(self, include_internal: bool = False) -> Dict:
        """Конвертировать в словарь для ответа"""
        data = {
            "error": {
                "code": self.code,
                "message": self.message,
                "type": self.__class__.__name__.lower(),
                "timestamp": self.timestamp.isoformat(),
                "trace_id": self.trace_id,
            }
        }
        
        if self.details:
            data["error"]["details"] = self.details
        
        if self.documentation_url:
            data["error"]["documentation_url"] = self.documentation_url
        
        if include_internal and self.internal_data:
            data["error"]["internal"] = self.internal_data
        
        return data
    
    def to_log_dict(self) -> Dict:
        """Конвертировать для логирования"""
        return {
            "error_type": self.__class__.__name__,
            "error_code": self.code,
            "error_message": self.message,
            "status_code": self.status_code,
            "details": self.details,
            "trace_id": self.trace_id,
            "timestamp": self.timestamp.isoformat(),
        }


class ClientError(ApiError):
    """Базовый класс ошибок клиента (4xx)"""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message=message, status_code=400, **kwargs)


class ServerError(ApiError):
    """Базовый класс ошибок сервера (5xx)"""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message=message, status_code=500, **kwargs)
```

### 2.2. Specific Exception Classes

```python
# ============================================
# SPECIFIC EXCEPTION CLASSES
# ============================================

class ValidationError(ClientError):
    """Ошибка валидации данных (400)"""
    
    def __init__(
        self,
        message: str = "Validation failed",
        details: Optional[List[Dict]] = None
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=400,
            details=details,
            documentation_url="https://docs.example.com/errors/validation"
        )


class AuthenticationError(ClientError):
    """Ошибка аутентификации (401)"""
    
    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            status_code=401,
            headers={"WWW-Authenticate": "Bearer"},
            documentation_url="https://docs.example.com/errors/auth"
        )


class AuthorizationError(ClientError):
    """Ошибка авторизации (403)"""
    
    def __init__(self, message: str = "Access denied", required_permissions: List[str] = None):
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            status_code=403,
            details=[{"required_permissions": required_permissions}] if required_permissions else None,
            documentation_url="https://docs.example.com/errors/authz"
        )


class NotFoundError(ClientError):
    """Ресурс не найден (404)"""
    
    def __init__(self, resource: str = "Resource", identifier: str = None):
        message = f"{resource} not found"
        if identifier:
            message += f": {identifier}"
        
        super().__init__(
            message=message,
            code="NOT_FOUND_ERROR",
            status_code=404,
            details=[{"resource": resource, "identifier": identifier}] if identifier else None,
            documentation_url="https://docs.example.com/errors/not-found"
        )


class ConflictError(ClientError):
    """Конфликт ресурсов (409)"""
    
    def __init__(self, message: str = "Resource conflict", conflict_type: str = None):
        super().__init__(
            message=message,
            code="CONFLICT_ERROR",
            status_code=409,
            details=[{"conflict_type": conflict_type}] if conflict_type else None,
            documentation_url="https://docs.example.com/errors/conflict"
        )


class RateLimitError(ClientError):
    """Превышен лимит запросов (429)"""
    
    def __init__(self, retry_after: int = 60, limit: str = None):
        super().__init__(
            message="Rate limit exceeded",
            code="RATE_LIMIT_ERROR",
            status_code=429,
            details=[{"retry_after": retry_after, "limit": limit}],
            headers={"Retry-After": str(retry_after)},
            documentation_url="https://docs.example.com/errors/rate-limit"
        )


class BadRequestError(ClientError):
    """Некорректный запрос (400)"""
    
    def __init__(self, message: str = "Bad request"):
        super().__init__(
            message=message,
            code="BAD_REQUEST_ERROR",
            status_code=400,
            documentation_url="https://docs.example.com/errors/bad-request"
        )


class UnprocessableEntityError(ClientError):
    """Необрабатываемая сущность (422)"""
    
    def __init__(self, message: str = "Unprocessable entity"):
        super().__init__(
            message=message,
            code="UNPROCESSABLE_ENTITY_ERROR",
            status_code=422,
            documentation_url="https://docs.example.com/errors/unprocessable"
        )


class InternalError(ServerError):
    """Внутренняя ошибка сервера (500)"""
    
    def __init__(
        self,
        message: str = "Internal server error",
        error_id: str = None
    ):
        super().__init__(
            message=message,
            code="INTERNAL_ERROR",
            status_code=500,
            details=[{"error_id": error_id}] if error_id else None,
            documentation_url="https://docs.example.com/errors/internal"
        )


class ServiceUnavailableError(ServerError):
    """Сервис недоступен (503)"""
    
    def __init__(self, message: str = "Service unavailable", retry_after: int = 60):
        super().__init__(
            message=message,
            code="SERVICE_UNAVAILABLE_ERROR",
            status_code=503,
            headers={"Retry-After": str(retry_after)},
            documentation_url="https://docs.example.com/errors/unavailable"
        )


class TimeoutError(ServerError):
    """Таймаут запроса (504)"""
    
    def __init__(self, message: str = "Request timeout"):
        super().__init__(
            message=message,
            code="TIMEOUT_ERROR",
            status_code=504,
            documentation_url="https://docs.example.com/errors/timeout"
        )


class ExternalServiceError(ServerError):
    """Ошибка внешнего сервиса (502)"""
    
    def __init__(self, service_name: str = "External service", message: str = None):
        super().__init__(
            message=message or f"{service_name} error",
            code="EXTERNAL_SERVICE_ERROR",
            status_code=502,
            details=[{"service": service_name}],
            documentation_url="https://docs.example.com/errors/external"
        )
```

### 2.3. Custom Application Exceptions

```python
# ============================================
# CUSTOM APPLICATION EXCEPTIONS
# ============================================

class BusinessRuleError(ClientError):
    """Нарушение бизнес-правила"""
    
    def __init__(self, rule: str, message: str = None):
        super().__init__(
            message=message or f"Business rule violated: {rule}",
            code="BUSINESS_RULE_ERROR",
            status_code=400,
            details=[{"rule": rule}]
        )


class ResourceLockedError(ClientError):
    """Ресурс заблокирован"""
    
    def __init__(self, resource: str, identifier: str, lock_holder: str = None):
        super().__init__(
            message=f"Resource {resource} is locked",
            code="RESOURCE_LOCKED_ERROR",
            status_code=423,
            details=[
                {"resource": resource, "identifier": identifier, "lock_holder": lock_holder}
            ]
        )


class DuplicateEntryError(ConflictError):
    """Дублирующаяся запись"""
    
    def __init__(self, field: str, value: str):
        super().__init__(
            message=f"Duplicate entry for {field}",
            conflict_type="duplicate_entry",
            details=[{"field": field, "value": value}]
        )


class InvalidStateError(ClientError):
    """Неверное состояние ресурса"""
    
    def __init__(self, resource: str, current_state: str, expected_state: str):
        super().__init__(
            message=f"Invalid state for {resource}",
            code="INVALID_STATE_ERROR",
            status_code=400,
            details=[
                {"resource": resource, "current_state": current_state, "expected_state": expected_state}
            ]
        )


class QuotaExceededError(ClientError):
    """Превышена квота"""
    
    def __init__(self, quota_type: str, limit: int, current: int):
        super().__init__(
            message=f"Quota exceeded for {quota_type}",
            code="QUOTA_EXCEEDED_ERROR",
            status_code=403,
            details=[
                {"quota_type": quota_type, "limit": limit, "current": current}
            ]
        )
```

---

## 3. 🔄 Global Exception Handler

### 3.1. Exception Handler Registry

```python
# ============================================
# EXCEPTION HANDLER REGISTRY
# ============================================

from typing import Dict, Type, Callable, Any, Optional
from functools import wraps

class ExceptionHandlerRegistry:
    """Реестр обработчиков исключений"""
    
    def __init__(self):
        self._handlers: Dict[Type[Exception], Callable] = {}
        self._fallback_handler: Optional[Callable] = None
    
    def register(
        self,
        exception_type: Type[Exception],
        handler: Callable = None
    ) -> Callable:
        """Зарегистрировать обработчик исключения"""
        
        def decorator(func: Callable) -> Callable:
            self._handlers[exception_type] = func
            return func
        
        if handler:
            self._handlers[exception_type] = handler
            return handler
        
        return decorator
    
    def register_fallback(self, handler: Callable) -> None:
        """Зарегистрировать fallback обработчик"""
        self._fallback_handler = handler
    
    def get_handler(self, exception: Exception) -> Optional[Callable]:
        """Получить обработчик для исключения"""
        
        # Try exact match
        if type(exception) in self._handlers:
            return self._handlers[type(exception)]
        
        # Try parent classes (MRO)
        for cls in type(exception).__mro__:
            if cls in self._handlers:
                return self._handlers[cls]
        
        # Fallback
        return self._fallback_handler
    
    def get_all_handlers(self) -> Dict[Type[Exception], Callable]:
        """Получить все зарегистрированные обработчики"""
        return self._handlers.copy()


# Global registry instance
exception_registry = ExceptionHandlerRegistry()
```

### 3.2. Global Exception Handler Middleware

```python
# ============================================
# GLOBAL EXCEPTION HANDLER
# ============================================

from pyapifw.context import context
from pyapifw.config.models import AppConfig
import logging

class GlobalExceptionHandler:
    """Глобальный обработчик исключений"""
    
    def __init__(
        self,
        config: AppConfig,
        registry: ExceptionHandlerRegistry = None
    ):
        self.config = config
        self.registry = registry or exception_registry
        self.logger = logging.getLogger("pyapifw.errors")
        
        # Register default handlers
        self._register_default_handlers()
    
    def _register_default_handlers(self):
        """Зарегистрировать обработчики по умолчанию"""
        
        @self.registry.register(ValidationError)
        async def handle_validation_error(exc: ValidationError):
            return self._create_error_response(exc)
        
        @self.registry.register(AuthenticationError)
        async def handle_auth_error(exc: AuthenticationError):
            return self._create_error_response(exc)
        
        @self.registry.register(AuthorizationError)
        async def handle_authz_error(exc: AuthorizationError):
            return self._create_error_response(exc)
        
        @self.registry.register(NotFoundError)
        async def handle_not_found_error(exc: NotFoundError):
            return self._create_error_response(exc)
        
        @self.registry.register(RateLimitError)
        async def handle_rate_limit_error(exc: RateLimitError):
            return self._create_error_response(exc)
        
        @self.registry.register(InternalError)
        async def handle_internal_error(exc: InternalError):
            await self._log_error(exc, level="ERROR")
            await self._send_alert(exc)
            return self._create_error_response(exc)
        
        @self.registry.register_fallback
        async def handle_unexpected_error(exc: Exception):
            # Wrap unexpected errors
            wrapped = InternalError(
                message="An unexpected error occurred",
                error_id=self._generate_error_id()
            )
            wrapped.internal_data = {
                "original_exception": str(exc),
                "exception_type": type(exc).__name__,
            }
            
            await self._log_error(wrapped, level="CRITICAL", exc_info=exc)
            await self._send_alert(wrapped)
            
            return self._create_error_response(wrapped)
    
    async def handle_exception(
        self,
        request: Any,
        exc: Exception
    ) -> Any:
        """Обработать исключение и вернуть ответ"""
        
        # Get handler from registry
        handler = self.registry.get_handler(exc)
        
        if handler:
            return await handler(exc)
        
        # Fallback
        return await self.registry._fallback_handler(exc)
    
    def _create_error_response(self, error: ApiError) -> Dict:
        """Создать ответ с ошибкой"""
        
        # Add trace_id from context
        if context.request:
            error.trace_id = context.request.id
        
        # Filter sensitive data in production
        if self.config.is_production:
            error.internal_data = {}
        
        return error.to_dict(include_internal=self.config.debug)
    
    async def _log_error(
        self,
        error: ApiError,
        level: str = "ERROR",
        exc_info: Exception = None
    ) -> None:
        """Логировать ошибку"""
        
        log_data = error.to_log_dict()
        log_data["request"] = {
            "method": context.request.method if context.request else None,
            "path": context.request.path if context.request else None,
            "client_ip": context.request.client_ip if context.request else None,
        }
        
        if context.user:
            log_data["user"] = {
                "id": context.user.id,
                "email": context.user.email,
            }
        
        getattr(self.logger, level.lower())(
            f"Error: {error.code}",
            extra=log_data,
            exc_info=exc
        )
    
    async def _send_alert(self, error: ApiError) -> None:
        """Отправить алерт для критических ошибок"""
        
        # Only for 5xx errors
        if error.status_code < 500:
            return
        
        # Check if alerting is enabled
        if not self.config.features.get("error_alerting", False):
            return
        
        # Send to alerting service (Sentry, PagerDuty, etc.)
        # Implementation depends on alerting provider
        pass
    
    def _generate_error_id(self) -> str:
        """Сгенерировать уникальный ID ошибки"""
        import uuid
        return f"err-{uuid.uuid4().hex[:12]}"
```

### 3.3. Protocol-Specific Error Translation

```python
# ============================================
# PROTOCOL ERROR TRANSLATORS
# ============================================

class RESTErrorTranslator:
    """Переводчик ошибок для REST (HTTP)"""
    
    @staticmethod
    def translate(error: ApiError) -> dict:
        """Конвертировать ошибку в HTTP ответ"""
        return {
            "status_code": error.status_code,
            "content": error.to_dict(),
            "headers": error.headers,
        }


class GraphQLErrorTranslator:
    """Переводчик ошибок для GraphQL"""
    
    @staticmethod
    def translate(error: ApiError) -> dict:
        """Конвертировать ошибку в GraphQL формат"""
        from graphql import GraphQLError
        
        return GraphQLError(
            message=error.message,
            extensions={
                "code": error.code,
                "type": error.__class__.__name__.lower(),
                "timestamp": error.timestamp.isoformat(),
                "trace_id": error.trace_id,
                "details": error.details,
                "documentation_url": error.documentation_url,
            }
        )


class GRPCErrorTranslator:
    """Переводчик ошибок для gRPC"""
    
    @staticmethod
    def translate(error: ApiError) -> tuple:
        """Конвертировать ошибку в gRPC статус"""
        import grpc
        from grpc_status import rpc_status
        from google.rpc import error_details_pb2
        
        # Map to gRPC status code
        status_code_map = {
            400: grpc.StatusCode.INVALID_ARGUMENT,
            401: grpc.StatusCode.UNAUTHENTICATED,
            403: grpc.StatusCode.PERMISSION_DENIED,
            404: grpc.StatusCode.NOT_FOUND,
            409: grpc.StatusCode.ALREADY_EXISTS,
            429: grpc.StatusCode.RESOURCE_EXHAUSTED,
            500: grpc.StatusCode.INTERNAL,
            503: grpc.StatusCode.UNAVAILABLE,
            504: grpc.StatusCode.DEADLINE_EXCEEDED,
        }
        
        grpc_code = status_code_map.get(error.status_code, grpc.StatusCode.INTERNAL)
        
        # Create error info
        error_info = error_details_pb2.ErrorInfo(
            reason=error.code,
            domain="pyapifw",
            metadata={
                "trace_id": error.trace_id or "",
                "timestamp": error.timestamp.isoformat(),
            }
        )
        
        return grpc_code, error.details, error_info
```

---

## 4. 🛡 Recovery Strategies

### 4.1. Recovery Strategy Interface

```python
# ============================================
# RECOVERY STRATEGY INTERFACE
# ============================================

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from enum import Enum

class RecoveryAction(str, Enum):
    RETRY = "retry"
    FALLBACK = "fallback"
    CIRCUIT_BREAK = "circuit_break"
    DEGRADE = "degrade"
    ABORT = "abort"


class RecoveryStrategy(ABC):
    """Интерфейс стратегии восстановления"""
    
    @abstractmethod
    async def should_retry(self, error: ApiError, attempt: int) -> bool:
        """Определить нужно ли повторять"""
        pass
    
    @abstractmethod
    async def get_delay(self, attempt: int) -> float:
        """Получить задержку перед повтором"""
        pass
    
    @abstractmethod
    async def get_action(self, error: ApiError) -> RecoveryAction:
        """Получить действие восстановления"""
        pass


class RetryStrategy(RecoveryStrategy):
    """Стратегия повторных попыток"""
    
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential: bool = True,
        retryable_errors: list = None
    ):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential = exponential
        self.retryable_errors = retryable_errors or [
            "SERVICE_UNAVAILABLE_ERROR",
            "TIMEOUT_ERROR",
            "EXTERNAL_SERVICE_ERROR",
        ]
    
    async def should_retry(self, error: ApiError, attempt: int) -> bool:
        if attempt >= self.max_retries:
            return False
        
        if error.code not in self.retryable_errors:
            return False
        
        return True
    
    async def get_delay(self, attempt: int) -> float:
        if self.exponential:
            delay = self.base_delay * (2 ** attempt)
        else:
            delay = self.base_delay
        
        return min(delay, self.max_delay)
    
    async def get_action(self, error: ApiError) -> RecoveryAction:
        return RecoveryAction.RETRY


class CircuitBreakerStrategy(RecoveryStrategy):
    """Стратегия Circuit Breaker"""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 30.0,
        half_open_requests: int = 3
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_requests = half_open_requests
        
        self._failures = 0
        self._last_failure_time: Optional[float] = None
        self._state = "closed"  # closed, open, half-open
        self._half_open_successes = 0
    
    async def should_retry(self, error: ApiError, attempt: int) -> bool:
        return self._state != "open"
    
    async def get_delay(self, attempt: int) -> float:
        if self._state == "open":
            return self.recovery_timeout
        return 0
    
    async def get_action(self, error: ApiError) -> RecoveryAction:
        if self._state == "open":
            return RecoveryAction.CIRCUIT_BREAK
        
        if error.status_code >= 500:
            self._failures += 1
            self._last_failure_time = asyncio.get_event_loop().time()
            
            if self._failures >= self.failure_threshold:
                self._state = "open"
                return RecoveryAction.CIRCUIT_BREAK
        
        return RecoveryAction.RETRY
    
    async def record_success(self) -> None:
        """Записать успешный запрос"""
        if self._state == "half-open":
            self._half_open_successes += 1
            
            if self._half_open_successes >= self.half_open_requests:
                self._state = "closed"
                self._failures = 0
                self._half_open_successes = 0
        
        elif self._state == "closed":
            self._failures = max(0, self._failures - 1)
    
    async def check_state(self) -> None:
        """Проверить и обновить состояние"""
        if self._state == "open" and self._last_failure_time:
            elapsed = asyncio.get_event_loop().time() - self._last_failure_time
            
            if elapsed >= self.recovery_timeout:
                self._state = "half-open"
                self._half_open_successes = 0


class FallbackStrategy(RecoveryStrategy):
    """Стратегия fallback (резервный вариант)"""
    
    def __init__(self, fallback_function: callable = None, fallback_value: Any = None):
        self.fallback_function = fallback_function
        self.fallback_value = fallback_value
    
    async def should_retry(self, error: ApiError, attempt: int) -> bool:
        return False  # No retry, use fallback
    
    async def get_delay(self, attempt: int) -> float:
        return 0
    
    async def get_action(self, error: ApiError) -> RecoveryAction:
        return RecoveryAction.FALLBACK
    
    async def execute_fallback(self, *args, **kwargs) -> Any:
        """Выполнить fallback"""
        if self.fallback_function:
            return await self.fallback_function(*args, **kwargs)
        return self.fallback_value


class DegradedModeStrategy(RecoveryStrategy):
    """Стратегия деградированного режима"""
    
    def __init__(self, degraded_functions: Dict[str, callable] = None):
        self.degraded_functions = degraded_functions or {}
        self._degraded_mode = False
    
    async def should_retry(self, error: ApiError, attempt: int) -> bool:
        return not self._degraded_mode
    
    async def get_delay(self, attempt: int) -> float:
        return 0
    
    async def get_action(self, error: ApiError) -> RecoveryAction:
        if self._degraded_mode:
            return RecoveryAction.DEGRADE
        return RecoveryAction.RETRY
    
    def enable_degraded_mode(self) -> None:
        """Включить деградированный режим"""
        self._degraded_mode = True
    
    def disable_degraded_mode(self) -> None:
        """Выключить деградированный режим"""
        self._degraded_mode = False
    
    async def execute_degraded(self, operation: str, *args, **kwargs) -> Any:
        """Выполнить операцию в деградированном режиме"""
        if operation in self.degraded_functions:
            return await self.degraded_functions[operation](*args, **kwargs)
        raise ServiceUnavailableError("Operation not available in degraded mode")
```

### 4.2. Retry Decorator with Recovery

```python
# ============================================
# RETRY DECORATOR WITH RECOVERY
# ============================================

from functools import wraps
import asyncio

def retry_with_recovery(
    strategy: RecoveryStrategy = None,
    exceptions: tuple = None,
    logger: logging.Logger = None
):
    """Декоратор для повторных попыток с восстановлением"""
    
    if strategy is None:
        strategy = RetryStrategy()
    
    if exceptions is None:
        exceptions = (ApiError, Exception)
    
    def decorator(func: callable) -> callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            attempt = 0
            last_error = None
            
            while True:
                try:
                    result = await func(*args, **kwargs)
                    
                    # Record success for circuit breaker
                    if isinstance(strategy, CircuitBreakerStrategy):
                        await strategy.record_success()
                    
                    return result
                    
                except exceptions as e:
                    attempt += 1
                    last_error = e
                    
                    # Check if should retry
                    should_retry = await strategy.should_retry(e, attempt)
                    
                    if not should_retry:
                        # Get recovery action
                        action = await strategy.get_action(e)
                        
                        if action == RecoveryAction.FALLBACK and isinstance(strategy, FallbackStrategy):
                            return await strategy.execute_fallback(*args, **kwargs)
                        
                        elif action == RecoveryAction.DEGRADE and isinstance(strategy, DegradedModeStrategy):
                            # Execute in degraded mode
                            pass
                        
                        # Raise original error
                        raise e
                    
                    # Wait before retry
                    delay = await strategy.get_delay(attempt)
                    
                    if logger:
                        logger.warning(
                            f"Retry attempt {attempt} after {delay}s",
                            extra={"error": str(e), "function": func.__name__}
                        )
                    
                    await asyncio.sleep(delay)
        
        return wrapper
    
    return decorator


# ============================================
# USAGE EXAMPLE
# ============================================

@retry_with_recovery(
    strategy=RetryStrategy(max_retries=3, exponential=True),
    exceptions=(ExternalServiceError, TimeoutError),
    logger=logging.getLogger("myapp")
)
async def call_external_service(data: dict):
    """Вызов внешнего сервиса с retry"""
    pass


@retry_with_recovery(
    strategy=CircuitBreakerStrategy(failure_threshold=5, recovery_timeout=30),
    exceptions=(ServiceUnavailableError,)
)
async def call_critical_service(data: dict):
    """Вызов критического сервиса с circuit breaker"""
    pass
```

---

## 5. 📁 Структура Модуля Error Handling

```
pyapifw/errors/
├── __init__.py                 # Публичный API
├── exceptions/
│   ├── __init__.py
│   ├── base.py                 # ApiError, ClientError, ServerError
│   ├── client.py               # 4xx exceptions
│   ├── server.py               # 5xx exceptions
│   └── custom.py               # Application-specific exceptions
├── handlers/
│   ├── __init__.py
│   ├── registry.py             # ExceptionHandlerRegistry
│   ├── global.py               # GlobalExceptionHandler
│   └── protocol/
│       ├── __init__.py
│       ├── rest.py             # RESTErrorTranslator
│       ├── graphql.py          # GraphQLErrorTranslator
│       └── grpc.py             # GRPCErrorTranslator
├── recovery/
│   ├── __init__.py
│   ├── strategies.py           # RecoveryStrategy implementations
│   ├── retry.py                # Retry decorator
│   └── circuit_breaker.py      # Circuit breaker implementation
├── logging.py                  # Error logging utilities
├── tracking.py                 # Error tracking (Sentry, etc.)
├── alerts.py                   # Alerting integration
└── config.py                   # Error handling configuration
```

---

## 6. ⚙️ Конфигурация Error Handling

```yaml
# config.yaml
error_handling:
  # Общие настройки
  debug: ${DEBUG:-false}
  include_trace_id: true
  include_timestamp: true
  
  # Логирование ошибок
  logging:
    enabled: true
    level: "ERROR"
    include_request: true
    include_user: true
    include_body: false  # Не логировать тело запроса
    sensitive_fields:
      - password
      - token
      - secret
      - authorization
  
  # Трекинг ошибок (Sentry, etc.)
  tracking:
    enabled: ${ERROR_TRACKING_ENABLED:-false}
    provider: "sentry"
    dsn: ${SENTRY_DSN:-}
    sample_rate: 1.0
    environment: ${ENVIRONMENT:-development}
  
  # Алертинг
  alerting:
    enabled: ${ERROR_ALERTING_ENABLED:-false}
    provider: "pagerduty"
    critical_status_codes:
      - 500
      - 502
      - 503
      - 504
    threshold:
      count: 10
      window: 60  # seconds
  
  # Recovery стратегии
  recovery:
    retry:
      enabled: true
      max_retries: 3
      base_delay: 1.0
      max_delay: 60.0
      exponential: true
      retryable_errors:
        - SERVICE_UNAVAILABLE_ERROR
        - TIMEOUT_ERROR
        - EXTERNAL_SERVICE_ERROR
    
    circuit_breaker:
      enabled: true
      failure_threshold: 5
      recovery_timeout: 30.0
      half_open_requests: 3
    
    fallback:
      enabled: true
      cache_ttl: 300  # seconds
  
  # Rate limiting для ошибок
  error_rate_limit:
    enabled: true
    max_errors_per_minute: 100
    action: "log"  # log, block, alert
```

---

## 7. 🧪 Тестирование Error Handling

### 7.1. Unit Тесты

```python
# ============================================
# ERROR HANDLING UNIT TESTS
# ============================================

import pytest
from pyapifw.errors.exceptions import (
    ValidationError,
    AuthenticationError,
    NotFoundError,
    InternalError
)

class TestExceptions:
    
    def test_validation_error_format(self):
        error = ValidationError(
            message="Validation failed",
            details=[{"field": "email", "message": "Invalid email"}]
        )
        
        data = error.to_dict()
        
        assert data["error"]["code"] == "VALIDATION_ERROR"
        assert data["error"]["status_code"] == 400
        assert len(data["error"]["details"]) == 1
    
    def test_auth_error_headers(self):
        error = AuthenticationError()
        
        assert "WWW-Authenticate" in error.headers
        assert error.headers["WWW-Authenticate"] == "Bearer"
    
    def test_not_found_with_identifier(self):
        error = NotFoundError(resource="User", identifier="123")
        
        assert "123" in error.message
        assert error.status_code == 404
    
    def test_internal_error_production_mode(self):
        error = InternalError(error_id="err-123")
        error.internal_data = {"debug_info": "sensitive"}
        
        # In production, internal data should be filtered
        data = error.to_dict(include_internal=False)
        
        assert "internal" not in data["error"]


class TestExceptionHandlerRegistry:
    
    def test_handler_registration(self):
        registry = ExceptionHandlerRegistry()
        
        @registry.register(ValidationError)
        async def handle_validation(exc):
            return {"handled": True}
        
        handler = registry.get_handler(ValidationError("test"))
        assert handler is not None
    
    def test_handler_inheritance(self):
        registry = ExceptionHandlerRegistry()
        
        @registry.register(ClientError)
        async def handle_client_error(exc):
            return {"type": "client"}
        
        # Child class should use parent handler
        handler = registry.get_handler(ValidationError("test"))
        assert handler is not None
    
    def test_fallback_handler(self):
        registry = ExceptionHandlerRegistry()
        
        @registry.register_fallback
        async def handle_fallback(exc):
            return {"fallback": True}
        
        handler = registry.get_handler(ValueError("test"))
        assert handler is not None
```

### 7.2. Integration Тесты

```python
# ============================================
# ERROR HANDLING INTEGRATION TESTS
# ============================================

from pyapifw.testing import TestClient

class TestErrorHandlingIntegration:
    
    def test_validation_error_response(self, client: TestClient):
        """Тест ответа при ошибке валидации"""
        response = client.post("/users", json={
            "email": "invalid",
            "password": "weak"
        })
        
        assert response.status_code == 400
        data = response.json()
        
        assert "error" in data
        assert data["error"]["code"] == "VALIDATION_ERROR"
        assert "trace_id" in data["error"]
    
    def test_authentication_error_response(self, client: TestClient):
        """Тест ответа при ошибке аутентификации"""
        response = client.get("/profile")
        
        assert response.status_code == 401
        assert "WWW-Authenticate" in response.headers
    
    def test_not_found_error_response(self, client: TestClient):
        """Тест ответа при не найденном ресурсе"""
        response = client.get("/users/nonexistent")
        
        assert response.status_code == 404
        data = response.json()
        
        assert data["error"]["code"] == "NOT_FOUND_ERROR"
    
    def test_internal_error_logging(self, client: TestClient, caplog):
        """Тест логирования внутренней ошибки"""
        response = client.get("/error/test-internal")
        
        assert response.status_code == 500
        
        # Check error was logged
        assert "INTERNAL_ERROR" in caplog.text
    
    def test_trace_id_propagation(self, client: TestClient):
        """ТестPropagation trace_id"""
        response = client.get("/error/test")
        
        data = response.json()
        trace_id = data["error"]["trace_id"]
        
        # Trace ID should be in headers too
        assert "X-Request-ID" in response.headers
        assert response.headers["X-Request-ID"] == trace_id
```

### 7.3. Recovery Strategy Tests

```python
# ============================================
# RECOVERY STRATEGY TESTS
# ============================================

import pytest
from pyapifw.errors.recovery.strategies import (
    RetryStrategy,
    CircuitBreakerStrategy,
    FallbackStrategy
)

class TestRetryStrategy:
    
    @pytest.mark.asyncio
    async def test_retry_should_retry(self):
        strategy = RetryStrategy(max_retries=3)
        error = ServiceUnavailableError()
        
        assert await strategy.should_retry(error, 1) == True
        assert await strategy.should_retry(error, 3) == False
    
    @pytest.mark.asyncio
    async def test_retry_delay_exponential(self):
        strategy = RetryStrategy(base_delay=1.0, exponential=True)
        
        assert await strategy.get_delay(0) == 1.0
        assert await strategy.get_delay(1) == 2.0
        assert await strategy.get_delay(2) == 4.0
    
    @pytest.mark.asyncio
    async def test_retry_delay_max(self):
        strategy = RetryStrategy(base_delay=1.0, max_delay=10.0, exponential=True)
        
        assert await strategy.get_delay(10) == 10.0  # Capped at max


class TestCircuitBreakerStrategy:
    
    @pytest.mark.asyncio
    async def test_circuit_opens_after_failures(self):
        strategy = CircuitBreakerStrategy(failure_threshold=3)
        error = ServiceUnavailableError()
        
        for i in range(3):
            action = await strategy.get_action(error)
        
        assert strategy._state == "open"
    
    @pytest.mark.asyncio
    async def test_circuit_half_open_after_timeout(self):
        strategy = CircuitBreakerStrategy(recovery_timeout=0.1)
        
        # Open circuit
        strategy._state = "open"
        strategy._last_failure_time = asyncio.get_event_loop().time()
        
        # Wait for timeout
        await asyncio.sleep(0.2)
        await strategy.check_state()
        
        assert strategy._state == "half-open"
    
    @pytest.mark.asyncio
    async def test_circuit_closes_after_successes(self):
        strategy = CircuitBreakerStrategy(half_open_requests=2)
        strategy._state = "half-open"
        
        await strategy.record_success()
        await strategy.record_success()
        
        assert strategy._state == "closed"
```

---

## 8. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Утечка чувствительных данных** | Автоматическая фильтрация в production режиме |
| **Слишком много логов** | Sampling, агрегация, уровни логирования |
| **Retry storm** | Exponential backoff, jitter, circuit breaker |
| **Circuit breaker false positives** | Настраиваемые пороги, half-open режим |
| **Потеря контекста ошибки** | Сохранение trace_id, propagation через сервисы |
| **Сложность отладки** | Debug режим с internal_data, error_id |
| **Алерт fatigue** | Thresholds, aggregation, deduplication |

---

## 9. ✅ Чеклист Готовности Error Handling System

- [ ] Exception hierarchy (ClientError, ServerError)
- [ ] Specific exception classes (4xx, 5xx)
- [ ] Custom application exceptions
- [ ] ExceptionHandlerRegistry
- [ ] GlobalExceptionHandler middleware
- [ ] Protocol-specific translators (REST, GraphQL, gRPC)
- [ ] Recovery strategies (Retry, Circuit Breaker, Fallback)
- [ ] Retry decorator with recovery
- [ ] Error logging (structured)
- [ ] Error tracking integration (Sentry)
- [ ] Alerting integration
- [ ] Configuration system
- [ ] Unit тесты
- [ ] Integration тесты
- [ ] Документация API

---

## 10. 📝 Финальные Следующие Шаги

Error Handling System спроектирован. Все основные компоненты фреймворка теперь спроектированы:

1. ✅ Core & DI System
2. ✅ Decorator System
3. ✅ Middleware Pipeline
4. ✅ REST Adapter
5. ✅ Validation Layer
6. ✅ Task System
7. ✅ Configuration System
8. ✅ Error Handling System

