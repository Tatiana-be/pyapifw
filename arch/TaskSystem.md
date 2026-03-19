# ⚙️ Детальное Проектирование: Task System (Arq + Worker + Status Tracking)

Task System — это **движок асинхронных операций** фреймворка. Позволяет выполнять длительные задачи в фоне, отслеживать их прогресс и получать результаты без блокировки основных запросов.

---

## 1. 📐 Архитектура Task System

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      TASK SYSTEM ARCHITECTURE                           │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  API Layer (HTTP Requests)                                              │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  @api.async_task Decorator                                        │  │
│  │  • Marks function as background task                              │  │
│  │  • Returns 202 Accepted with task_id                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Submission API                                              │  │
│  │  • POST /tasks/{task_name} → Enqueue task                         │  │
│  │  • GET /tasks/{task_id} → Get status                              │  │
│  │  • DELETE /tasks/{task_id} → Cancel task                          │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Task Manager (Arq Integration)                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Queue (Redis)                                               │  │
│  │  • arq:queue (default)                                            │  │
│  │  • arq:queue:critical (high priority)                             │  │
│  │  • arq:queue:low (low priority)                                   │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Scheduler                                                   │  │
│  │  • Cron jobs support                                              │  │
│  │  • Delayed execution                                              │  │
│  │  • Retry scheduling                                               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Worker Process (Separate)                                              │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Worker                                                      │  │
│  │  • Polls Redis queue                                              │  │
│  │  • Executes task functions                                        │  │
│  │  • Handles retries and timeouts                                   │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Context Manager                                             │  │
│  │  • Progress tracking                                              │  │
│  │  • Cancellation support                                           │  │
│  │  • Result storage                                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Status Storage (Redis/Database)                                        │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Task Status Registry                                             │  │
│  │  • task:{task_id}:status                                          │  │
│  │  • task:{task_id}:progress                                        │  │
│  │  • task:{task_id}:result                                          │  │
│  │  • task:{task_id}:error                                           │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 Arq Integration

### 2.1. Почему Arq?

| Критерий | Arq | Celery | RQ | Dramatiq |
|----------|-----|--------|-----|----------|
| **Async Native** | ✅ | ⚠️ | ❌ | ✅ |
| **Redis Based** | ✅ | ✅ | ✅ | ✅ |
| **Performance** | 🟢 Высокая | 🟡 Средняя | 🟡 Средняя | 🟢 Высокая |
| **Complexity** | 🟢 Низкая | 🔴 Высокая | 🟢 Низкая | 🟡 Средняя |
| **Cron Support** | ✅ | ✅ | ❌ | ✅ |
| **Progress Tracking** | ⚠️ Custom | ⚠️ Custom | ⚠️ Custom | ⚠️ Custom |

**Решение:** Arq — лучший баланс производительности, простоты и async поддержки.

### 2.2. Arq Worker Configuration

```python
# ============================================
# ARQ WORKER SETTINGS
# ============================================

from arq import cron
from typing import Optional, List
from pydantic import BaseModel

class ArqWorkerSettings(BaseModel):
    """Конфигурация Arq воркера"""
    
    # Redis connection
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # Queue settings
    queue_name: str = "arq:queue"
    max_jobs: int = 10  # Максимум одновременных задач
    
    # Timeout settings
    job_timeout: int = 300  # 5 минут по умолчанию
    burst: bool = False  # Режим обработки (постоянный/однократный)
    
    # Retry settings
    max_retries: int = 3
    retry_delay: int = 60  # секунд между попытками
    
    # Cron jobs
    cron_jobs: Optional[List[dict]] = None
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_prefix = "ARQ_"
```

### 2.3. Worker Functions Registration

