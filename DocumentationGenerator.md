# 📚 Детальное Проектирование: Documentation Generator (Auto-Docs for API, Config, Decorators)

Documentation Generator — это **система автоматической документации** фреймворка. Генерирует полную документацию для API, конфигурации, декораторов и кода без ручного вмешательства.

---

## 1. 📐 Архитектура Documentation Generator

```
┌─────────────────────────────────────────────────────────────────────────┐
│                DOCUMENTATION GENERATOR ARCHITECTURE                     │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  Documentation Sources                                                  │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐           │
│  │  API Handlers   │ │  Config Models  │ │  Decorators     │           │
│  │  (@api.action)  │ │  (Pydantic)     │ │  Metadata       │           │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘           │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐           │
│  │  Code Docstrings│ │  Type Hints    │ │  Examples       │           │
│  │  (Google/Sphinx)│ │  (Annotations)  │ │  (Test Cases)   │           │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘           │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Documentation Extractor                                                │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  AST Parser                                                       │  │
│  │  • Parse Python source files                                      │  │
│  │  • Extract docstrings                                             │  │
│  │  • Extract type hints                                             │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Schema Extractor                                                 │  │
│  │  • Pydantic model introspection                                   │  │
│  │  • JSON Schema generation                                         │  │
│  │  • Field metadata extraction                                      │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Handler Registry Scanner                                         │  │
│  │  • Scan @api.action decorators                                    │  │
│  │  • Extract endpoint metadata                                      │  │
│  │  • Build route documentation                                      │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Documentation Generator                                                │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  OpenAPI Generator                                                │  │
│  │  • OpenAPI 3.0 schema                                             │  │
│  │  • Swagger UI integration                                         │  │
│  │  • ReDoc integration                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Config Docs Generator                                            │  │
│  │  • YAML/JSON config documentation                                 │  │
│  │  • Environment variable docs                                      │  │
│  │  • Secrets documentation                                          │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  API Reference Generator                                          │  │
│  │  • Markdown documentation                                         │  │
│  │  • HTML documentation                                             │  │
│  │  • PDF documentation                                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Documentation Output                                                   │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │
│  │  OpenAPI    │ │  Markdown   │ │  HTML Site  │ │  PDF        │       │
│  │  JSON       │ │  Files      │ │  (MkDocs)   │ │  Export     │       │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 OpenAPI Documentation Generator

### 2.1. OpenAPI Generator Implementation

```python
# ============================================
# OPENAPI GENERATOR
# ============================================

from typing import Dict, List, Any, Optional
from pyapifw.decorators.registry import HandlerRegistry
from pyapifw.config.models import AppConfig
import json

