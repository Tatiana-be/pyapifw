# ✅ Детальное Проектирование: Validation Layer (Pydantic + Error Formatting)

Validation Layer — это **гарант целостности данных** фреймворка. Все входные данные проходят через этот слой перед попаданием в бизнес-логику, что обеспечивает безопасность и предсказуемость.

---

## 1. 📐 Архитектура Validation Layer

```
┌─────────────────────────────────────────────────────────────────────────┐
│                   VALIDATION LAYER ARCHITECTURE                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Input Validation Pipeline                                              │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Request Parser                                                   │  │
│  │  • JSON parsing                                                   │  │
│  │  • Form data parsing                                              │  │
│  │  • Multipart parsing                                              │  │
│  │  • Query parameter parsing                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Schema Validator (Pydantic V2)                                   │  │
│  │  • Type validation                                                │  │
│  │  • Constraint validation                                          │  │
│  │  • Custom validators                                              │  │
│  │  • Nested model validation                                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Business Rules Validator                                         │  │
│  │  • Unique constraints                                             │  │
│  │  • Cross-field validation                                         │  │
│  │  • Database-level validation                                      │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Error Formatter                                                  │  │
│  │  • Unified error format                                           │  │
│  │  • Protocol-specific translation                                  │  │
│  │  • Localization support                                           │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 Pydantic V2 Integration

### 2.1. Почему Pydantic V2?

| Критерий | Pydantic V1 | Pydantic V2 | Marshmallow | Dataclasses |
|----------|-------------|-------------|-------------|-------------|
| **Performance** | 🟡 Средняя | 🟢 Высокая (Rust core) | 🟡 Средняя | 🟢 Высокая |
| **Type Hints** | ✅ | ✅ Улучшенные | ⚠️ Частично | ✅ |
| **Validation** | ✅ | ✅ Улучшенная | ✅ | ❌ |
| **Serialization** | ✅ | ✅ Быстрее | ✅ | ⚠️ |
| **Ecosystem** | 🟢 FastAPI, Django | 🟢 FastAPI, Django | 🟡 | 🟡 |

**Решение:** Pydantic V2 — лучший выбор для производительности и совместимости.

### 2.2. Базовые Классы Схем

```python
# ============================================
# BASE SCHEMA CLASSES
# ============================================

from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum

class ApiBaseModel(BaseModel):
    """Базовая модель для всех API схем"""
    
    model_config = ConfigDict(
        str_strip_whitespace=True,      # Автоматическая trim строк
        populate_by_name=True,          # Поддержка alias
        validate_assignment=True,       # Валидация при присваивании
        extra="forbid",                 # Запрет лишних полей
        json_schema_extra={
            "example": {}               # Место для примеров
        }
    )
    
    # Общие поля для всех моделей
    id: Optional[str] = Field(None, description="Уникальный идентификатор")
    created_at: Optional[datetime] = Field(None, description="Время создания")
    updated_at: Optional[datetime] = Field(None, description="Время обновления")


class RequestSchema(ApiBaseModel):
    """Базовая модель для запросов"""
    pass


class ResponseSchema(ApiBaseModel):
    """Базовая модель для ответов"""
    pass


class PaginatedResponse(ResponseSchema):
    """Модель для пагинированных ответов"""
    items: List
    total: int
    page: int
    page_size: int
    total_pages: int
```

### 2.3. Примеры Схем

```python
# ============================================
# USER SCHEMAS EXAMPLE
# ============================================

from pydantic import EmailStr, HttpUrl, field_validator, model_validator
from typing import Optional, List
from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    SUPERADMIN = "superadmin"

class UserCreateSchema(RequestSchema):
    """Схема создания пользователя"""
    
    email: EmailStr = Field(..., description="Email адрес", example="user@example.com")
    password: str = Field(..., min_length=8, max_length=128, description="Пароль")
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    full_name: Optional[str] = Field(None, max_length=100)
    role: UserRole = Field(default=UserRole.USER)
    
    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if v.lower() in ["admin", "root", "system"]:
            raise ValueError("Reserved username")
        return v


class UserUpdateSchema(RequestSchema):
    """Схема обновления пользователя"""
    
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)
    role: Optional[UserRole] = None
    
    @model_validator(mode="after")
    def check_at_least_one_field(self):
        if all(v is None for v in self.model_dump().values()):
            raise ValueError("At least one field must be provided")
        return self