```python
# ============================================
# WORKER FUNCTIONS REGISTRY
# ============================================

from arq.worker import Worker
from typing import Dict, Callable, Any
from pyapifw.tasks.models import TaskInfo

class TaskRegistry:
    """Реестр задач для Arq воркера"""
    
    def __init__(self):
        self._tasks: Dict[str, TaskInfo] = {}
        self._cron_jobs: List[dict] = []
    
    def register(
        self,
        name: str,
        func: Callable,
        timeout: int = 300,
        max_retries: int = 3,
        queue: str = "default"
    ) -> Callable:
        """Регистрация задачи в реестре"""
        
        task_info = TaskInfo(
            name=name,
            func=func,
            timeout=timeout,
            max_retries=max_retries,
            queue=queue
        )
        
        self._tasks[name] = task_info
        
        # Return original function for decorator usage
        return func
    
    def get_tasks(self) -> Dict[str, Callable]:
        """Получить все задачи для воркера"""
        return {name: info.func for name, info in self._tasks.items()}
    
    def get_task_info(self, name: str) -> TaskInfo:
        """Получить информацию о задаче"""
        return self._tasks.get(name)
    
    def register_cron(
        self,
        name: str,
        func: Callable,
        cron_pattern: str,
        **kwargs
    ) -> Callable:
        """Регистрация cron задачи"""
        
        from arq import cron as arq_cron
        
        cron_job = arq_cron(
            func,
            minute=None, hour=None, day=None, month=None,
            day_of_week=None, **self._parse_cron(cron_pattern)
        )
        
        self._cron_jobs.append(cron_job)
        return func
    
    def _parse_cron(self, pattern: str) -> dict:
        """Парсинг cron паттерна"""
        parts = pattern.split()
        return {
            "minute": parts[0] if parts[0] != "*" else None,
            "hour": parts[1] if parts[1] != "*" else None,
            "day": parts[2] if parts[2] != "*" else None,
            "month": parts[3] if parts[3] != "*" else None,
            "day_of_week": parts[4] if parts[4] != "*" else None,
        }


# Global registry
task_registry = TaskRegistry()
```

### 2.4. Worker Settings Module

```python
# ============================================
# WORKER.PY (Arq Worker Entry Point)
# ============================================

from arq import Worker
from redis.asyncio import Redis
from pyapifw.tasks.registry import task_registry
from pyapifw.tasks.worker_settings import WorkerSettings

class WorkerSettings:
    """Настройки воркера для Arq"""
    
    # Redis settings
    redis_host = "localhost"
    redis_port = 6379
    redis_db = 0
    
    # Functions to execute
    functions = list(task_registry.get_tasks().values())
    
    # Cron jobs
    cron_jobs = task_registry._cron_jobs
    
    # Queue settings
    queue_name = "arq:queue"
    max_jobs = 10
    
    # Timeout and retry
    job_timeout = 300
    max_retries = 3
    
    # Logging
    log_level = "INFO"
    
    # Hooks
    async def on_startup(self, ctx):
        """Инициализация при старте воркера"""
        ctx["redis"] = await Redis(
            host=self.redis_host,
            port=self.redis_port,
            db=self.redis_db,
            decode_responses=False
        )
        ctx["start_time"] = asyncio.get_event_loop().time()
    
    async def on_shutdown(self, ctx):
        """Очистка при остановке воркера"""
        await ctx["redis"].close()
    
    async def on_job_start(self, ctx):
        """Перед началом задачи"""
        ctx["job_start_time"] = asyncio.get_event_loop().time()
    
    async def on_job_end(self, ctx, job_result):
        """После завершения задачи"""
        duration = asyncio.get_event_loop().time() - ctx["job_start_time"]
        # Log metrics
        await self._log_metrics(ctx, job_result, duration)
    
    async def _log_metrics(self, ctx, job_result, duration):
        """Логирование метрик задачи"""
        pass
```

---

## 3. 📊 Task Status Tracking

### 3.1. Task Status Model

