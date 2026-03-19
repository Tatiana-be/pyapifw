# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is **pyapifw** - a Python API framework project in the design phase. The repository contains detailed architectural documentation for building a modern, multi-protocol API framework focused on developer productivity. The framework aims to provide infrastructure so developers can focus only on business logic.

## Key Architectural Documents

The project is documented through comprehensive Markdown files:

- **ARCHITECTURE.md** - Overall architecture, module structure, configuration schema, and roadmap
- **Core.md** - Core framework layer design (application runner, DI container, context management)
- **Middleware.md** - Middleware pipeline system with priorities and dependencies
- **DecoratorSystem.md** - Declarative API design through decorators (`@api.action`, `@api.async_task`, etc.)
- **ValidationLayer.md** - Pydantic V2 validation with custom validators and schema management
- **ErrorHandling.md** - Global exception handling, recovery strategies, and protocol translation
- **REST_Adapter.md** - REST adapter implementation using Starlette
- **TaskSystem.md** - Asynchronous task system with Arq + Redis integration
- **TestingFramework.md** - Testing strategy and utilities
- **Configuraton.md** - YAML-based configuration system with environment variables
- **DeploymentTemplates.md** - Docker, Kubernetes, and cloud deployment templates
- **DocumentationGenerator.md** - OpenAPI/Swagger documentation generation
- **CLI_Tool.md** - Command-line interface for project management
- **COMPARISION.md** - Comparison with other frameworks (FastAPI, Django, etc.)

## Project Structure (Planned)

Based on ARCHITECTURE.md, the framework will have this module structure:

```
pyapifw/
├── core/           # Application runner, config, DI container, lifecycle
├── adapters/       # Protocol adapters (REST, GraphQL, gRPC)
├── middleware/     # Auth, CORS, logging, metrics, rate limiting, tracing
├── tasks/          # Async task manager (Arq integration)
├── schemas/        # Pydantic models for errors, pagination, etc.
├── utils/          # Decorators, helpers, error utilities
├── errors/         # Error handling system
└── tests/          # Framework tests
```

## Current State

- **Phase**: Architectural design documentation complete
- **Code**: No implementation code yet - only design documents
- **Next Steps**: Begin implementation following the roadmap in ARCHITECTURE.md

## Development Commands

Since this is a design-phase project, typical development commands don't exist yet. When implementation begins:

1. **Setup virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

2. **Install dependencies** (once `pyproject.toml` or `requirements.txt` exists):
   ```bash
   pip install -e .
   ```

3. **Run tests** (once test suite exists):
   ```bash
   pytest tests/
   ```

4. **Generate documentation**:
   ```bash
   # Based on DocumentationGenerator.md design
   ```

## Key Design Patterns

1. **Multi-protocol support**: Pluggable adapters for REST, GraphQL, and gRPC
2. **Declarative API**: Decorator-based endpoint definition (`@api.action`)
3. **Dependency Injection**: Contextvars-based DI container for scoped dependencies
4. **Middleware Pipeline**: Ordered middleware with priority system
5. **Unified Error Handling**: Consistent error responses across all protocols
6. **Async Task System**: Background processing with Arq + Redis
7. **Streaming Support**: SSE, WebSocket, and gRPC streaming

## Implementation Roadmap (from ARCHITECTURE.md)

1. **Phase 1** (Sprint 1-2): Core, REST Adapter, Config, DI
2. **Phase 2** (Sprint 3-4): Middleware, Auth, Validation, Error Handling
3. **Phase 3** (Sprint 5-6): Task System, Redis Integration
4. **Phase 4** (Sprint 7-8): Streaming (SSE), Logging, Metrics
5. **Phase 5** (Sprint 9-10): GraphQL Adapter, gRPC Adapter
6. **Phase 6** (Sprint 11-12): Documentation, Testing Tools, Docker

## Working with Claude Code

When asked to implement features:

1. **Reference the design documents** - All components are already designed in detail
2. **Follow the module structure** - Use the planned structure from ARCHITECTURE.md
3. **Check for existing patterns** - Look at similar sections in design docs for implementation patterns
4. **Start with Core** - Implement core components first as per the roadmap

When asked to review architecture:
- Read the relevant `.md` files for detailed design
- Compare with industry best practices
- Suggest improvements based on the comprehensive existing analysis

## Important Notes

- This is a **design repository** - implementation code doesn't exist yet
- All architectural decisions are documented in the `.md` files
- The framework targets Python 3.8+ with async/await support
- Configuration uses YAML files with environment variable substitution
- Error handling includes recovery strategies (retry, circuit breaker, fallback)