class UserResponseSchema(ResponseSchema):
    """Схема ответа пользователя"""
    
    id: str
    email: EmailStr
    username: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    last_login: Optional[datetime]
    
    model_config = ConfigDict(
        from_attributes=True  # Поддержка ORM mode
    )
```

---

## 3. 🔄 Validation Flow

### 3.1. Полный Цикл Валидации

```
┌─────────────────────────────────────────────────────────────────────────┐
│  COMPLETE VALIDATION FLOW                                               │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Raw Input   │────→│  Parse       │────→│  Type        │
│  (JSON/Form) │     │  Request     │     │  Validation  │
└──────────────┘     └──────────────┘     └──────────────┘
                            │                    │
                            ⬇                    ⬇
                     ┌──────────────┐     ┌──────────────┐
                     │  Constraint  │     │  Custom      │
                     │  Validation  │     │  Validators  │
                     └──────────────┘     └──────────────┘
                            │                    │
                            ⬇                    ⬇
                     ┌──────────────┐     ┌──────────────┐
                     │  Business    │     │  Error       │
                     │  Rules       │     │  Formatting  │
                     └──────────────┘     └──────────────┘
                            │
                            ⬇
                     ┌──────────────┐
                     │  Valid Data  │
                     │  to Handler  │
                     └──────────────┘
```

### 3.2. Уровни Валидации

```
┌─────────────────────────────────────────────────────────────────────────┐
│  VALIDATION LAYERS                                                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 1: Syntax Validation                                             │
│  • JSON parsing                                                         │
│  • Required fields present                                              │
│  • Type checking (string, int, bool, etc.)                              │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 2: Semantic Validation                                           │
│  • String length constraints                                            │
│  • Number ranges                                                        │
│  • Pattern matching (regex)                                             │
│  • Email/URL format                                                     │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Layer 3: Business Validation                                           │
│  • Unique constraints (email exists?)                                   │
│  • Cross-field validation (end_date > start_date)                       │
│  • Permission checks (can user create this?)                            │
│  • Database state validation                                            │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3. Validation Execution Order

```python
# ============================================
# VALIDATION EXECUTION ORDER
# ============================================

"""
Pydantic V2 Validation Order:

1. before validators (field_validator with mode="before")
   └─→ Raw data transformation

2. Default value assignment
   └─→ Apply defaults for missing fields

3. Type coercion
   └─→ Convert types (str → int, etc.)

4. Field validators (field_validator with mode="after")
   └─→ Individual field validation

5. Model validators (model_validator)
   └─→ Cross-field validation

6. after validators (field_validator with mode="after" on model)
   └─→ Final transformation

7. Serialization (if needed)
   └─→ Convert to output format
"""
```

---

## 4. 🚨 Error Formatting System

### 4.1. Унифицированный Формат Ошибки

```
┌─────────────────────────────────────────────────────────────────────────┐
│  UNIFIED ERROR RESPONSE FORMAT                                          │
└─────────────────────────────────────────────────────────────────────────┘

{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "type": "validation_error",
    "trace_id": "abc-123-def-456",
    "timestamp": "2024-01-15T10:30:00.123Z",
    "path": "/api/v1/users",
    "details": [
      {
        "field": "email",
        "message": "Invalid email format",
        "code": "value_error.email",
        "type": "value_error"
      },
      {
        "field": "password",
        "message": "Password must contain at least one uppercase letter",
        "code": "value_error.password_strength",
        "type": "value_error"
      }
    ],
    "documentation_url": "https://docs.example.com/errors/VALIDATION_ERROR"
  }
}
```

### 4.2. Иерархия Классов Ошибок