```python
# ============================================
# TASK STATUS MODEL
# ============================================

from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Any, Dict

class TaskStatus(str, Enum):
    """Статусы задачи"""
    PENDING = "pending"       # В очереди
    QUEUED = "queued"         # Отправлено в очередь
    RUNNING = "running"       # Выполняется
    COMPLETED = "completed"   # Завершено успешно
    FAILED = "failed"         # Завершено с ошибкой
    RETRYING = "retrying"     # Будет повторено
    CANCELLED = "cancelled"   # Отменено
    EXPIRED = "expired"       # Истёк срок хранения


class TaskProgress(BaseModel):
    """Прогресс выполнения задачи"""
    
    current: int = Field(..., description="Текущий шаг")
    total: int = Field(..., description="Всего шагов")
    percentage: float = Field(..., description="Процент выполнения")
    message: Optional[str] = Field(None, description="Сообщение о прогрессе")
    
    @classmethod
    def from_values(cls, current: int, total: int, message: str = None):
        percentage = (current / total * 100) if total > 0 else 0
        return cls(
            current=current,
            total=total,
            percentage=round(percentage, 2),
            message=message
        )


class TaskResult(BaseModel):
    """Результат выполнения задачи"""
    
    status: TaskStatus
    data: Optional[Any] = None
    error: Optional[str] = None
    error_traceback: Optional[str] = None


class TaskInfo(BaseModel):
    """Полная информация о задаче"""
    
    id: str = Field(..., description="Уникальный ID задачи")
    name: str = Field(..., description="Имя задачи")
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    
    # Timing
    queued_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    
    # Progress
    progress: Optional[TaskProgress] = None
    
    # Result
    result: Optional[TaskResult] = None
    
    # Metadata
    queue: str = Field(default="default")
    retry_count: int = Field(default=0)
    max_retries: int = Field(default=3)
    timeout: int = Field(default=300)
    
    # Context
    user_id: Optional[str] = None
    request_id: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
```

### 3.2. Status Storage Backend

```python
# ============================================
# TASK STATUS STORAGE
# ============================================

from redis.asyncio import Redis
from typing import Optional
import json

class TaskStatusStorage:
    """Хранилище статусов задач (Redis)"""
    
    def __init__(self, redis: Redis, ttl: int = 86400):
        self.redis = redis
        self.ttl = ttl  # 24 часа по умолчанию
    
    async def create(self, task_info: TaskInfo) -> None:
        """Создать запись о задаче"""
        key = f"task:{task_info.id}"
        await self.redis.hset(
            key,
            mapping={
                "data": task_info.model_dump_json(),
                "status": task_info.status.value,
                "queued_at": task_info.queued_at.isoformat() if task_info.queued_at else "",
            }
        )
        await self.redis.expire(key, self.ttl)
    
    async def get(self, task_id: str) -> Optional[TaskInfo]:
        """Получить информацию о задаче"""
        key = f"task:{task_id}"
        data = await self.redis.hget(key, "data")
        
        if not data:
            return None
        
        return TaskInfo.model_validate_json(data)
    
    async def update_status(
        self,
        task_id: str,
        status: TaskStatus,
        progress: TaskProgress = None,
        result: TaskResult = None
    ) -> None:
        """Обновить статус задачи"""
        key = f"task:{task_id}"
        
        # Get existing data
        existing = await self.get(task_id)
        if not existing:
            raise ValueError(f"Task {task_id} not found")
        
        # Update fields
        existing.status = status
        if progress:
            existing.progress = progress
        if result:
            existing.result = result
        
        if status == TaskStatus.RUNNING:
            existing.started_at = datetime.utcnow()
        elif status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            existing.completed_at = datetime.utcnow()
        
        # Save
        await self.redis.hset(
            key,
            mapping={
                "data": existing.model_dump_json(),
                "status": status.value,
            }
        )
        await self.redis.expire(key, self.ttl)
    
    async def update_progress(
        self,
        task_id: str,
        current: int,
        total: int,
        message: str = None
    ) -> None:
        """Обновить прогресс задачи"""
        progress = TaskProgress.from_values(current, total, message)
        await self.update_status(task_id, TaskStatus.RUNNING, progress=progress)
    
    async def cancel(self, task_id: str) -> bool:
        """Отменить задачу"""
        task = await self.get(task_id)
        if not task or task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
            return False
        
        # Mark as cancelled in storage
        await self.update_status(task_id, TaskStatus.CANCELLED)
        
        # Try to cancel in queue (best effort)
        await self.redis.lrem("arq:queue", 0, task_id)
        
        return True
    
    async def delete(self, task_id: str) -> None:
        """Удалить информацию о задаче"""
        key = f"task:{task_id}"
        await self.redis.delete(key)
    
    async def list_tasks(
        self,
        status: TaskStatus = None,
        limit: int = 100,
        offset: int = 0
    ) -> list:
        """Список задач с фильтрацией"""
        # Implementation depends on indexing strategy
        pass
```

