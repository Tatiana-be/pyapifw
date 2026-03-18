# 🛠️ Детальное Проектирование: CLI Tool (Project Generation + Worker + Migrations)

CLI Tool — это **интерфейс разработчика** для управления фреймворком. Обеспечивает быстрое создание проектов, управление воркерами, миграциями и другими операциями через командную строку.

---

## 1. 📐 Архитектура CLI Tool

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      CLI TOOL ARCHITECTURE                              │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│  CLI Entry Point (pyapifw)                                              │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Command Parser (Click/Typer)                                     │  │
│  │  • Command registration                                           │  │
│  │  • Argument parsing                                               │  │
│  │  • Help generation                                                │  │
│  │  • Auto-completion                                                │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Command Groups                                                         │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │
│  │   project   │ │   worker    │ │  migrate    │ │    dev      │       │
│  │             │ │             │ │             │ │             │       │
│  │ • new       │ │ • start     │ │ • generate  │ │ • run       │       │
│  │ • add       │ │ • stop      │ │ • run       │ │ • test      │       │
│  │ • generate  │ │ • status    │ │ • rollback  │ │ • shell     │       │
│  │ • config    │ │ • logs      │ │ • status    │ │ • lint      │       │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
                                    ⬇
┌─────────────────────────────────────────────────────────────────────────┐
│  Core Services                                                          │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Template Engine                                                  │  │
│  │  • Jinja2 template rendering                                      │  │
│  │  • Variable substitution                                          │  │
│  │  • File generation                                                │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Migration Engine                                                 │  │
│  │  • Alembic integration                                            │  │
│  │  • Auto-migration generation                                      │  │
│  │  • Version tracking                                               │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Process Manager                                                  │  │
│  │  • Worker process control                                         │  │
│  │  • Health monitoring                                              │  │
│  │  • Log streaming                                                  │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 🎯 CLI Entry Point & Command Structure

### 2.1. Main CLI Entry Point

```python
# ============================================
# CLI ENTRY POINT (pyapifw/cli.py)
# ============================================

import typer
from typing import Optional
from rich.console import Console
from rich.panel import Panel

app = typer.Typer(
    name="pyapifw",
    help="PyApiFw Command Line Interface",
    add_completion=True,
    rich_markup_mode="rich",
)

console = Console()

# Sub-apps for command groups
project_app = typer.Typer(help="Project management commands")
worker_app = typer.Typer(help="Worker management commands")
migrate_app = typer.Typer(help="Database migration commands")
dev_app = typer.Typer(help="Development utilities")

# Register sub-apps
app.add_typer(project_app, name="project")
app.add_typer(worker_app, name="worker")
app.add_typer(migrate_app, name="migrate")
app.add_typer(dev_app, name="dev")


@app.callback()
def main(
    version: bool = typer.Option(
        None,
        "--version",
        "-v",
        help="Show version and exit",
        callback=lambda v: typer.echo("PyApiFw 1.0.0") if v else None
    ),
):
    """
    🐍 PyApiFw - Modern Python API Framework
    
    Quick start:
    
      pyapifw project new my-api
      cd my-api
      pyapifw dev run
    """
    pass


if __name__ == "__main__":
    app()
```

### 2.2. Command Structure Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│  CLI COMMAND STRUCTURE                                                  │
└─────────────────────────────────────────────────────────────────────────┘

pyapifw/
├── project new [name]             # Создать новый проект
├── project add [component]        # Добавить компонент
├── project generate [type]        # Сгенерировать код
├── project config                 # Управление конфигурацией
│
├── worker start                   # Запустить воркера
├── worker stop                    # Остановить воркера
├── worker status                  # Показать статус
├── worker logs                    # Просмотр логов
│
├── migrate generate [name]        # Создать миграцию
├── migrate run                    # Применить миграции
├── migrate rollback               # Откатить миграцию
├── migrate status                 # Показать статус миграций
│
├── dev run                        # Запустить сервер разработки
├── dev test                       # Запустить тесты
├── dev shell                      # Интерактивная оболочка
├── dev lint                       # Проверка кода
└── dev format                     # Форматирование кода
```

---

## 3. 📁 Project Generation (Scaffolding)

### 3.1. Project Templates

```
┌─────────────────────────────────────────────────────────────────────────┐
│  PROJECT TEMPLATES STRUCTURE                                            │
└─────────────────────────────────────────────────────────────────────────┘

