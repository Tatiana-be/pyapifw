# pyapifw/core/context.py
"""
Request Context Management using contextvars
"""

from contextvars import ContextVar, copy_context
from typing import Optional, Dict, Any, TypeVar, Generic
from dataclasses import dataclass, field
from datetime import datetime
import uuid

T = TypeVar("T")


@dataclass
class RequestContext:
    """Request context data"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    method: str = ""
    path: str = ""
    headers: Dict[str, str] = field(default_factory=dict)
    query_params: Dict[str, str] = field(default_factory=dict)
    client_ip: Optional[str] = None
    started_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserContext:
    """User context data"""
    id: Optional[str] = None
    email: Optional[str] = None
    roles: list = field(default_factory=list)
    is_authenticated: bool = False


@dataclass
class ApiContext:
    """Main API context"""
    request: RequestContext = field(default_factory=RequestContext)
    user: Optional[UserContext] = None
    services: Dict[str, Any] = field(default_factory=dict)
    state: Dict[str, Any] = field(default_factory=dict)

    def get_service(self, name: str) -> Any:
        return self.services.get(name)

    def set_service(self, name: str, service: Any) -> None:
        self.services[name] = service


# Context variable
_context_var: ContextVar[ApiContext] = ContextVar("api_context")


class ContextManager:
    """Context manager for API context"""

    @staticmethod
    def get() -> ApiContext:
        """Get current context"""
        try:
            return _context_var.get()
        except LookupError:
            return ApiContext()

    @staticmethod
    def set(context: ApiContext) -> Any:
        """Set current context"""
        return _context_var.set(context)

    @staticmethod
    def reset(token: Any) -> None:
        """Reset context"""
        _context_var.reset(token)

    @staticmethod
    def copy() -> ApiContext:
        """Copy current context"""
        ctx = ContextManager.get()
        return ApiContext(
            request=ctx.request,
            user=ctx.user,
            services=ctx.services.copy(),
            state=ctx.state.copy()
        )

    @staticmethod
    async def run_in_context(context: ApiContext, func, *args, **kwargs):
        """Run function in context"""
        token = ContextManager.set(context)
        try:
            if asyncio.iscoroutinefunction(func):
                return await func(*args, **kwargs)
            return func(*args, **kwargs)
        finally:
            ContextManager.reset(token)


# Convenience functions
def get_context() -> ApiContext:
    """Get current API context"""
    return ContextManager.get()


def get_request() -> RequestContext:
    """Get current request context"""
    return ContextManager.get().request


def get_user() -> Optional[UserContext]:
    """Get current user context"""
    return ContextManager.get().user