### 3.3. Task Context for Progress Tracking

```python
# ============================================
# TASK CONTEXT MANAGER
# ============================================

from contextlib import asynccontextmanager
from typing import Optional

class TaskContext:
    """Контекст выполнения задачи для отслеживания прогресса"""
    
    def __init__(self, task_id: str, storage: TaskStatusStorage):
        self.task_id = task_id
        self.storage = storage
        self._current = 0
        self._total = 100
        self._cancelled = False
    
    async def update_progress(
        self,
        current: int,
        total: int = None,
        message: str = None
    ) -> None:
        """Обновить прогресс выполнения"""
        if total:
            self._total = total
        self._current = current
        
        await self.storage.update_progress(
            self.task_id,
            current=self._current,
            total=self._total,
            message=message
        )
    
    async def increment_progress(
        self,
        amount: int = 1,
        message: str = None
    ) -> None:
        """Инкрементировать прогресс"""
        self._current += amount
        await self.update_progress(self._current, message=message)
    
    def is_cancelled(self) -> bool:
        """Проверить отменена ли задача"""
        return self._cancelled
    
    async def check_cancellation(self) -> None:
        """Проверить флаг отмены и выбросить исключение"""
        task = await self.storage.get(self.task_id)
        if task and task.status == TaskStatus.CANCELLED:
            self._cancelled = True
            raise TaskCancelledError(f"Task {self.task_id} was cancelled")
    
    @asynccontextmanager
    async def step(self, message: str = None):
        """Контекстный менеджер для шага выполнения"""
        try:
            yield
            await self.increment_progress(message=message)
        except Exception as e:
            await self.storage.update_status(
                self.task_id,
                TaskStatus.FAILED,
                result=TaskResult(
                    status=TaskStatus.FAILED,
                    error=str(e),
                    error_traceback=traceback.format_exc()
                )
            )
            raise
```

---

## 4. 🌐 Task API Endpoints

