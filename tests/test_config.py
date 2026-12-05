# === Modules ===
from retrievix.core.config import Settings


# === Test Cases ===
def test_default_settings():
    settings = Settings(_env_file = None)

    assert settings.app_name == "Retrievix"
    assert settings.app_version == "0.1.0"
    assert settings.environment == "development"
    assert settings.debug is True

def test_environment_variable_override(monkeypatch):
    monkeypatch.setenv("APP_NAME", "Retrievix-Test")
    monkeypatch.setenv("DEBUG", "false")

    settings = Settings(_env_file = None)

    assert settings.app_name == "Retrievix-Test"
    assert settings.debug is False
    assert settings.log_level == "INFO"


def test_secrets_are_hidden_from_repr():
    settings = Settings(
        openai_api_key = "test-secret-key",
        _env_file = None,
    )

    assert "test-secret-key" not in repr(settings)