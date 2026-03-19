# pyapifw/__init__.py
"""
PyApiFw - Modern Python API Framework
"""

__version__ = "0.1.0"

from pyapifw.core.application import ServiceRunner
from pyapifw.core.config import AppConfig
from pyapifw.core.container import DIContainer, Scope
from pyapifw.core.context import (
    ContextManager,
    ApiContext,
    RequestContext,
    UserContext,
    get_context,
    get_request,
    get_user
)

__all__ = [
    "ServiceRunner",
    "AppConfig",
    "DIContainer",
    "Scope",
    "ContextManager",
    "ApiContext",
    "RequestContext",
    "UserContext",
    "get_context",
    "get_request",
    "get_user",
]