templates/
├── default/                       # Стандартный шаблон
│   ├── {{project_name}}/
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── core/
│   │   │   │   ├── actions.py
│   │   │   │   └── services.py
│   │   │   ├── schemas/
│   │   │   │   └── user.py
│   │   │   └── config.py
│   │   ├── tests/
│   │   │   ├── __init__.py
│   │   │   ├── conftest.py
│   │   │   └── test_api.py
│   │   ├── migrations/
│   │   │   ├── versions/
│   │   │   └── env.py
│   │   ├── config.yaml
│   │   ├── config.test.yaml
│   │   ├── .env.example
│   │   ├── .gitignore
│   │   ├── pyproject.toml
│   │   ├── Dockerfile
│   │   ├── docker-compose.yml
│   │   └── README.md
│   └── template.json              # Метаданные шаблона
│
├── minimal/                       # Минимальный шаблон
│   └── ...
│
└── microservice/                  # Шаблон микросервиса
    └── ...
```

### 3.2. Project Generation Command

```python
# ============================================
# PROJECT GENERATION COMMAND
# ============================================

@project_app.command("new")
def project_new(
    name: str = typer.Argument(..., help="Project name"),
    template: str = typer.Option(
        "default",
        "--template",
        "-t",
        help="Project template",
        click_type=typer.Choice(["default", "minimal", "microservice"])
    ),
    database: bool = typer.Option(
        True,
        "--database",
        "-db",
        help="Include database support"
    ),
    redis: bool = typer.Option(
        True,
        "--redis",
        "-r",
        help="Include Redis support"
    ),
    tasks: bool = typer.Option(
        True,
        "--tasks",
        help="Include task system"
    ),
    docker: bool = typer.Option(
        True,
        "--docker",
        "-d",
        help="Include Docker files"
    ),
    force: bool = typer.Option(
        False,
        "--force",
        "-f",
        help="Overwrite existing directory"
    ),
):
    """
    📁 Create a new PyApiFw project
    
    Examples:
    
      pyapifw project new my-api
      pyapifw project new my-api --template minimal
      pyapifw project new my-api --no-database --no-redis
    """
    
    from pyapifw.cli.generators import ProjectGenerator
    
    generator = ProjectGenerator(
        name=name,
        template=template,
        database=database,
        redis=redis,
        tasks=tasks,
        docker=docker,
    )
    
    try:
        generator.generate(force=force)
        
        console.print(Panel(
            f"[green]✓[/green] Project [bold]{name}[/bold] created successfully!\n\n"
            f"[cyan]Next steps:[/cyan]\n"
            f"  cd {name}\n"
            f"  pyapifw dev run\n",
            title="🎉 Success",
            border_style="green"
        ))
        
    except FileExistsError as e:
        console.print(f"[red]✗[/red] Error: {e}")
        console.print("Use [yellow]--force[/yellow] to overwrite existing directory")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)
```

### 3.3. Project Generator Implementation

```python
# ============================================
# PROJECT GENERATOR
# ============================================

from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from typing import Dict, Any
import shutil
import os

