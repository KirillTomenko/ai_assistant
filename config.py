"""
config.py — загрузка конфигурации из .env
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Ищем .env рядом с этим файлом
_env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path, override=False)


def _require(key: str) -> str:
    """Получить обязательную переменную или выбросить понятную ошибку."""
    val = os.getenv(key, "").strip()
    if not val:
        raise EnvironmentError(
            f"[config] Переменная {key!r} не задана. "
            f"Скопируйте .env.example → .env и заполните значения."
        )
    return val


class Config:
    # --- ProxyAPI ---
    PROXYAPI_KEY: str = ""
    PROXYAPI_BASE_URL: str = "https://api.proxyapi.ru/openai/v1"
    PROXYAPI_ANTHROPIC_URL: str = "https://api.proxyapi.ru/anthropic"

    # --- Модели ---
    DEFAULT_OPENAI_MODEL: str = "gpt-4o-mini"
    DEFAULT_ANTHROPIC_MODEL: str = "claude-sonnet-4-5-20250929"
    THINKING_BUDGET_TOKENS: int = 8000

    # --- Диалог ---
    HISTORY_FILE: str = "dialog_history.json"
    MAX_HISTORY_MESSAGES: int = 50

    # --- Системный промпт ---
    SYSTEM_PROMPT: str = (
        "Ты умный и дружелюбный ассистент. "
        "Отвечай на русском языке. "
        "Давай чёткие, структурированные и полезные ответы."
    )

    # --- Сеть ---
    REQUEST_TIMEOUT: int = 60

    @classmethod
    def load(cls) -> "Config":
        cfg = cls()
        cfg.PROXYAPI_KEY = _require("PROXYAPI_KEY")
        cfg.PROXYAPI_BASE_URL = os.getenv(
            "PROXYAPI_BASE_URL", cls.PROXYAPI_BASE_URL
        ).rstrip("/")
        cfg.PROXYAPI_ANTHROPIC_URL = os.getenv(
            "PROXYAPI_ANTHROPIC_URL", cls.PROXYAPI_ANTHROPIC_URL
        ).rstrip("/")
        cfg.DEFAULT_OPENAI_MODEL = os.getenv(
            "DEFAULT_OPENAI_MODEL", cls.DEFAULT_OPENAI_MODEL
        )
        cfg.DEFAULT_ANTHROPIC_MODEL = os.getenv(
            "DEFAULT_ANTHROPIC_MODEL", cls.DEFAULT_ANTHROPIC_MODEL
        )
        cfg.THINKING_BUDGET_TOKENS = int(
            os.getenv("THINKING_BUDGET_TOKENS", cls.THINKING_BUDGET_TOKENS)
        )
        cfg.HISTORY_FILE = os.getenv("HISTORY_FILE", cls.HISTORY_FILE)
        cfg.MAX_HISTORY_MESSAGES = int(
            os.getenv("MAX_HISTORY_MESSAGES", cls.MAX_HISTORY_MESSAGES)
        )
        cfg.SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", cls.SYSTEM_PROMPT)
        cfg.REQUEST_TIMEOUT = int(
            os.getenv("REQUEST_TIMEOUT", cls.REQUEST_TIMEOUT)
        )
        return cfg
