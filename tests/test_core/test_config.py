# tests/test_core/test_config.py
"""
Configuration Tests
"""

import pytest
from pyapifw.core.config import AppConfig, Environment, ServerConfig


class TestAppConfig:

    def test_default_config(self):
        config = AppConfig()
        assert config.environment == Environment.DEVELOPMENT
        assert config.server.port == 8000
        assert config.server.debug == False

    def test_production_validation(self):
        with pytest.raises(ValueError) as exc_info:
            AppConfig(
                environment=Environment.PRODUCTION,
                server={"debug": True}
            )
        assert "Debug mode must be disabled" in str(exc_info.value)

    def test_is_production_property(self):
        config_dev = AppConfig(environment=Environment.DEVELOPMENT)
        config_prod = AppConfig(environment=Environment.PRODUCTION)

        assert config_dev.is_production == False
        assert config_prod.is_production == True


class TestServerConfig:

    def test_port_validation(self):
        config = ServerConfig(port=8080)
        assert config.port == 8080

    def test_invalid_port(self):
        with pytest.raises(ValueError):
            ServerConfig(port=70000)