```python
# ============================================
# ERROR CLASS HIERARCHY
# ============================================

class ApiError(Exception):
    """Базовый класс всех API ошибок"""
    
    def __init__(
        self,
        message: str,
        code: str,
        status_code: int = 500,
        details: List[Dict] = None,
        documentation_url: str = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []
        self.documentation_url = documentation_url
        super().__init__(self.message)
    
    def to_dict(self) -> Dict:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "type": self.__class__.__name__.lower(),
                "details": self.details,
                "documentation_url": self.documentation_url
            }
        }


class ValidationError(ApiError):
    """Ошибка валидации данных"""
    
    def __init__(self, message: str = "Validation failed", details: List[Dict] = None):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=400,
            details=details,
            documentation_url="https://docs.example.com/errors/validation"
        )


class AuthenticationError(ApiError):
    """Ошибка аутентификации"""
    
    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            status_code=401,
            documentation_url="https://docs.example.com/errors/auth"
        )


class AuthorizationError(ApiError):
    """Ошибка авторизации"""
    
    def __init__(self, message: str = "Access denied"):
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            status_code=403,
            documentation_url="https://docs.example.com/errors/authz"
        )


class NotFoundError(ApiError):
    """Ресурс не найден"""
    
    def __init__(self, resource: str = "Resource", identifier: str = None):
        message = f"{resource} not found"
        if identifier:
            message += f": {identifier}"
        
        super().__init__(
            message=message,
            code="NOT_FOUND_ERROR",
            status_code=404,
            documentation_url="https://docs.example.com/errors/not-found"
        )


class ConflictError(ApiError):
    """Конфликт ресурсов"""
    
    def __init__(self, message: str = "Resource conflict"):
        super().__init__(
            message=message,
            code="CONFLICT_ERROR",
            status_code=409,
            documentation_url="https://docs.example.com/errors/conflict"
        )


class RateLimitError(ApiError):
    """Превышен лимит запросов"""
    
    def __init__(self, retry_after: int = 60):
        super().__init__(
            message="Rate limit exceeded",
            code="RATE_LIMIT_ERROR",
            status_code=429,
            details=[{"retry_after": retry_after}],
            documentation_url="https://docs.example.com/errors/rate-limit"
        )


class InternalError(ApiError):
    """Внутренняя ошибка сервера"""
    
    def __init__(self, message: str = "Internal server error"):
        super().__init__(
            message=message,
            code="INTERNAL_ERROR",
            status_code=500,
            documentation_url="https://docs.example.com/errors/internal"
        )
```

### 4.3. Pydantic Error Translation

```python
# ============================================
# PYDANTIC ERROR TRANSLATION
# ============================================

from pydantic import ValidationError as PydanticValidationError

class PydanticErrorTranslator:
    """Переводит ошибки Pydantic в унифицированный формат"""
    
    @staticmethod
    def translate(error: PydanticValidationError) -> ValidationError:
        """Convert Pydantic validation errors to API error format"""
        
        details = []
        
        for err in error.errors():
            detail = {
                "field": ".".join(str(x) for x in err["loc"]),
                "message": err["msg"],
                "code": err["type"],
                "type": "value_error"
            }
            
            # Add input value for debugging (optional)
            # detail["input"] = err.get("input")
            
            details.append(detail)
        
        return ValidationError(
            message="Request validation failed",
            details=details
        )
```

### 4.4. Protocol-Specific Error Translation

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PROTOCOL ERROR TRANSLATION                                             │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  REST (HTTP)                                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  Status Code: 400                                                       │
│  Content-Type: application/json                                         │
│  Body: Unified error format                                             │
│  Headers: X-Error-Code, X-Trace-ID                                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  GraphQL                                                                │
├─────────────────────────────────────────────────────────────────────────┤
│  Status Code: 200                                                       │
│  errors: [{                                                           │
│    "message": "...",                                                    │
│    "extensions": {                                                      │
│      "code": "VALIDATION_ERROR",                                        │
│      "field": "email",                                                  │
│      "trace_id": "..."                                                  │
│    }                                                                    │
│  }]                                                                     │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  gRPC                                                                   │
├─────────────────────────────────────────────────────────────────────────┤
│  Status Code: INVALID_ARGUMENT (3)                                      │
│  Details: Proto ErrorInfo with unified error format                     │
│  Metadata: trace-id, error-code                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. 🛠 Custom Validators

### 5.1. Field Validators

```python
# ============================================
# CUSTOM FIELD VALIDATORS
# ============================================

from pydantic import field_validator, ValidationInfo
from typing import List
import re

class CustomValidators:
    """Набор кастомных валидаторов для повторного использования"""
    
    @staticmethod
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Валидация номера телефона"""
        pattern = r"^\+?[1-9]\d{1,14}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid phone number format")
        return v
    
    @staticmethod
    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: List[str]) -> List[str]:
        """Валидация тегов"""
        if len(v) > 10:
            raise ValueError("Maximum 10 tags allowed")
        for tag in v:
            if len(tag) > 50:
                raise ValueError("Each tag must be less than 50 characters")
        return v
    
    @staticmethod
    @field_validator("website")
    @classmethod
    def validate_website(cls, v: str) -> str:
        """Валидация URL сайта"""
        if not v.startswith(("http://", "https://")):
            raise ValueError("Website must start with http:// or https://")
        return v
```

