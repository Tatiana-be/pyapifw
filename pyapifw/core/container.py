# pyapifw/core/container.py
"""
Dependency Injection Container
"""

from typing import Dict, Type, Any, Callable, Optional, Generic, TypeVar
from contextvars import ContextVar
from enum import Enum
import asyncio

T = TypeVar("T")


class Scope(Enum):
    SINGLETON = "singleton"
    SCOPED = "scoped"
    TRANSIENT = "transient"


class ServiceRegistration:
    """Service registration metadata"""

    def __init__(
        self,
        service_type: Type,
        implementation: Type = None,
        factory: Callable = None,
        instance: Any = None,
        scope: Scope = Scope.SINGLETON
    ):
        self.service_type = service_type
        self.implementation = implementation or service_type
        self.factory = factory
        self.instance = instance
        self.scope = scope
        self._singleton_instance: Optional[Any] = None


class DIContainer:
    """Dependency Injection Container"""

    def __init__(self):
        self._registrations: Dict[Type, ServiceRegistration] = {}
        self._scoped_instances: ContextVar[Dict[Type, Any]] = ContextVar(
            "scoped_instances",
            default={}
        )
        self._lock = asyncio.Lock()

    def register(
        self,
        service_type: Type[T],
        implementation: Type[T] = None,
        factory: Callable[..., T] = None,
        instance: T = None,
        scope: Scope = Scope.SINGLETON
    ) -> "DIContainer":
        """Register a service"""

        registration = ServiceRegistration(
            service_type=service_type,
            implementation=implementation,
            factory=factory,
            instance=instance,
            scope=scope
        )

        self._registrations[service_type] = registration
        return self

    def register_instance(
        self,
        service_type: Type[T],
        instance: T
    ) -> "DIContainer":
        """Register a singleton instance"""
        return self.register(service_type, instance=instance, scope=Scope.SINGLETON)

    def register_factory(
        self,
        service_type: Type[T],
        factory: Callable[..., T],
        scope: Scope = Scope.TRANSIENT
    ) -> "DIContainer":
        """Register a factory"""
        return self.register(service_type, factory=factory, scope=scope)

    async def resolve(self, service_type: Type[T]) -> T:
        """Resolve a service"""

        registration = self._registrations.get(service_type)

        if not registration:
            raise ValueError(f"Service {service_type} not registered")

        # Return instance if registered
        if registration.instance is not None:
            return registration.instance

        # Handle singleton
        if registration.scope == Scope.SINGLETON:
            async with self._lock:
                if registration._singleton_instance is None:
                    registration._singleton_instance = await self._create_instance(registration)
                return registration._singleton_instance

        # Handle scoped
        if registration.scope == Scope.SCOPED:
            scoped = self._scoped_instances.get()
            if service_type not in scoped:
                scoped[service_type] = await self._create_instance(registration)
                self._scoped_instances.set(scoped)
            return scoped[service_type]

        # Handle transient
        return await self._create_instance(registration)

    async def _create_instance(self, registration: ServiceRegistration) -> Any:
        """Create service instance"""

        if registration.factory:
            if asyncio.iscoroutinefunction(registration.factory):
                return await registration.factory()
            return registration.factory()

        # Auto-wire dependencies
        impl = registration.implementation
        sig = asyncio.signature(impl.__init__) if hasattr(impl, "__init__") else None

        if sig:
            kwargs = {}
            for param_name, param in sig.parameters.items():
                if param_name == "self":
                    continue

                param_type = param.annotation
                if param_type != asyncio.Parameter.empty:
                    try:
                        kwargs[param_name] = await self.resolve(param_type)
                    except ValueError:
                        if param.default != asyncio.Parameter.empty:
                            kwargs[param_name] = param.default

            return impl(**kwargs)

        return impl()

    def create_scope(self) -> "ScopedContext":
        """Create a new scope"""
        return ScopedContext(self)

    def clear(self):
        """Clear all registrations"""
        self._registrations.clear()
        self._scoped_instances.set({})


class ScopedContext:
    """Scoped context manager"""

    def __init__(self, container: DIContainer):
        self.container = container
        self._token = None

    async def __aenter__(self) -> DIContainer:
        self._token = self.container._scoped_instances.set({})
        return self.container

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._token:
            self.container._scoped_instances.reset(self._token)
