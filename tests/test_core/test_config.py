# tests/test_core/test_config.py
"""
Configuration Tests
"""

import pytest
from pyapifw.core.config import AppConfig, Environment, ServerConfig, DatabaseConfig


class TestAppConfig:

    def test_default_config(self):
        """Test default configuration values"""
        config = AppConfig()
        assert config.environment == Environment.DEVELOPMENT
        assert config.server.port == 8000
        assert config.server.debug == False
        assert config.database.enabled == False  # Database disabled by default

    def test_production_validation(self):
        """Test production mode validation"""
        with pytest.raises(ValueError) as exc_info:
            AppConfig(
                environment=Environment.PRODUCTION,
                server={"debug": True}
            )
        assert "Debug mode must be disabled" in str(exc_info.value)

    def test_is_production_property(self):
        """Test environment property helpers"""
        config_dev = AppConfig(environment=Environment.DEVELOPMENT)
        config_prod = AppConfig(environment=Environment.PRODUCTION)

        assert config_dev.is_production == False
        assert config_prod.is_production == True

    def test_database_enabled_requires_url(self):
        """Test that enabled database requires URL"""
        with pytest.raises(ValueError) as exc_info:
            AppConfig(
                database={"enabled": True, "url": None}
            )
        assert "Database URL is required" in str(exc_info.value)

    def test_database_with_url(self):
        """Test database configuration with URL"""
        config = AppConfig(
            database={"enabled": True, "url": "sqlite:///test.db"}
        )
        assert config.database.enabled == True
        assert config.database.url == "sqlite:///test.db"


class TestServerConfig:

    def test_port_validation(self):
        config = ServerConfig(port=8080)
        assert config.port == 8080

    def test_invalid_port(self):
        with pytest.raises(ValueError):
            ServerConfig(port=70000)


class TestDatabaseConfig:

    def test_disabled_by_default(self):
        """Test database is disabled by default"""
        db_config = DatabaseConfig()
        assert db_config.enabled == False
        assert db_config.url is None

    def test_enabled_with_url(self):
        """Test database enabled with URL"""
        db_config = DatabaseConfig(enabled=True, url="sqlite:///test.db")
        assert db_config.enabled == True
        assert db_config.url == "sqlite:///test.db"

    def test_enabled_without_url_fails(self):
        """Test database enabled without URL fails"""
        with pytest.raises(ValueError) as exc_info:
            DatabaseConfig(enabled=True, url=None)
        assert "Database URL is required" in str(exc_info.value)


class TestSecurityConfig:

    def test_default_jwt_secret(self):
        """Test default JWT secret is valid"""
        security = SecurityConfig()
        assert len(security.jwt_secret) >= 16

    def test_short_jwt_secret_fails(self):
        """Test short JWT secret fails validation"""
        with pytest.raises(ValueError) as exc_info:
            SecurityConfig(jwt_secret="short")
        assert "16 characters" in str(exc_info.value)