class OpenAPIGenerator:
    """Генератор OpenAPI документации"""
    
    def __init__(
        self,
        config: AppConfig,
        handler_registry: HandlerRegistry,
        version: str = "3.0.3"
    ):
        self.config = config
        self.registry = handler_registry
        self.version = version
    
    def generate(self) -> Dict[str, Any]:
        """Сгенерировать OpenAPI схему"""
        
        spec = {
            "openapi": self.version,
            "info": self._build_info(),
            "servers": self._build_servers(),
            "paths": self._build_paths(),
            "components": self._build_components(),
            "security": self._build_security(),
            "tags": self._build_tags(),
        }
        
        return spec
    
    def _build_info(self) -> Dict[str, Any]:
        """Построить info секцию"""
        return {
            "title": self.config.app_name,
            "version": self.config.app_version,
            "description": self.config.app_description,
            "contact": {
                "name": "API Support",
                "email": "support@example.com",
                "url": "https://example.com/support"
            },
            "license": {
                "name": "MIT",
                "url": "https://opensource.org/licenses/MIT"
            }
        }
    
    def _build_servers(self) -> List[Dict[str, str]]:
        """Построить servers секцию"""
        servers = []
        
        if self.config.is_production:
            servers.append({
                "url": "https://api.example.com/v1",
                "description": "Production server"
            })
        else:
            servers.append({
                "url": f"http://localhost:{self.config.server.port}",
                "description": "Development server"
            })
        
        return servers
    
    def _build_paths(self) -> Dict[str, Any]:
        """Построить paths секцию"""
        paths = {}
        
        for handler in self.registry.get_all():
            if handler.include_in_schema:
                path_spec = self._build_path_spec(handler)
                
                if handler.path not in paths:
                    paths[handler.path] = {}
                
                paths[handler.path][handler.method.lower()] = path_spec
        
        return paths
    
    def _build_path_spec(self, handler) -> Dict[str, Any]:
        """Построить спецификацию для endpoint"""
        
        spec = {
            "summary": handler.summary or handler.name,
            "description": handler.description or "",
            "operationId": f"{handler.method.lower()}_{handler.name}",
            "tags": handler.tags or ["default"],
            "parameters": self._build_parameters(handler),
            "requestBody": self._build_request_body(handler),
            "responses": self._build_responses(handler),
            "security": self._build_endpoint_security(handler),
            "deprecated": handler.deprecated,
        }
        
        # Remove None values
        return {k: v for k, v in spec.items() if v is not None}
    
    def _build_parameters(self, handler) -> List[Dict[str, Any]]:
        """Построить параметры запроса"""
        parameters = []
        
        for param in handler.parameters:
            if param.location in ["path", "query", "header", "cookie"]:
                param_spec = {
                    "name": param.name,
                    "in": param.location,
                    "required": param.required,
                    "schema": self._build_schema(param.type),
                    "description": param.description or "",
                }
                
                if param.default is not None:
                    param_spec["schema"]["default"] = param.default
                
                parameters.append(param_spec)
        
        return parameters
    
    def _build_request_body(self, handler) -> Optional[Dict[str, Any]]:
        """Построить тело запроса"""
        
        if not handler.request_model:
            return None
        
        return {
            "required": True,
            "content": {
                "application/json": {
                    "schema": self._get_schema_ref(handler.request_model)
                }
            }
        }
    
    def _build_responses(self, handler) -> Dict[str, Any]:
        """Построить ответы"""
        
        responses = {
            "200": {
                "description": "Successful response",
                "content": {
                    "application/json": {
                        "schema": self._get_schema_ref(handler.response_model)
                    }
                }
            },
            "400": {
                "description": "Bad request",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"}
                    }
                }
            },
            "401": {
                "description": "Unauthorized",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"}
                    }
                }
            },
            "500": {
                "description": "Internal server error",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"}
                    }
                }
            },
        }
        
        # Add status code from handler
        if handler.status_code != 200:
            responses[str(handler.status_code)] = responses.pop("200")
        
        return responses
    
    def _build_components(self) -> Dict[str, Any]:
        """Построить components секцию"""
        
        schemas = {
            "Error": {
                "type": "object",
                "properties": {
                    "error": {
                        "type": "object",
                        "properties": {
                            "code": {"type": "string"},
                            "message": {"type": "string"},
                            "type": {"type": "string"},
                            "details": {"type": "array", "items": {"type": "object"}},
                            "trace_id": {"type": "string"},
                            "timestamp": {"type": "string", "format": "date-time"},
                        }
                    }
                }
            }
        }
        
        # Add all Pydantic models
        for model in self._get_all_models():
            schemas[model.__name__] = self._build_schema(model)
        
        return {
            "schemas": schemas,
            "securitySchemes": {
                "bearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT"
                },
                "apiKey": {
                    "type": "apiKey",
                    "in": "header",
                    "name": "X-API-Key"
                }
            }
        }
    
    def _build_schema(self, model) -> Dict[str, Any]:
        """Построить JSON схему для модели"""
        
        from pydantic import BaseModel
        
        if not issubclass(model, BaseModel):
            return {"type": "object"}
        
        return model.model_json_schema()
    
    def _get_schema_ref(self, model) -> Dict[str, str]:
        """Получить ссылку на схему"""
        if model is None:
            return {"type": "object"}
        return {"$ref": f"#/components/schemas/{model.__name__}"}
    
    def _build_security(self) -> List[Dict[str, List[str]]]:
        """Построить глобальную security секцию"""
        return [{"bearerAuth": []}]
    
    def _build_endpoint_security(self, handler) -> Optional[List[Dict]]:
        """Построить security для endpoint"""
        
        if not handler.middlewares:
            return None
        
        # Check if auth is required
        for mw in handler.middlewares:
            if "auth" in str(mw).lower():
                return [{"bearerAuth": []}]
        
        return None
    
    def _build_tags(self) -> List[Dict[str, str]]:
        """Построить tags секцию"""
        
        tags = set()
        for handler in self.registry.get_all():
            tags.update(handler.tags or ["default"])
        
        return [{"name": tag, "description": f"{tag} operations"} for tag in sorted(tags)]
    
    def _get_all_models(self) -> List:
        """Получить все Pydantic модели"""
        models = []
        
        for handler in self.registry.get_all():
            if handler.request_model:
                models.append(handler.request_model)
            if handler.response_model:
                models.append(handler.response_model)
        
        return models
    
    def save(self, path: str) -> None:
        """Сохранить OpenAPI схему в файл"""
        
        spec = self.generate()
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(spec, f, indent=2, ensure_ascii=False)
    
    def to_yaml(self) -> str:
        """Конвертировать в YAML"""
        
        import yaml
        spec = self.generate()
        return yaml.dump(spec, default_flow_style=False, allow_unicode=True)