### 5.2. Model Validators

```python
# ============================================
# CUSTOM MODEL VALIDATORS
# ============================================

from pydantic import model_validator, field_validator
from datetime import date

class EventSchema(RequestSchema):
    """Схема события с cross-field валидацией"""
    
    title: str
    start_date: date
    end_date: date
    max_participants: int
    registered_count: int = 0
    
    @model_validator(mode="after")
    def check_dates(self):
        """Проверка что end_date > start_date"""
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self
    
    @model_validator(mode="after")
    def check_capacity(self):
        """Проверка что registered_count <= max_participants"""
        if self.registered_count > self.max_participants:
            raise ValueError("registered_count cannot exceed max_participants")
        return self
```

### 5.3. Async Validators (Business Rules)

```python
# ============================================
# ASYNC BUSINESS VALIDATORS
# ============================================

from typing import AsyncIterator

class AsyncValidator:
    """Асинхронные валидаторы для проверки в БД"""
    
    @staticmethod
    async def validate_email_unique(email: str, db_session) -> bool:
        """Проверка уникальности email"""
        from sqlalchemy import select
        from app.models import User
        
        result = await db_session.execute(
            select(User).where(User.email == email)
        )
        if result.scalar_one_or_none():
            raise ValidationError(
                message="Email already exists",
                details=[{"field": "email", "code": "value_error.unique"}]
            )
        return True
    
    @staticmethod
    async def validate_user_exists(user_id: str, db_session) -> bool:
        """Проверка существования пользователя"""
        from sqlalchemy import select
        from app.models import User
        
        result = await db_session.execute(
            select(User).where(User.id == user_id)
        )
        if not result.scalar_one_or_none():
            raise NotFoundError(resource="User", identifier=user_id)
        return True
    
    @staticmethod
    async def validate_permissions(
        user_id: str,
        resource: str,
        action: str,
        db_session
    ) -> bool:
        """Проверка прав доступа"""
        # Implementation depends on RBAC system
        pass
```

---

## 6. 📁 Структура Модуля Validation

```
pyapifw/validation/
├── __init__.py                 # Публичный API
├── base.py                     # BaseSchema, ApiBaseModel
├── validator.py                # Main validation engine
├── errors/
│   ├── __init__.py
│   ├── base.py                 # ApiError base class
│   ├── validation.py           # ValidationError
│   ├── auth.py                 # AuthenticationError, AuthorizationError
│   ├── not_found.py            # NotFoundError
│   ├── conflict.py             # ConflictError
│   ├── rate_limit.py           # RateLimitError
│   └── internal.py             # InternalError
├── translators/
│   ├── __init__.py
│   ├── pydantic.py             # Pydantic error translation
│   ├── rest.py                 # REST error formatting
│   ├── graphql.py              # GraphQL error formatting
│   └── grpc.py                 # gRPC error formatting
├── validators/
│   ├── __init__.py
│   ├── field.py                # Field validators
│   ├── model.py                # Model validators
│   └── async.py                # Async business validators
├── schemas/
│   ├── __init__.py
│   ├── request.py              # RequestSchema
│   ├── response.py             # ResponseSchema
│   ├── pagination.py           # PaginatedResponse
│   └── error.py                # Error response schema
└── config.py                   # Validation configuration
```

---

## 7. 🧪 Тестирование Validation Layer

### 7.1. Unit Тесты

```python
# ============================================
# VALIDATION UNIT TESTS
# ============================================

import pytest
from pydantic import ValidationError
from app.schemas import UserCreateSchema

class TestUserCreateSchema:
    
    def test_valid_user_creation(self):
        """Тест валидного создания пользователя"""
        user = UserCreateSchema(
            email="test@example.com",
            password="Password123",
            username="testuser"
        )
        assert user.email == "test@example.com"
        assert user.role == "user"
    
    def test_invalid_email(self):
        """Тест невалидного email"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreateSchema(
                email="invalid-email",
                password="Password123",
                username="testuser"
            )
        
        assert "email" in str(exc_info.value)
    
    def test_weak_password(self):
        """Тест слабого пароля"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreateSchema(
                email="test@example.com",
                password="weak",
                username="testuser"
            )
        
        assert "uppercase" in str(exc_info.value).lower()
    
    def test_reserved_username(self):
        """Тест зарезервированного username"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreateSchema(
                email="test@example.com",
                password="Password123",
                username="admin"
            )
        
        assert "Reserved" in str(exc_info.value)
    
    def test_username_pattern(self):
        """Тест паттерна username"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreateSchema(
                email="test@example.com",
                password="Password123",
                username="test-user"  # Дефис не разрешён
            )
        
        assert "pattern" in str(exc_info.value).lower()
```

