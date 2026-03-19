# pyapifw/core/application.py
"""
Application Entry Point
"""

from typing import Optional, List, Callable
from pyapifw.core.config import AppConfig
from pyapifw.core.container import DIContainer
from pyapifw.core.context import ContextManager, ApiContext
import asyncio
import signal


class ServiceRunner:
    """Main application runner"""

    def __init__(self, config: AppConfig):
        self.config = config
        self.container = DIContainer()
        self._startup_hooks: List[Callable] = []
        self._shutdown_hooks: List[Callable] = []
        self._running = False

    @classmethod
    def from_config(cls, config_path: Optional[str] = None) -> "ServiceRunner":
        """Create from config file"""
        config = AppConfig.load(config_path)
        return cls(config)

    def register_service(self, service_type, implementation=None, **kwargs):
        """Register a service in DI container"""
        self.container.register(service_type, implementation, **kwargs)
        return self

    def on_startup(self, hook: Callable):
        """Register startup hook"""
        self._startup_hooks.append(hook)
        return hook

    def on_shutdown(self, hook: Callable):
        """Register shutdown hook"""
        self._shutdown_hooks.append(hook)
        return hook

    async def initialize(self):
        """Initialize application"""
        # Register core services
        self.container.register_instance(AppConfig, self.config)
        self.container.register_instance(DIContainer, self.container)

        # Run startup hooks
        for hook in self._startup_hooks:
            if asyncio.iscoroutinefunction(hook):
                await hook()
            else:
                hook()

    async def shutdown(self):
        """Shutdown application"""
        # Run shutdown hooks
        for hook in self._shutdown_hooks:
            if asyncio.iscoroutinefunction(hook):
                await hook()
            else:
                hook()

        self._running = False

    def run(self, host: str = None, port: int = None):
        """Run the application"""
        host = host or self.config.server.host
        port = port or self.config.server.port

        asyncio.run(self._run_async(host, port))

    async def _run_async(self, host: str, port: int):
        """Async run"""
        await self.initialize()

        self._running = True

        # Setup signal handlers
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, lambda: asyncio.create_task(self._shutdown_signal()))

        print(f"🚀 PyApiFw running at http://{host}:{port}")
        print(f"📖 Environment: {self.config.environment.value}")
        print(f"🔧 Debug: {self.config.server.debug}")

        # Keep running
        while self._running:
            await asyncio.sleep(1)

    async def _shutdown_signal(self):
        """Handle shutdown signal"""
        print("\n⚠️  Shutdown signal received")
        await self.shutdown()
        print("✓ Shutdown complete")