### 4.1. Auto-Generated Endpoints

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TASK API ENDPOINTS                                                     │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Submit Task                                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  POST /api/v1/tasks/{task_name}                                         │
│                                                                         │
│  Request Body:                                                          │
│  {                                                                      │
│    "args": [...],                                                       │
│    "kwargs": {...}                                                      │
│  }                                                                      │
│                                                                         │
│  Response (202 Accepted):                                               │
│  {                                                                      │
│    "task_id": "uuid-123",                                               │
│    "task_name": "export_users",                                         │
│    "status": "pending",                                                 │
│    "status_url": "/api/v1/tasks/uuid-123"                               │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Get Task Status                                                        │
├─────────────────────────────────────────────────────────────────────────┤
│  GET /api/v1/tasks/{task_id}                                            │
│                                                                         │
│  Response (200 OK):                                                     │
│  {                                                                      │
│    "task_id": "uuid-123",                                               │
│    "name": "export_users",                                              │
│    "status": "running",                                                 │
│    "progress": {                                                        │
│      "current": 45,                                                     │
│      "total": 100,                                                      │
│      "percentage": 45.0,                                                │
│      "message": "Processing batch 3 of 10"                              │
│    },                                                                   │
│    "queued_at": "2024-01-15T10:00:00Z",                                 │
│    "started_at": "2024-01-15T10:00:05Z"                                 │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Get Task Result                                                        │
├─────────────────────────────────────────────────────────────────────────┤
│  GET /api/v1/tasks/{task_id}/result                                     │
│                                                                         │
│  Response (200 OK - if completed):                                      │
│  {                                                                      │
│    "task_id": "uuid-123",                                               │
│    "status": "completed",                                               │
│    "result": {                                                          │
│      "file_url": "/files/export.csv",                                   │
│      "records_processed": 1000                                          │
│    },                                                                   │
│    "completed_at": "2024-01-15T10:05:00Z"                               │
│  }                                                                      │
│                                                                         │
│  Response (400 Bad Request - if not completed):                         │
│  {                                                                      │
│    "error": {                                                           │
│      "code": "TASK_NOT_COMPLETED",                                      │
│      "message": "Task is still running"                                 │
│    }                                                                    │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Cancel Task                                                            │
├─────────────────────────────────────────────────────────────────────────┤
│  DELETE /api/v1/tasks/{task_id}                                         │
│                                                                         │
│  Response (204 No Content - if cancelled):                              │
│  (empty body)                                                           │
│                                                                         │
│  Response (400 Bad Request - if cannot cancel):                         │
│  {                                                                      │
│    "error": {                                                           │
│      "code": "CANNOT_CANCEL",                                           │
│      "message": "Task already completed"                                │
│    }                                                                    │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  List Tasks                                                             │
├─────────────────────────────────────────────────────────────────────────┤
│  GET /api/v1/tasks                                                      │
│                                                                         │
│  Query Params:                                                          │
│  • status: pending|running|completed|failed                             │
│  • limit: 100 (default)                                                 │
│  • offset: 0 (default)                                                  │
│                                                                         │
│  Response (200 OK):                                                     │
│  {                                                                      │
│    "items": [...],                                                      │
│    "total": 150,                                                        │
│    "page": 1,                                                           │
│    "page_size": 100                                                     │
│  }                                                                      │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2. Task Submission Handler

```python
# ============================================
# TASK SUBMISSION HANDLER
# ============================================

from pyapifw.decorators import api
from pyapifw.tasks.manager import TaskManager
from pyapifw.context import context

class TaskSubmissionAPI:
    """API endpoints для управления задачами"""
    
    @api.action(
        path="/tasks/{task_name}",
        method="POST",
        tags=["Tasks"],
        summary="Submit async task",
        status_code=202
    )
    async def submit_task(
        task_name: str,
         dict
    ) -> TaskSubmissionResponse:
        """Отправить задачу на выполнение"""
        
        task_manager = context.get_service(TaskManager)
        
        # Submit task to queue
        task_id = await task_manager.enqueue(
            task_name=task_name,
            args=data.get("args", []),
            kwargs=data.get("kwargs", {}),
            user_id=context.user.id if context.user else None,
            request_id=context.request.id
        )
        
        return TaskSubmissionResponse(
            task_id=task_id,
            task_name=task_name,
            status="pending",
            status_url=f"/api/v1/tasks/{task_id}"
        )
    
    @api.action(
        path="/tasks/{task_id}",
        method="GET",
        tags=["Tasks"],
        summary="Get task status"
    )
    async def get_task_status(task_id: str) -> TaskInfo:
        """Получить статус задачи"""
        
        task_manager = context.get_service(TaskManager)
        task = await task_manager.get_task(task_id)
        
        if not task:
            raise NotFoundError(resource="Task", identifier=task_id)
        
        return task
    
    @api.action(
        path="/tasks/{task_id}",
        method="DELETE",
        tags=["Tasks"],
        summary="Cancel task"
    )
    async def cancel_task(task_id: str) -> None:
        """Отменить задачу"""
        
        task_manager = context.get_service(TaskManager)
        cancelled = await task_manager.cancel_task(task_id)
        
        if not cancelled:
            raise ConflictError(message="Task cannot be cancelled")
```

---

## 5. 🔄 Task Execution Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│  COMPLETE TASK EXECUTION FLOW                                           │
└─────────────────────────────────────────────────────────────────────────┘

1. TASK SUBMISSION (API Request)
   ├─→ POST /tasks/export_users
   ├─→ Validate request
   ├─→ Generate task_id (UUID)
   ├─→ Create TaskInfo (status=PENDING)
   └─→ Return 202 with task_id

2. QUEUE ENQUEUE (Arq)
   ├─→ Serialize task data
   ├─→ Push to Redis queue
   └─→ Update status to QUEUED

3. WORKER POLLING
   ├─→ Worker polls Redis queue
   ├─→ Pop task from queue
   └─→ Update status to RUNNING

4. TASK EXECUTION
   ├─→ Create TaskContext
   ├─→ Execute task function
   ├─→ Update progress periodically
   │
   ├─→ [If cancelled]
   │   ├─→ Check cancellation flag
   │   ├─→ Cleanup resources
   │   └─→ Update status to CANCELLED
   │
   ├─→ [If error]
   │   ├─→ Check retry count
   │   ├─→ [If retries left] → Schedule retry
   │   └─→ [If no retries] → Update status to FAILED
   │
   └─→ [If success]
       └─→ Update status to COMPLETED

5. RESULT STORAGE
   ├─→ Store result in Redis/DB
   ├─→ Set TTL for result
   └─→ Notify subscribers (optional)

6. RESULT RETRIEVAL
   ├─→ GET /tasks/{task_id}/result
   ├─→ Check status
   └─→ Return result or error
```

---

## 6. 🛠 @api.async_task Decorator

```python
# ============================================
# ASYNC TASK DECORATOR IMPLEMENTATION
# ============================================

from functools import wraps
from typing import Optional, Callable
from pyapifw.tasks.registry import task_registry
from pyapifw.tasks.manager import TaskManager
from pyapifw.context import context

def async_task(
    name: str = None,
    queue: str = "default",
    timeout: int = 300,
    max_retries: int = 3,
    retry_delay: int = 60,
    result_ttl: int = 86400,
    cron: str = None
):
    """Декоратор для асинхронных задач"""
    
    def decorator(func: Callable) -> Callable:
        task_name = name or func.__name__
        
        # Register in task registry
        task_registry.register(
            name=task_name,
            func=func,
            timeout=timeout,
            max_retries=max_retries,
            queue=queue
        )
        
        # Register cron if specified
        if cron:
            task_registry.register_cron(
                name=f"{task_name}_cron",
                func=func,
                cron_pattern=cron
            )
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Check if called directly or via queue
            if context.get("task_execution", False):
                # Direct execution (worker)
                return await func(*args, **kwargs)
            else:
                # Enqueue task (API)
                task_manager = context.get_service(TaskManager)
                task_id = await task_manager.enqueue(
                    task_name=task_name,
                    args=args,
                    kwargs=kwargs,
                    queue=queue,
                    timeout=timeout,
                    result_ttl=result_ttl
                )
                return {"task_id": task_id, "status": "queued"}
        
        # Store metadata for API generation
        wrapper.__task_metadata__ = {
            "name": task_name,
            "queue": queue,
            "timeout": timeout,
            "max_retries": max_retries,
            "cron": cron
        }
        
        return wrapper
    
    return decorator


# ============================================
# USAGE EXAMPLE
# ============================================

@api.async_task(
    name="export_users",
    queue="default",
    timeout=600,
    max_retries=3
)
async def export_users(format: str = "csv", user_id: str = None):
    """Экспорт пользователей в файл"""
    
    task_context = context.get("task_context")
    
    # Get total count
    total = await user_service.get_count()
    await task_context.update_progress(0, total, "Starting export")
    
    # Process in batches
    batch_size = 100
    processed = 0
    
    async for users in user_service.iterate_batches(batch_size):
        # Check cancellation
        await task_context.check_cancellation()
        
        # Process batch
        await export_service.process_batch(users, format)
        processed += len(users)
        
        # Update progress
        await task_context.update_progress(
            processed,
            total,
            f"Processed {processed} of {total}"
        )
    
    # Return result
    file_url = await export_service.get_file_url()
    return {"file_url": file_url, "records": processed}
```

---

## 7. 📁 Структура Модуля Task System

```
pyapifw/tasks/
├── __init__.py                 # Публичный API
├── manager.py                  # TaskManager (enqueue, get, cancel)
├── registry.py                 # TaskRegistry (function registration)
├── models.py                   # TaskInfo, TaskStatus, TaskProgress, TaskResult
├── storage.py                  # TaskStatusStorage (Redis backend)
├── context.py                  # TaskContext (progress tracking)
├── worker.py                   # Worker settings and hooks
├── decorators.py               # @api.async_task decorator
├── api.py                      # Task API endpoints
├── exceptions.py               # TaskCancelledError, TaskNotFoundError, etc.
├── config.py                   # TaskConfig (Pydantic)
└── cli.py                      # CLI commands for worker management
```

---

## 8. ⚙️ Конфигурация Task System

```yaml
# config.yaml
tasks:
  enabled: true
  
  # Backend
  backend: "arq"
  
  # Redis connection
  redis:
    host: "localhost"
    port: 6379
    db: 0
    password: "${REDIS_PASSWORD}"
    pool_size: 10
  
  # Queue settings
  queues:
    default:
      max_jobs: 10
      timeout: 300
      max_retries: 3
      retry_delay: 60
    critical:
      max_jobs: 20
      timeout: 600
      max_retries: 5
      retry_delay: 30
    low:
      max_jobs: 5
      timeout: 900
      max_retries: 1
      retry_delay: 300
  
  # Status storage
  status_storage: "redis"  # или "database"
  result_ttl: 86400  # 24 часа
  
  # Worker settings
  worker:
    count: 2  # Количество воркеров
    log_level: "INFO"
    burst: false
  
  # API settings
  api:
    enabled: true
    path_prefix: "/api/v1/tasks"
    auth_required: true
  
  # Cleanup
  cleanup:
    enabled: true
    interval: 3600  # seconds
    expired_ttl: 604800  # 7 days
```

---

## 9. 🧪 Тестирование Task System

### 9.1. Unit Тесты

```python
# ============================================
# TASK SYSTEM UNIT TESTS
# ============================================

import pytest
from pyapifw.tasks.models import TaskInfo, TaskStatus, TaskProgress

class TestTaskModels:
    
    def test_task_progress_calculation(self):
        progress = TaskProgress.from_values(45, 100, "Processing")
        assert progress.percentage == 45.0
        assert progress.current == 45
        assert progress.total == 100
    
    def test_task_info_creation(self):
        task = TaskInfo(
            id="task-123",
            name="export_users",
            status=TaskStatus.PENDING
        )
        assert task.id == "task-123"
        assert task.status == TaskStatus.PENDING
        assert task.retry_count == 0
```

### 9.2. Integration Тесты

```python
# ============================================
# TASK SYSTEM INTEGRATION TESTS
# ============================================

from pyapifw.testing import TestClient, MockWorker

class TestTaskIntegration:
    
    @pytest.mark.asyncio
    async def test_task_submission(self, client: TestClient):
        """Тест отправки задачи"""
        response = client.post("/api/v1/tasks/export_users", json={
            "kwargs": {"format": "csv"}
        })
        
        assert response.status_code == 202
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "queued"
    
    @pytest.mark.asyncio
    async def test_task_status_polling(self, client: TestClient, mock_worker: MockWorker):
        """Тест опроса статуса задачи"""
        # Submit task
        submit_response = client.post("/api/v1/tasks/export_users", json={})
        task_id = submit_response.json()["task_id"]
        
        # Execute with mock worker
        await mock_worker.execute_task(task_id)
        
        # Check status
        status_response = client.get(f"/api/v1/tasks/{task_id}")
        assert status_response.json()["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_task_cancellation(self, client: TestClient):
        """Тест отмены задачи"""
        # Submit task
        submit_response = client.post("/api/v1/tasks/export_users", json={})
        task_id = submit_response.json()["task_id"]
        
        # Cancel
        cancel_response = client.delete(f"/api/v1/tasks/{task_id}")
        assert cancel_response.status_code == 204
        
        # Verify cancelled
        status_response = client.get(f"/api/v1/tasks/{task_id}")
        assert status_response.json()["status"] == "cancelled"
```

### 9.3. Test Utilities

```python
# ============================================
# TASK TEST UTILITIES
# ============================================

class MockWorker:
    """Мок воркера для тестирования"""
    
    def __init__(self, task_registry):
        self.task_registry = task_registry
        self.executed_tasks = []
    
    async def execute_task(self, task_id: str):
        """Выполнить задачу напрямую (без очереди)"""
        task = await self.storage.get(task_id)
        func = self.task_registry.get_task_info(task.name).func
        await func(**task.kwargs)
    
    async def simulate_progress(self, task_id: str, steps: int):
        """Симулировать прогресс выполнения"""
        for i in range(steps):
            await self.storage.update_progress(task_id, i + 1, steps)
            await asyncio.sleep(0.1)


class TaskTestHelper:
    """Утилиты для тестирования задач"""
    
    @staticmethod
    def create_test_task(name: str = "test_task", **kwargs) -> TaskInfo:
        """Создать тестовую задачу"""
        return TaskInfo(
            id=f"test-{uuid.uuid4()}",
            name=name,
            status=TaskStatus.PENDING,
            **kwargs
        )
    
    @staticmethod
    async def wait_for_task_completion(
        client: TestClient,
        task_id: str,
        timeout: int = 30,
        interval: float = 0.5
    ) -> TaskInfo:
        """Ждать завершения задачи"""
        start = time.time()
        
        while time.time() - start < timeout:
            response = client.get(f"/api/v1/tasks/{task_id}")
            task = TaskInfo(**response.json())
            
            if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
                return task
            
            await asyncio.sleep(interval)
        
        raise TimeoutError(f"Task {task_id} did not complete in {timeout}s")
```

---

## 10. ⚠️ Потенциальные Проблемы и Решения

| Проблема | Решение |
|----------|---------|
| **Потеря задач при перезапуске** | Redis AOF persistence, duplicate detection |
| **Зависшие задачи** | Timeout + watchdog, cleanup job |
| **Переполнение памяти (результаты)** | TTL на результаты, external storage для больших |
| **Отмена не работает** | Periodic cancellation check в коде задачи |
| **Дублирование задач** | Idempotency keys, deduplication window |
| **Очереди забиваются** | Priority queues, rate limiting на submission |
| **Нет прогресса в логах** | Structured logging с task_id в контексте |

---

## 11. ✅ Чеклист Готовности Task System

- [ ] Arq worker integration
- [ ] Task registry implementation
- [ ] Task status storage (Redis)
- [ ] TaskContext for progress tracking
- [ ] @api.async_task decorator
- [ ] Task API endpoints (submit, status, cancel, result)
- [ ] Cron job support
- [ ] Retry mechanism
- [ ] Cancellation support
- [ ] CLI for worker management
- [ ] Unit тесты
- [ ] Integration тесты
- [ ] Документация API

