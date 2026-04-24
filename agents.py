"""
agents.py — два агента:
  • OpenAIAgent  — обычная модель через ProxyAPI / OpenAI-совместимый API
  • AnthropicAgent — Claude 4.5 Sonnet с режимом reasoning через ProxyAPI
"""
from __future__ import annotations

import logging
import time
from typing import List, Dict, Optional, Tuple

import openai
import anthropic

from config import Config

logger = logging.getLogger(__name__)

Message = Dict[str, str]

# ──────────────────────────────────────────────────────────────────────────────
# Вспомогательные типы ответа
# ──────────────────────────────────────────────────────────────────────────────


class AgentResponse:
    """Унифицированный ответ агента."""

    def __init__(
        self,
        text: str,
        model: str,
        thinking: Optional[str] = None,
        input_tokens: int = 0,
        output_tokens: int = 0,
        thinking_tokens: int = 0,
        elapsed: float = 0.0,
    ) -> None:
        self.text = text
        self.model = model
        self.thinking = thinking          # только у Anthropic
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.thinking_tokens = thinking_tokens
        self.elapsed = elapsed

    @property
    def has_thinking(self) -> bool:
        return bool(self.thinking)


# ──────────────────────────────────────────────────────────────────────────────
# OpenAI-совместимый агент
# ──────────────────────────────────────────────────────────────────────────────


class OpenAIAgent:
    """Обычная модель через ProxyAPI (OpenAI Chat Completions)."""

    def __init__(self, cfg: Config) -> None:
        self._cfg = cfg
        self._client = openai.OpenAI(
            api_key=cfg.PROXYAPI_KEY,
            base_url=cfg.PROXYAPI_BASE_URL,
            timeout=cfg.REQUEST_TIMEOUT,
        )
        self.model = cfg.DEFAULT_OPENAI_MODEL
        logger.debug("OpenAIAgent инициализирован: модель=%s", self.model)

    def send(
        self, history: List[Message], system_prompt: str
    ) -> AgentResponse:
        messages = [{"role": "system", "content": system_prompt}, *history]

        t0 = time.perf_counter()
        try:
            resp = self._client.chat.completions.create(
                model=self.model,
                messages=messages,  # type: ignore[arg-type]
            )
        except openai.APITimeoutError:
            raise TimeoutError(
                f"Сервер не ответил за {self._cfg.REQUEST_TIMEOUT} с. "
                "Проверьте интернет или увеличьте REQUEST_TIMEOUT в .env."
            )
        except openai.APIStatusError as exc:
            raise RuntimeError(
                f"Ошибка API ({exc.status_code}): {exc.message}"
            ) from exc
        except openai.APIConnectionError as exc:
            raise ConnectionError(
                f"Не удалось подключиться к ProxyAPI: {exc}"
            ) from exc

        elapsed = time.perf_counter() - t0
        choice = resp.choices[0]
        usage = resp.usage

        return AgentResponse(
            text=choice.message.content or "",
            model=resp.model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
            elapsed=elapsed,
        )


# ──────────────────────────────────────────────────────────────────────────────
# Anthropic «думающий» агент
# ──────────────────────────────────────────────────────────────────────────────


class AnthropicAgent:
    """Claude 4.5 Sonnet с режимом extended thinking через ProxyAPI."""

    def __init__(self, cfg: Config) -> None:
        self._cfg = cfg
        self._client = anthropic.Anthropic(
            api_key=cfg.PROXYAPI_KEY,
            base_url=cfg.PROXYAPI_ANTHROPIC_URL,
        )
        self.model = cfg.DEFAULT_ANTHROPIC_MODEL
        self._budget = cfg.THINKING_BUDGET_TOKENS
        logger.debug(
            "AnthropicAgent инициализирован: модель=%s, бюджет_токенов=%d",
            self.model,
            self._budget,
        )

    def send(
        self, history: List[Message], system_prompt: str
    ) -> AgentResponse:
        # Anthropic принимает системный промпт отдельным параметром
        t0 = time.perf_counter()
        try:
            resp = self._client.messages.create(
                model=self.model,
                max_tokens=20000,
                temperature=1,            # обязательно для thinking
                thinking={
                    "type": "enabled",
                    "budget_tokens": self._budget,
                },
                system=system_prompt,
                messages=history,         # type: ignore[arg-type]
            )
        except anthropic.APITimeoutError:
            raise TimeoutError(
                f"Сервер не ответил за {self._cfg.REQUEST_TIMEOUT} с."
            )
        except anthropic.APIStatusError as exc:
            raise RuntimeError(
                f"Ошибка Anthropic API ({exc.status_code}): {exc.message}"
            ) from exc
        except anthropic.APIConnectionError as exc:
            raise ConnectionError(
                f"Не удалось подключиться к ProxyAPI (Anthropic): {exc}"
            ) from exc

        elapsed = time.perf_counter() - t0

        # Разбираем блоки ответа
        thinking_text: Optional[str] = None
        answer_text = ""
        thinking_tokens = 0

        for block in resp.content:
            if block.type == "thinking":
                thinking_text = block.thinking
                # thinking_tokens хранится в usage
            elif block.type == "text":
                answer_text = block.text

        usage = resp.usage
        # Anthropic возвращает thinking_tokens отдельно в newer SDK
        if hasattr(usage, "cache_creation"):
            pass  # стандартный путь
        thinking_tokens = getattr(usage, "thinking_tokens", 0)

        return AgentResponse(
            text=answer_text,
            model=resp.model,
            thinking=thinking_text,
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            thinking_tokens=thinking_tokens,
            elapsed=elapsed,
        )