```

### 2.2. Swagger UI & ReDoc Integration

```python
# ============================================
# SWAGGER UI INTEGRATION
# ============================================

from starlette.responses import HTMLResponse
from starlette.requests import Request

class SwaggerUI:
    """Swagger UI интеграция"""
    
    HTML_TEMPLATE = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title} - Swagger UI</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
        <style>
            html {{ box-sizing: border-box; }}
            *, *:before, *:after {{ box-sizing: inherit; }}
            body {{ margin: 0; background: #fafafa; }}
        </style>
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
        <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-standalone-preset.js"></script>
        <script>
            window.onload = function() {{
                SwaggerUIBundle({{
                    url: "{openapi_url}",
                    dom_id: '#swagger-ui',
                    deepLinking: true,
                    presets: [
                        SwaggerUIBundle.presets.apis,
                        SwaggerUIStandalonePreset
                    ],
                    plugins: [
                        SwaggerUIBundle.plugins.DownloadUrl
                    ],
                    layout: "StandaloneLayout",
                    validatorUrl: null,
                }});
            }};
        </script>
    </body>
    </html>
    """
    
    @classmethod
    def render(cls, openapi_url: str, title: str = "API Documentation") -> HTMLResponse:
        """Рендерить Swagger UI страницу"""
        
        html = cls.HTML_TEMPLATE.format(
            openapi_url=openapi_url,
            title=title
        )
        
        return HTMLResponse(content=html)


# ============================================
# REDOC INTEGRATION
# ============================================

class ReDoc:
    """ReDoc интеграция"""
    
    HTML_TEMPLATE = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title} - ReDoc</title>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link href="https://fonts.googleapis.com/css?family=Montserrat:300,400,700|Roboto:300,400,700" rel="stylesheet">
        <style>
            body {{ margin: 0; padding: 0; }}
        </style>
    </head>
    <body>
        <redoc spec-url="{openapi_url}"></redoc>
        <script src="https://cdn.redoc.ly/redoc/latest/bundles/redoc.standalone.js"></script>
    </body>
    </html>
    """
    
    @classmethod
    def render(cls, openapi_url: str, title: str = "API Documentation") -> HTMLResponse:
        """Рендерить ReDoc страницу"""
        
        html = cls.HTML_TEMPLATE.format(
            openapi_url=openapi_url,
            title=title
        )
        
        return HTMLResponse(content=html)
```

---

## 3. 📋 Configuration Documentation Generator

### 3.1. Config Docs Generator

```python
# ============================================
# CONFIGURATION DOCUMENTATION GENERATOR
# ============================================

from typing import Dict, List, Any
from pydantic import BaseModel
import inspect

class ConfigDocsGenerator:
    """Генератор документации конфигурации"""
    
    def __init__(self, config_class: BaseModel):
        self.config_class = config_class
    
    def generate_markdown(self) -> str:
        """Сгенерировать Markdown документацию"""
        
        lines = [
            "# Configuration Reference",
            "",
            "Complete reference for all configuration options.",
            "",
        ]
        
        # Generate docs for each nested config
        for field_name, field_info in self.config_class.model_fields.items():
            field_type = field_info.annotation
            
            if hasattr(field_type, "model_fields"):
                lines.extend(self._generate_section(field_name, field_type))
        
        return "\n".join(lines)
    
    def _generate_section(self, name: str, model_class: BaseModel) -> List[str]:
        """Сгенерировать секцию для модели"""
        
        lines = [
            f"## {name.title().replace('_', ' ')}",
            "",
            self._get_docstring(model_class),
            "",
            "| Field | Type | Default | Description |",
            "|-------|------|---------|-------------|",
        ]
        
        for field_name, field_info in model_class.model_fields.items():
            default = field_info.default
            if default is None:
                default = "-"
            elif isinstance(default, bool):
                default = str(default).lower()
            elif isinstance(default, str):
                default = f"`{default}`"
            
            description = field_info.description or "-"
            field_type = self._format_type(field_info.annotation)
            
            lines.append(
                f"| `{field_name}` | {field_type} | {default} | {description} |"
            )
        
        lines.append("")
        return lines
    
    def _get_docstring(self, model_class: BaseModel) -> str:
        """Получить docstring модели"""
        return model_class.__doc__ or ""
    
    def _format_type(self, type_hint) -> str:
        """Форматировать тип для документации"""
        
        type_str = str(type_hint)
        
        # Clean up typing module names
        type_str = type_str.replace("typing.", "")
        type_str = type_str.replace("pyapifw.config.models.", "")
        
        return f"`{type_str}`"
    
    def generate_env_vars(self) -> str:
        """Сгенерировать документацию переменных окружения"""
        
        lines = [
            "# Environment Variables",
            "",
            "All configuration options can be overridden via environment variables.",
            "",
            "Prefix: `PYAPIFW_`",
            "",
            "Nested values use double underscore: `PYAPIFW_SERVER__PORT`",
            "",
            "## Common Variables",
            "",
        ]
        
        env_vars = {
            "PYAPIFW_ENVIRONMENT": "Application environment (development, staging, production)",
            "PYAPIFW_DEBUG": "Enable debug mode (true/false)",
            "PYAPIFW_SERVER__PORT": "Server port number",
            "PYAPIFW_SERVER__HOST": "Server host address",
            "PYAPIFW_DATABASE__URL": "Database connection URL",
            "PYAPIFW_REDIS__HOST": "Redis host address",
            "PYAPIFW_REDIS__PORT": "Redis port number",
            "PYAPIFW_SECURITY__JWT_SECRET": "JWT secret key",
            "PYAPIFW_LOG_LEVEL": "Logging level (DEBUG, INFO, WARNING, ERROR)",
        }
        
        lines.append("| Variable | Description |")
        lines.append("|----------|-------------|")
        
        for var, desc in env_vars.items():
            lines.append(f"| `{var}` | {desc} |")
        
        lines.append("")
        return "\n".join(lines)
    
    def save(self, path: str) -> None:
        """Сохранить документацию в файл"""
        
        content = self.generate_markdown()
        content += "\n" + self.generate_env_vars()
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
```

### 3.2. Example Configuration Documentation Output

```markdown
# Configuration Reference

Complete reference for all configuration options.

## Server

Server configuration settings.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `host` | `str` | `0.0.0.0` | Host for binding |
| `port` | `int` | `8000` | Port number |
| `workers` | `int` | `4` | Number of workers |
| `timeout` | `int` | `30` | Request timeout |
| `ssl_enabled` | `bool` | `false` | Enable SSL |

## Database

Database connection configuration.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `enabled` | `bool` | `true` | Enable database |
| `type` | `DatabaseType` | `postgresql` | Database type |
| `url` | `str` | `-` | Database URL |
| `pool_size` | `int` | `10` | Connection pool size |

## Security

Security and authentication settings.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `jwt_secret` | `str` | `-` | JWT secret key |
| `jwt_algorithm` | `str` | `HS256` | JWT algorithm |
| `jwt_expire` | `int` | `3600` | JWT expiry (seconds) |
```

---

## 4. 📖 API Reference Generator

### 4.1. API Reference Generator

```python
# ============================================
# API REFERENCE GENERATOR
# ============================================

from typing import List, Dict, Any
from pyapifw.decorators.registry import HandlerRegistry

class APIReferenceGenerator:
    """Генератор API референса"""
    
    def __init__(self, registry: HandlerRegistry):
        self.registry = registry
    
    def generate_markdown(self) -> str:
        """Сгенерировать Markdown API референс"""
        
        lines = [
            "# API Reference",
            "",
            "Complete API reference for all endpoints.",
            "",
            "---",
            "",
        ]
        
        # Group by tags
        handlers_by_tag = self._group_by_tag()
        
        for tag, handlers in sorted(handlers_by_tag.items()):
            lines.extend(self._generate_tag_section(tag, handlers))
        
        return "\n".join(lines)
    
    def _group_by_tag(self) -> Dict[str, List]:
        """Сгруппировать handlers по тегам"""
        
        groups = {}
        
        for handler in self.registry.get_all():
            tags = handler.tags or ["default"]
            
            for tag in tags:
                if tag not in groups:
                    groups[tag] = []
                groups[tag].append(handler)
        
        return groups
    
    def _generate_tag_section(self, tag: str, handlers: List) -> List[str]:
        """Сгенерировать секцию для тега"""
        
        lines = [
            f"## {tag.title()}",
            "",
        ]
        
        for handler in handlers:
            lines.extend(self._generate_endpoint_doc(handler))
            lines.append("")
        
        return lines
    
    def _generate_endpoint_doc(self, handler) -> List[str]:
        """Сгенерировать документацию для endpoint"""
        
        lines = [
            f"### `{handler.method}` {handler.path}",
            "",
            f"{handler.summary or handler.name}",
            "",
        ]
        
        if handler.description:
            lines.extend([
                f"{handler.description}",
                "",
            ])
        
        # Parameters
        if handler.parameters:
            lines.append("**Parameters:**")
            lines.append("")
            
            for param in handler.parameters:
                required = "(required)" if param.required else "(optional)"
                lines.append(
                    f"- `{param.name}` ({param.type.__name__}) {required}: "
                    f"{param.description or ''}"
                )
            
            lines.append("")
        
        # Request body
        if handler.request_model:
            lines.append("**Request Body:**")
            lines.append("")
            lines.append(f"```json")
            lines.append(f"{self._generate_example(handler.request_model)}")
            lines.append(f"```")
            lines.append("")
        
        # Response
        if handler.response_model:
            lines.append("**Response:**")
            lines.append("")
            lines.append(f"```json")
            lines.append(f"{self._generate_example(handler.response_model)}")
            lines.append(f"```")
            lines.append("")
        
        # Status codes
        lines.append("**Status Codes:**")
        lines.append("")
        lines.append(f"- `{handler.status_code}` - Success")
        lines.append(f"- `400` - Bad request")
        lines.append(f"- `401` - Unauthorized")
        lines.append(f"- `500` - Internal error")
        lines.append("")
        
        return lines
    
    def _generate_example(self, model) -> str:
        """Сгенерировать пример JSON"""
        
        import json
        from pydantic import BaseModel
        
        if not issubclass(model, BaseModel):
            return "{}"
        
        # Try to create instance with defaults
        try:
            instance = model()
            return json.dumps(instance.model_dump(mode="json"), indent=2)
        except:
            return "{}"
    
    def save(self, path: str) -> None:
        """Сохранить в файл"""
        
        content = self.generate_markdown()
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
```

### 4.2. Decorator Documentation Generator

```python
# ============================================
# DECORATOR DOCUMENTATION GENERATOR
# ============================================

import inspect
from typing import Dict, List, Any

class DecoratorDocsGenerator:
    """Генератор документации декораторов"""
    
    def __init__(self, decorators_module):
        self.decorators_module = decorators_module
    
    def generate_markdown(self) -> str:
        """Сгенерировать Markdown документацию декораторов"""
        
        lines = [
            "# Decorator Reference",
            "",
            "Complete reference for all framework decorators.",
            "",
            "---",
            "",
        ]
        
        # Find all decorator functions
        decorators = self._find_decorators()
        
        for name, decorator in decorators.items():
            lines.extend(self._generate_decorator_doc(name, decorator))
            lines.append("")
        
        return "\n".join(lines)
    
    def _find_decorators(self) -> Dict[str, Any]:
        """Найти все декораторы в модуле"""
        
        decorators = {}
        
        for name in dir(self.decorators_module):
            obj = getattr(self.decorators_module, name)
            
            if callable(obj) and name.startswith(("api_", "@")):
                decorators[name] = obj
        
        return decorators
    
    def _generate_decorator_doc(self, name: str, decorator) -> List[str]:
        """Сгенерировать документацию для декоратора"""
        
        lines = [
            f"## `{name}`",
            "",
            self._get_docstring(decorator),
            "",
            "**Parameters:**",
            "",
        ]
        
        # Get signature
        sig = inspect.signature(decorator)
        
        for param_name, param in sig.parameters.items():
            default = param.default
            default_str = f" (default: `{default}`)" if default != inspect.Parameter.empty else ""
            
            lines.append(f"- `{param_name}`{default_str}")
        
        lines.append("")
        lines.append("**Example:**")
        lines.append("")
        lines.append("```python")
        lines.append(self._generate_example(name))
        lines.append("```")
        lines.append("")
        
        return lines
    
    def _get_docstring(self, decorator) -> str:
        """Получить docstring декоратора"""
        return decorator.__doc__ or "No description available."
    
    def _generate_example(self, name: str) -> str:
        """Сгенерировать пример использования"""
        
        examples = {
            "api.action": """
@api.action(
    path="/users",
    method="POST",
    tags=["Users"]
)
async def create_user(data: CreateUserSchema) -> UserSchema:
    return await user_service.create(data)
""",
            "api.async_task": """
@api.async_task(
    name="export_data",
    queue="default",
    timeout=300
)
async def export_data(format: str = "csv"):
    await export_service.run(format)
""",
            "api.auth_required": """
@api.action(path="/admin")
@api.auth_required(roles=["admin"])
async def admin_action():
    pass
""",
        }
        
        return examples.get(name, "# Example not available")
    
    def save(self, path: str) -> None:
        """Сохранить в файл"""
        
        content = self.generate_markdown()
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
```

---

## 5. 🌐 Documentation Site Generator (MkDocs Integration)

### 5.1. MkDocs Site Generator

```python
# ============================================
# MKDOCS SITE GENERATOR
# ============================================

from pathlib import Path
from typing import Dict, List, Any
import yaml

class MkDocsGenerator:
    """Генератор сайта документации (MkDocs)"""
    
    def __init__(
        self,
        output_dir: str = "docs",
        site_name: str = "PyApiFw Documentation"
    ):
        self.output_dir = Path(output_dir)
        self.site_name = site_name
    
    def generate(self, config: Dict[str, Any] = None) -> None:
        """Сгенерировать сайт документации"""
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate mkdocs.yml
        self._generate_mkdocs_config(config)
        
        # Generate documentation pages
        self._generate_pages()
        
        # Generate navigation
        self._generate_navigation()
    
    def _generate_mkdocs_config(self, config: Dict[str, Any] = None) -> None:
        """Сгенерировать mkdocs.yml"""
        
        mkdocs_config = {
            "site_name": self.site_name,
            "site_description": "PyApiFw Framework Documentation",
            "site_url": "https://docs.pyapifw.com",
            "repo_url": "https://github.com/pyapifw/pyapifw",
            "repo_name": "pyapifw/pyapifw",
            
            "theme": {
                "name": "material",
                "palette": {
                    "scheme": "default",
                    "primary": "indigo",
                    "accent": "indigo"
                },
                "features": [
                    "navigation.tabs",
                    "navigation.sections",
                    "navigation.expand",
                    "search.suggest",
                    "search.highlight"
                ]
            },
            
            "plugins": [
                "search",
                "mkdocstrings",
                "awesome-pages"
            ],
            
            "markdown_extensions": [
                "pymdownx.highlight",
                "pymdownx.superfences",
                "pymdownx.tabbed",
                "admonition",
                "toc"
            ],
            
            "nav": self._generate_nav_structure(),
        }
        
        if config:
            mkdocs_config.update(config)
        
        with open(self.output_dir / "mkdocs.yml", "w") as f:
            yaml.dump(mkdocs_config, f, default_flow_style=False)
    
    def _generate_nav_structure(self) -> List[Dict]:
        """Сгенерировать структуру навигации"""
        
        return [
            {"Home": "index.md"},
            {"Getting Started": [
                "getting-started/installation.md",
                "getting-started/quickstart.md",
                "getting-started/configuration.md",
            ]},
            {"Core Concepts": [
                "core/decorators.md",
                "core/middleware.md",
                "core/dependency-injection.md",
            ]},
            {"API Reference": [
                "api-reference/endpoints.md",
                "api-reference/schemas.md",
                "api-reference/errors.md",
            ]},
            {"Advanced": [
                "advanced/tasks.md",
                "advanced/streaming.md",
                "advanced/multi-protocol.md",
            ]},
            {"Deployment": [
                "deployment/docker.md",
                "deployment/kubernetes.md",
                "deployment/production.md",
            ]},
        ]
    
    def _generate_pages(self) -> None:
        """Сгенерировать страницы документации"""
        
        pages = {
            "index.md": self._generate_index(),
            "getting-started/installation.md": self._generate_installation(),
            "getting-started/quickstart.md": self._generate_quickstart(),
            "core/decorators.md": self._generate_decorators_doc(),
            "api-reference/endpoints.md": self._generate_api_reference(),
        }
        
        for path, content in pages.items():
            file_path = self.output_dir / path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
    
    def _generate_index(self) -> str:
        """Сгенерировать главную страницу"""
        
        return """
# PyApiFw Documentation

Welcome to the PyApiFw documentation!

## What is PyApiFw?

PyApiFw is a modern Python API framework designed for building production-ready 
API services with minimal boilerplate.

## Features

- 🚀 **Fast Development** - Build APIs in minutes
- 🔌 **Multi-Protocol** - REST, GraphQL, gRPC from same code
- ⚡ **Async Native** - Built on asyncio
- 📦 **Batteries Included** - Auth, Tasks, Validation out of the box
- 🧪 **Test Ready** - Comprehensive testing utilities
- 📚 **Auto Documentation** - OpenAPI, config docs, API reference

## Quick Start

```bash
pip install pyapifw
pyapifw project new my-api
cd my-api
pyapifw dev run
```

## Documentation Sections

- [Getting Started](getting-started/installation.md) - Installation and setup
- [Core Concepts](core/decorators.md) - Framework fundamentals
- [API Reference](api-reference/endpoints.md) - Complete API docs
- [Advanced](advanced/tasks.md) - Advanced features
- [Deployment](deployment/docker.md) - Production deployment
"""
    
    def _generate_installation(self) -> str:
        """Сгенерировать страницу установки"""
        
        return """
# Installation

## Requirements

- Python 3.9+
- pip or poetry

## Installation

### Using pip

```bash
pip install pyapifw
```

### Using poetry

```bash
poetry add pyapifw
```

### Optional Dependencies

```bash
# GraphQL support
pip install pyapifw[graphql]

# gRPC support
pip install pyapifw[grpc]

# All features
pip install pyapifw[all]
```

## Verification

```bash
pyapifw --version
```
"""
    
    def _generate_quickstart(self) -> str:
        """Сгенерировать страницу быстрого старта"""
        
        return """
# Quick Start

## Create New Project

```bash
pyapifw project new my-api
cd my-api
```

## Define Your First Endpoint

```python
from pyapifw import api

@api.action(
    path="/hello",
    method="GET",
    tags=["Demo"]
)
async def hello() -> dict:
    return {"message": "Hello, World!"}
```

## Run Development Server

```bash
pyapifw dev run
```

## Test Your API

```bash
curl http://localhost:8000/api/v1/hello
```

## View Documentation

Open http://localhost:8000/docs in your browser.
"""
    
    def build(self) -> None:
        """Собрать статический сайт"""
        
        import subprocess
        
        subprocess.run(
            ["mkdocs", "build"],
            cwd=self.output_dir,
            check=True
        )
    
    def serve(self, host: str = "0.0.0.0", port: int = 8080) -> None:
        """Запустить локальный сервер документации"""
        
        import subprocess
        
        subprocess.run(
            ["mkdocs", "serve", f"--dev-addr={host}:{port}"],
            cwd=self.output_dir
        )
```

---

## 6. 📁 Структура Модуля Documentation

```
pyapifw/docs/
├── __init__.py                 # Публичный API
├── generators/
│   ├── __init__.py
│   ├── openapi.py              # OpenAPIGenerator
│   ├── config.py               # ConfigDocsGenerator
│   ├── api_reference.py        # APIReferenceGenerator
│   ├── decorators.py           # DecoratorDocsGenerator
│   └── mkdocs.py               # MkDocsGenerator
├── renderers/
│   ├── __init__.py
│   ├── swagger.py              # SwaggerUI
│   ├── redoc.py                # ReDoc
│   └── html.py                 # HTML renderer
├── templates/
│   ├── __init__.py
│   ├── swagger.html.j2         # Swagger UI template
│   ├── redoc.html.j2           # ReDoc template
│   └── mkdocs/                 # MkDocs templates
│       ├── index.md.j2
│       └── ...
├── extractors/
│   ├── __init__.py
│   ├── ast_parser.py           # AST parser for docstrings
│   ├── schema_extractor.py     # Pydantic schema extractor
│   └── handler_scanner.py      # Handler registry scanner
└── config.py                   # Documentation configuration
```

---

## 7. ⚙️ Конфигурация Documentation

```yaml
# config.yaml
documentation:
  # OpenAPI
  openapi:
    enabled: true
    path: "/openapi.json"
    swagger_ui: "/docs"
    redoc: "/redoc"
  
  # API Reference
  api_reference:
    enabled: true
    format: "markdown"
    output: "docs/api-reference.md"
  
  # Config Documentation
  config_docs:
    enabled: true
    format: "markdown"
    output: "docs/configuration.md"
  
  # Decorator Documentation
  decorator_docs:
    enabled: true
    format: "markdown"
    output: "docs/decorators.md"
  
  # Documentation Site
  site:
    enabled: true
    generator: "mkdocs"
    output: "site/"
    theme: "material"
  
  # Auto-generation
  auto_generate:
    on_startup: true
    on_change: false  # Watch mode
    include_examples: true
    include_schemas: true
```

---

## 8. 🧪 Тестирование Documentation Generator

```python
# ============================================
# DOCUMENTATION GENERATOR TESTS
# ============================================

import pytest
from pyapifw.docs.generators import (
    OpenAPIGenerator,
    ConfigDocsGenerator,
    APIReferenceGenerator
)

class TestOpenAPIGenerator:
    
    def test_openapi_spec_generation(self, handler_registry, config):
        """Тест генерации OpenAPI спецификации"""
        generator = OpenAPIGenerator(config, handler_registry)
        spec = generator.generate()
        
        assert "openapi" in spec
        assert spec["openapi"] == "3.0.3"
        assert "info" in spec
        assert "paths" in spec
        assert "components" in spec
    
    def test_openapi_paths(self, handler_registry, config):
        """Тест генерации paths"""
        generator = OpenAPIGenerator(config, handler_registry)
        spec = generator.generate()
        
        assert "/users" in spec["paths"]
        assert "get" in spec["paths"]["/users"]
    
    def test_openapi_components(self, handler_registry, config):
        """Тест генерации components"""
        generator = OpenAPIGenerator(config, handler_registry)
        spec = generator.generate()
        
        assert "schemas" in spec["components"]
        assert "Error" in spec["components"]["schemas"]


class TestConfigDocsGenerator:
    
    def test_markdown_generation(self, config):
        """Тест генерации Markdown документации"""
        generator = ConfigDocsGenerator(config)
        content = generator.generate_markdown()
        
        assert "# Configuration Reference" in content
        assert "## Server" in content
        assert "| Field |" in content
    
    def test_env_vars_generation(self, config):
        """Тест генерации переменных окружения"""
        generator = ConfigDocsGenerator(config)
        content = generator.generate_env_vars()
        
        assert "# Environment Variables" in content
        assert "PYAPIFW_" in content


class TestAPIReferenceGenerator:
    
    def test_api_reference_generation(self, handler_registry):
        """Тест генерации API референса"""
        generator = APIReferenceGenerator(handler_registry)
        content = generator.generate_markdown()
        
        assert "# API Reference" in content
        assert "### `GET`" in content or "### `POST`" in content
```

---

## 9. ✅ Чеклист Готовности Documentation Generator

- [ ] OpenAPI 3.0 генератор
- [ ] Swagger UI интеграция
- [ ] ReDoc интеграция
- [ ] Configuration docs генератор
- [ ] API Reference генератор
- [ ] Decorator docs генератор
- [ ] MkDocs сайт генератор
- [ ] AST parser для docstrings
- [ ] Schema extractor для Pydantic
- [ ] Markdown renderer
- [ ] HTML renderer
- [ ] Auto-generation on startup
- [ ] CLI commands для генерации
- [ ] Unit тесты
- [ ] Документация API

---

## 10. 📝 Финальные Следующие Шаги

Documentation Generator спроектирован. Все основные компоненты фреймворка теперь спроектированы:

1. ✅ Core & DI System
2. ✅ Decorator System
3. ✅ Middleware Pipeline
4. ✅ REST Adapter
5. ✅ Validation Layer
6. ✅ Task System
7. ✅ Configuration System
8. ✅ Error Handling System
9. ✅ Testing Framework
10. ✅ CLI Tool
11. ✅ Documentation Generator