class ProjectGenerator:
    """Генератор проектов из шаблонов"""
    
    def __init__(
        self,
        name: str,
        template: str = "default",
        database: bool = True,
        redis: bool = True,
        tasks: bool = True,
        docker: bool = True,
    ):
        self.name = name
        self.template = template
        self.database = database
        self.redis = redis
        self.tasks = tasks
        self.docker = docker
        
        self.template_dir = Path(__file__).parent / "templates" / template
        self.output_dir = Path.cwd() / name
        
        # Template variables
        self.context = self._build_context()
    
    def _build_context(self) -> Dict[str, Any]:
        """Создать контекст для шаблонов"""
        import uuid
        from datetime import datetime
        
        return {
            "project_name": self.name,
            "project_slug": self.name.lower().replace(" ", "-"),
            "project_class": self.name.title().replace("-", ""),
            "secret_key": uuid.uuid4().hex,
            "created_at": datetime.utcnow().isoformat(),
            "database": self.database,
            "redis": self.redis,
            "tasks": self.tasks,
            "docker": self.docker,
        }
    
    def generate(self, force: bool = False) -> None:
        """Сгенерировать проект"""
        
        # Check if directory exists
        if self.output_dir.exists() and not force:
            raise FileExistsError(f"Directory '{self.name}' already exists")
        
        # Create output directory
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True)
        
        # Render templates
        env = Environment(
            loader=FileSystemLoader(self.template_dir),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        
        for template_path in self._get_template_files():
            self._render_file(env, template_path)
        
        # Initialize git repo
        self._init_git()
        
        # Create virtual environment (optional)
        # self._create_venv()
    
    def _get_template_files(self) -> list:
        """Получить список файлов шаблона"""
        files = []
        
        for root, dirs, filenames in os.walk(self.template_dir):
            for filename in filenames:
                if filename.endswith(".j2") or filename in [
                    ".gitignore", ".env.example", "Dockerfile"
                ]:
                    files.append(Path(root) / filename)
        
        return files
    
    def _render_file(self, env: Environment, template_path: Path) -> None:
        """Рендерить файл шаблона"""
        
        # Calculate relative path
        rel_path = template_path.relative_to(self.template_dir)
        
        # Remove .j2 extension
        if rel_path.name.endswith(".j2"):
            output_name = rel_path.name[:-3]
        else:
            output_name = rel_path.name
        
        # Apply variable substitution to path
        output_path = self.output_dir / self._render_string(
            str(rel_path.parent),
            env
        ) / output_name
        
        # Create parent directories
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Skip binary files
        if self._is_binary(template_path):
            shutil.copy2(template_path, output_path)
            return
        
        # Render and write
        template = env.get_template(str(rel_path))
        content = template.render(**self.context)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Make executable if needed
        if str(rel_path).endswith(".sh.j2"):
            os.chmod(output_path, 0o755)
    
    def _render_string(self, text: str, env: Environment) -> str:
        """Применить переменные к строке"""
        from jinja2 import Template
        template = Template(text)
        return template.render(**self.context)
    
    def _is_binary(self, path: Path) -> bool:
        """Проверить является ли файл бинарным"""
        try:
            with open(path, "r", encoding="utf-8") as f:
                f.read(1024)
            return False
        except UnicodeDecodeError:
            return True
    
    def _init_git(self) -> None:
        """Инициализировать git репозиторий"""
        import subprocess
        
        try:
            subprocess.run(
                ["git", "init"],
                cwd=self.output_dir,
                capture_output=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass  # Git not available, skip
    
    def _create_venv(self) -> None:
        """Создать виртуальное окружение"""
        import subprocess
        
        try:
            subprocess.run(
                ["python", "-m", "venv", "venv"],
                cwd=self.output_dir,
                capture_output=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass  # venv creation failed, skip
```

### 3.4. Add Component Command

```python
# ============================================
# ADD COMPONENT COMMAND
# ============================================

@project_app.command("add")
def project_add(
    component: str = typer.Argument(
        ...,
        help="Component to add",
        click_type=typer.Choice([
            "endpoint", "model", "schema", "service",
            "middleware", "task", "test", "migration"
        ])
    ),
    name: str = typer.Argument(..., help="Component name"),
):
    """
    ➕ Add a new component to the project
    
    Examples:
    
      pyapifw project add endpoint users
      pyapifw project add model User
      pyapifw project add task export_data
    """
    
    from pyapifw.cli.generators import ComponentGenerator
    
    generator = ComponentGenerator(component=component, name=name)
    
    try:
        files = generator.generate()
        
        console.print(f"[green]✓[/green] Created {len(files)} file(s):")
        for file in files:
            console.print(f"  • {file}")
        
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)
```

---

## 4. 👷 Worker Management

### 4.1. Worker Start Command

```python
# ============================================
# WORKER START COMMAND
# ============================================

@worker_app.command("start")
def worker_start(
    queues: str = typer.Option(
        "default",
        "--queues",
        "-q",
        help="Comma-separated list of queues"
    ),
    workers: int = typer.Option(
        2,
        "--workers",
        "-w",
        help="Number of worker processes"
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Verbose output"
    ),
    config: str = typer.Option(
        "config.yaml",
        "--config",
        "-c",
        help="Configuration file"
    ),
):
    """
    👷 Start task worker(s)
    
    Examples:
    
      pyapifw worker start
      pyapifw worker start --queues default,critical --workers 4
      pyapifw worker start -v
    """
    
    from pyapifw.cli.workers import WorkerManager
    
    manager = WorkerManager(config_path=config)
    
    try:
        manager.start(
            queues=queues.split(","),
            num_workers=workers,
            verbose=verbose,
        )
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠ Worker stopped by user[/yellow]")
        manager.stop()
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)
```

### 4.2. Worker Manager Implementation

```python
# ============================================
# WORKER MANAGER
# ============================================

import subprocess
import signal
import os
from typing import List, Optional
from pathlib import Path

class WorkerManager:
    """Менеджер воркеров задач"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.processes: List[subprocess.Popen] = []
        self._running = False
    
    def start(
        self,
        queues: List[str],
        num_workers: int = 2,
        verbose: bool = False,
    ) -> None:
        """Запустить воркеры"""
        
        self._running = True
        
        # Build arq command
        cmd = [
            "arq",
            "app.worker:WorkerSettings",
            f"--queues={','.join(queues)}",
            f"--workers={num_workers}",
        ]
        
        if verbose:
            cmd.append("--verbose")
        
        console.print(f"[cyan]Starting {num_workers} worker(s)...[/cyan]")
        console.print(f"[dim]Command: {' '.join(cmd)}[/dim]\n")
        
        # Start worker processes
        for i in range(num_workers):
            process = subprocess.Popen(
                cmd,
                env={**os.environ, "ARQ_WORKER_ID": str(i)},
            )
            self.processes.append(process)
            console.print(f"[green]✓[/green] Worker {i} started (PID: {process.pid})")
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)
        
        # Wait for processes
        try:
            for process in self.processes:
                process.wait()
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self) -> None:
        """Остановить все воркеры"""
        
        console.print("\n[yellow]Stopping workers...[/yellow]")
        
        for i, process in enumerate(self.processes):
            if process.poll() is None:  # Still running
                process.terminate()
                console.print(f"[yellow]⚠[/yellow] Worker {i} terminated")
        
        # Wait for graceful shutdown
        for process in self.processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                console.print(f"[red]✗[/red] Worker killed (forced)")
        
        self.processes.clear()
        self._running = False
        
        console.print("[green]✓ All workers stopped[/green]")
    
    def _handle_signal(self, signum, frame) -> None:
        """Обработка сигналов"""
        console.print(f"\n[yellow]⚠ Received signal {signum}[/yellow]")
        self.stop()
        raise KeyboardInterrupt()
    
    def status(self) -> dict:
        """Получить статус воркеров"""
        return {
            "running": sum(1 for p in self.processes if p.poll() is None),
            "total": len(self.processes),
            "processes": [
                {"pid": p.pid, "running": p.poll() is None}
                for p in self.processes
            ]
        }
```

### 4.3. Worker Status & Logs Commands

```python
# ============================================
# WORKER STATUS COMMAND
# ============================================

@worker_app.command("status")
def worker_status(
    config: str = typer.Option("config.yaml", "--config", "-c"),
):
    """
    📊 Show worker status
    """
    
    from pyapifw.cli.workers import WorkerManager
    from rich.table import Table
    
    manager = WorkerManager(config_path=config)
    status = manager.status()
    
    table = Table(title="Worker Status")
    table.add_column("Worker", style="cyan")
    table.add_column("PID", style="magenta")
    table.add_column("Status", style="green")
    
    for i, proc in enumerate(status["processes"]):
        status_str = "[green]Running[/green]" if proc["running"] else "[red]Stopped[/red]"
        table.add_row(f"Worker {i}", str(proc["pid"]), status_str)
    
    console.print(table)
    console.print(f"\nTotal: {status['running']}/{status['total']} workers running")


# ============================================
# WORKER LOGS COMMAND
# ============================================

@worker_app.command("logs")
def worker_logs(
    follow: bool = typer.Option(
        False,
        "--follow",
        "-f",
        help="Follow log output"
    ),
    lines: int = typer.Option(
        100,
        "--lines",
        "-n",
        help="Number of lines to show"
    ),
    level: str = typer.Option(
        "INFO",
        "--level",
        "-l",
        help="Minimum log level",
        click_type=typer.Choice(["DEBUG", "INFO", "WARNING", "ERROR"])
    ),
):
    """
    📋 View worker logs
    """
    
    from pyapifw.cli.logs import LogViewer
    
    viewer = LogViewer()
    
    try:
        viewer.show(
            follow=follow,
            lines=lines,
            level=level,
        )
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠ Log viewer stopped[/yellow]")
```

---

## 5. 🗄 Database Migrations

### 5.1. Migration Commands

```python
# ============================================
# MIGRATION COMMANDS
# ============================================

@migrate_app.command("generate")
def migrate_generate(
    name: str = typer.Argument(..., help="Migration name"),
    autogenerate: bool = typer.Option(
        False,
        "--autogenerate",
        "-a",
        help="Autogenerate from models"
    ),
):
    """
    📝 Generate a new migration
    
    Examples:
    
      pyapifw migrate create add_user_table
      pyapifw migrate create add_email_column -a
    """
    
    from pyapifw.cli.migrations import MigrationManager
    
    manager = MigrationManager()
    
    try:
        migration_file = manager.generate(name, autogenerate=autogenerate)
        console.print(f"[green]✓[/green] Migration created: [bold]{migration_file}[/bold]")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)


@migrate_app.command("run")
def migrate_run(
    revision: str = typer.Option(
        "head",
        "--revision",
        "-r",
        help="Target revision"
    ),
    sql: bool = typer.Option(
        False,
        "--sql",
        help="Output SQL instead of running"
    ),
):
    """
    ▶️ Run pending migrations
    """
    
    from pyapifw.cli.migrations import MigrationManager
    
    manager = MigrationManager()
    
    try:
        manager.upgrade(revision=revision, sql=sql)
        console.print("[green]✓[/green] Migrations applied successfully")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)


@migrate_app.command("rollback")
def migrate_rollback(
    steps: int = typer.Option(
        1,
        "--steps",
        "-s",
        help="Number of steps to rollback"
    ),
    revision: str = typer.Option(
        None,
        "--revision",
        "-r",
        help="Specific revision to rollback to"
    ),
):
    """
    ↩️ Rollback migrations
    """
    
    from pyapifw.cli.migrations import MigrationManager
    
    manager = MigrationManager()
    
    try:
        if revision:
            manager.downgrade(revision=revision)
        else:
            manager.downgrade(steps=steps)
        console.print(f"[green]✓[/green] Rolled back {steps} migration(s)")
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)


@migrate_app.command("status")
def migrate_status():
    """
    📊 Show migration status
    """
    
    from pyapifw.cli.migrations import MigrationManager
    from rich.table import Table
    
    manager = MigrationManager()
    migrations = manager.get_status()
    
    table = Table(title="Migration Status")
    table.add_column("Revision", style="cyan")
    table.add_column("Date", style="magenta")
    table.add_column("Description", style="white")
    table.add_column("Status", style="green")
    
    for migration in migrations:
        status_str = "[green]Applied[/green]" if migration["applied"] else "[yellow]Pending[/yellow]"
        table.add_row(
            migration["revision"][:12],
            migration["date"],
            migration["description"],
            status_str
        )
    
    console.print(table)
```

### 5.2. Migration Manager Implementation

```python
# ============================================
# MIGRATION MANAGER
# ============================================

from alembic.config import Config
from alembic import command
from alembic.script import ScriptDirectory
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine
from pathlib import Path
from typing import List, Optional

class MigrationManager:
    """Менеджер миграций базы данных"""
    
    def __init__(self, config_path: str = "migrations/alembic.ini"):
        self.config_path = Path(config_path)
        self.alembic_cfg = Config(str(self.config_path))
        self.script = ScriptDirectory.from_config(self.alembic_cfg)
    
    def generate(self, name: str, autogenerate: bool = False) -> str:
        """Сгенерировать новую миграцию"""
        
        from alembic.util import rev_id
        
        # Generate revision ID
        revision = rev_id()
        
        # Run alembic revision
        command.revision(
            self.alembic_cfg,
            message=name,
            autogenerate=autogenerate,
            rev_id=revision,
        )
        
        # Return path to created file
        return f"migrations/versions/{revision}_{name.replace(' ', '_')}.py"
    
    def upgrade(self, revision: str = "head", sql: bool = False) -> None:
        """Применить миграции"""
        
        if sql:
            # Output SQL instead of running
            command.upgrade(self.alembic_cfg, f"{revision}:sql", sql=True)
        else:
            command.upgrade(self.alembic_cfg, revision)
    
    def downgrade(self, revision: str = None, steps: int = 1) -> None:
        """Откатить миграции"""
        
        if revision:
            command.downgrade(self.alembic_cfg, revision)
        else:
            command.downgrade(self.alembic_cfg, f"-{steps}")
    
    def get_status(self) -> List[dict]:
        """Получить статус всех миграций"""
        
        from sqlalchemy import create_engine
        from app.config import get_database_url
        
        # Connect to database
        engine = create_engine(get_database_url())
        
        # Get current head
        current_head = self.script.get_current_head()
        
        # Get all migrations
        migrations = []
        for rev in self.script.walk_revisions():
            migrations.append({
                "revision": rev.revision,
                "date": rev.date,
                "description": rev.doc,
                "applied": rev.revision == current_head,
            })
        
        return list(reversed(migrations))
    
    def stamp(self, revision: str = "head") -> None:
        """Отметить базу как имеющую миграции (без применения)"""
        command.stamp(self.alembic_cfg, revision)
    
    def current(self) -> Optional[str]:
        """Получить текущую ревизию"""
        with engine.connect() as connection:
            context = MigrationContext.configure(connection)
            return context.get_current_revision()
```

---

## 6. 🛠 Development Utilities

### 6.1. Dev Run Command

```python
# ============================================
# DEV RUN COMMAND
# ============================================

@dev_app.command("run")
def dev_run(
    host: str = typer.Option("0.0.0.0", "--host", "-h"),
    port: int = typer.Option(8000, "--port", "-p"),
    reload: bool = typer.Option(True, "--reload", "-r"),
    workers: int = typer.Option(1, "--workers", "-w"),
    config: str = typer.Option("config.yaml", "--config", "-c"),
):
    """
    🚀 Run development server
    
    Examples:
    
      pyapifw dev run
      pyapifw dev run --port 9000 --no-reload
    """
    
    import uvicorn
    from pyapifw.core.application import ServiceRunner
    
    console.print(f"[cyan]Starting development server...[/cyan]")
    console.print(f"[dim]http://{host}:{port}[/dim]\n")
    
    try:
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=reload,
            workers=workers,
            log_level="info",
        )
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠ Server stopped by user[/yellow]")
```

### 6.2. Dev Test Command

```python
# ============================================
# DEV TEST COMMAND
# ============================================

@dev_app.command("test")
def dev_test(
    path: str = typer.Argument("tests", help="Test path"),
    verbose: bool = typer.Option(False, "--verbose", "-v"),
    coverage: bool = typer.Option(True, "--coverage", "-c"),
    parallel: bool = typer.Option(False, "--parallel", "-p"),
    watch: bool = typer.Option(False, "--watch", "-w"),
):
    """
    🧪 Run tests
    
    Examples:
    
      pyapifw dev test
      pyapifw dev test tests/test_api.py -v
      pyapifw dev test --coverage --parallel
    """
    
    import subprocess
    
    cmd = ["pytest", path]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend(["--cov=app", "--cov-report=term-missing"])
    
    if parallel:
        cmd.extend(["-n", "auto"])
    
    console.print(f"[cyan]Running tests...[/cyan]")
    console.print(f"[dim]{' '.join(cmd)}[/dim]\n")
    
    try:
        result = subprocess.run(cmd)
        
        if result.returncode == 0:
            console.print("\n[green]✓ All tests passed[/green]")
        else:
            console.print(f"\n[red]✗ {result.returncode} test(s) failed[/red]")
            raise typer.Exit(1)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠ Tests interrupted[/yellow]")
        raise typer.Exit(1)
```

### 6.3. Dev Shell Command

```python
# ============================================
# DEV SHELL COMMAND
# ============================================

@dev_app.command("shell")
def dev_shell(
    config: str = typer.Option("config.yaml", "--config", "-c"),
):
    """
    🐚 Open interactive shell with app context
    
    Examples:
    
      pyapifw dev shell
    """
    
    import code
    import sys
    
    # Load application context
    from pyapifw.core.application import ServiceRunner
    
    console.print("[cyan]Loading application context...[/cyan]")
    
    try:
        app = ServiceRunner.from_config(config)
        app.initialize()
        
        # Create shell context
        context = {
            "app": app,
            "config": app.config,
            "container": app.get_container(),
            "db": app.get_service("database"),
            "cache": app.get_service("cache"),
        }
        
        console.print("[green]✓[/green] Shell ready!")
        console.print("[dim]Available: app, config, container, db, cache[/dim]\n")
        
        # Start interactive shell
        code.interact(local=context)
        
    except Exception as e:
        console.print(f"[red]✗[/red] Error: {e}")
        raise typer.Exit(1)
```

### 6.4. Dev Lint & Format Commands

```python
# ============================================
# LINT & FORMAT COMMANDS
# ============================================

@dev_app.command("lint")
def dev_lint(
    path: str = typer.Argument("app", help="Path to lint"),
    fix: bool = typer.Option(False, "--fix", "-f", help="Auto-fix issues"),
):
    """
    🔍 Lint code
    
    Examples:
    
      pyapifw dev lint
      pyapifw dev lint app --fix
    """
    
    import subprocess
    
    cmd = ["ruff", "check", path]
    
    if fix:
        cmd.append("--fix")
    
    console.print(f"[cyan]Linting code...[/cyan]\n")
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        console.print("[green]✓ No linting issues found[/green]")
    else:
        console.print("[yellow]⚠ Linting issues found[/yellow]")
        if not fix:
            console.print("Run [bold]pyapifw dev lint --fix[/bold] to auto-fix")


@dev_app.command("format")
def dev_format(
    path: str = typer.Argument(".", help="Path to format"),
    check: bool = typer.Option(False, "--check", "-c", help="Check only, don't modify"),
):
    """
    📐 Format code
    
    Examples:
    
      pyapifw dev format
      pyapifw dev format --check
    """
    
    import subprocess
    
    cmd = ["ruff", "format", path]
    
    if check:
        cmd.append("--check")
    
    console.print(f"[cyan]Formatting code...[/cyan]\n")
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        console.print("[green]✓ Code is formatted[/green]")
    else:
        console.print("[yellow]⚠ Code needs formatting[/yellow]")
        if not check:
            console.print("Run [bold]pyapifw dev format[/bold] to fix")
```

---

## 7. 📁 CLI Module Structure

```
pyapifw/cli/
├── __init__.py                 # Публичный API
├── main.py                     # CLI entry point
├── commands/
│   ├── __init__.py
│   ├── project.py              # Project commands
│   ├── worker.py               # Worker commands
│   ├── migrate.py              # Migration commands
│   └── dev.py                  # Dev utilities
├── generators/
│   ├── __init__.py
│   ├── project.py              # ProjectGenerator
│   ├── component.py            # ComponentGenerator
│   └── templates/              # Jinja2 templates
│       ├── default/
│       ├── minimal/
│       └── microservice/
├── workers/
│   ├── __init__.py
│   └── manager.py              # WorkerManager
├── migrations/
│   ├── __init__.py
│   └── manager.py              # MigrationManager
├── logs/
│   ├── __init__.py
│   └── viewer.py               # LogViewer
├── utils/
│   ├── __init__.py
│   ├── console.py              # Rich console configuration
│   └── helpers.py              # Utility functions
└── pytest_plugin.py            # CLI testing utilities
```

---

## 8. ⚙️ CLI Configuration

```yaml
# pyproject.toml CLI configuration
[tool.pyapifw.cli]
# Default settings
default_host = "0.0.0.0"
default_port = 8000
default_workers = 2

# Project templates
templates_dir = "~/.pyapifw/templates"

# Migration settings
migrations_dir = "migrations"
alembic_config = "migrations/alembic.ini"

# Worker settings
worker_log_level = "INFO"
worker_health_check_interval = 30

# Development settings
auto_reload = true
watch_patterns = ["*.py", "*.yaml", "*.json"]
ignore_patterns = ["__pycache__", "*.pyc", ".git"]
```

---

## 9. 🧪 CLI Testing

```python
# ============================================
# CLI TEST EXAMPLES
# ============================================

from typer.testing import CliRunner
from pyapifw.cli.main import app

runner = CliRunner()


def test_project_new():
    """Тест создания проекта"""
    result = runner.invoke(app, ["project", "new", "test-project"])
    assert result.exit_code == 0
    assert "created successfully" in result.stdout


def test_migrate_generate():
    """Тест генерации миграции"""
    result = runner.invoke(app, ["migrate", "generate", "test_migration"])
    assert result.exit_code == 0
    assert "Migration created" in result.stdout


def test_dev_run_help():
    """Тест help для dev run"""
    result = runner.invoke(app, ["dev", "run", "--help"])
    assert result.exit_code == 0
    assert "--host" in result.stdout
    assert "--port" in result.stdout


def test_worker_status():
    """Тест статуса воркера"""
    result = runner.invoke(app, ["worker", "status"])
    assert result.exit_code == 0
    assert "Worker Status" in result.stdout
```

---

## 10. ✅ Чеклист Готовности CLI Tool

- [ ] CLI entry point (Typer/Click)
- [ ] Project generation (templates, scaffolding)
- [ ] Component generation (endpoint, model, schema)
- [ ] Worker management (start, stop, status, logs)
- [ ] Migration management (generate, run, rollback, status)
- [ ] Dev utilities (run, test, shell, lint, format)
- [ ] Rich console output
- [ ] Auto-completion support
- [ ] Configuration via pyproject.toml
- [ ] CLI testing utilities
- [ ] Documentation
- [ ] Example templates

---

## 11. 📝 Финальные Следующие Шаги

CLI Tool спроектирован. Все основные компоненты фреймворка теперь спроектированы:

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