### 7.2. Integration Тесты

```python
# ============================================
# VALIDATION INTEGRATION TESTS
# ============================================

from pyapifw.testing import TestClient

class TestValidationIntegration:
    
    def test_validation_error_response_format(self, client: TestClient):
        """Тест формата ответа при ошибке валидации"""
        response = client.post("/users", json={
            "email": "invalid",
            "password": "weak"
        })
        
        assert response.status_code == 400
        data = response.json()
        
        assert "error" in data
        assert data["error"]["code"] == "VALIDATION_ERROR"
        assert "details" in data["error"]
        assert isinstance(data["error"]["details"], list)
    
    def test_field_specific_errors(self, client: TestClient):
        """Тест ошибок для конкретных полей"""
        response = client.post("/users", json={
            "email": "invalid",
            "password": "weak",
            "username": "ab"  # Слишком короткий
        })
        
        data = response.json()
        fields = [d["field"] for d in data["error"]["details"]]
        
        assert "email" in fields
        assert "password" in fields
        assert "username" in fields
    
    def test_trace_id_in_error(self, client: TestClient):
        """Тест наличия trace_id в ошибке"""
        response = client.post("/users", json={
            "email": "invalid"
        })
        
        data = response.json()
        assert "trace_id" in data["error"]
```

### 7.3. Test Utilities

```python
# ============================================
# VALIDATION TEST UTILITIES
# ============================================

class ValidationTestHelper:
    """Утилиты для тестирования валидации"""
    
    @staticmethod
    def assert_validation_error(response, expected_fields: List[str]):
        """Проверка что ответ содержит ошибки для ожидаемых полей"""
        assert response.status_code == 400
        data = response.json()
        
        error_fields = [d["field"] for d in data["error"]["details"]]
        
        for field in expected_fields:
            assert field in error_fields, f"Expected error for field: {field}"
    
    @staticmethod
    def create_valid_user_data(overrides: Dict = None) -> Dict:
        """Создание валидных данных пользователя"""
        data = {
            "email": "test@example.com",
            "password": "Password123",
            "username": "testuser",
            "full_name": "Test User"
        }
        if overrides:
            data.update(overrides)
        return data
```

---

## 8. ⚙️ Конфигурация Validation

```yaml
# config.yaml
validation:
  # Общие настройки
  str_strip_whitespace: true
  validate_assignment: true
  extra_fields: "forbid"  # forbid, ignore, allow
  
  # Ошибки
  errors:
    include_input_value: false  # Не включать входные данные в ошибки
    include_trace_id: true
    documentation_base_url: "https://docs.example.com/errors"
  
  # Локализация
  localization:
    enabled: false
    default_locale: "en"
    supported_locales: ["en", "ru", "es"]
  
  # Rate limiting для валидации
  rate_limit:
    enabled: true
    max_errors_per_minute: 100  # Защита от brute-force
```

---

## 9. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Performance при большой вложенности** | Кэширование схем, lazy validation |
| **Утечка чувствительных данных в ошибках** | Фильтрация полей (password, token) |
| **Сложные cross-field валидации** | model_validator с mode="after" |
| **Async валидация в Pydantic** | Отдельный слой бизнес-валидаторов |
| **Локализация ошибок** | Словарь переводов, locale context |
| **Версионирование схем** | Schema versioning в URL или header |

---

## 10. ✅ Чеклист Готовности Validation Layer

- [ ] Pydantic V2 интеграция
- [ ] BaseSchema классы
- [ ] Custom field validators
- [ ] Custom model validators
- [ ] Async business validators
- [ ] Error class hierarchy
- [ ] Pydantic error translation
- [ ] Protocol-specific error formatting
- [ ] Unified error response format
- [ ] Configuration system
- [ ] Unit тесты
- [ ] Integration тесты
- [ ] Документация API


