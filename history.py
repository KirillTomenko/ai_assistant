"""
history.py — сохранение и загрузка истории диалога между сессиями.

Формат хранения — JSON-список сообщений:
  [{"role": "user"|"assistant", "content": "..."}]
"""
import json
import logging
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)

Message = Dict[str, str]


class DialogHistory:
    """Хранит историю диалога в памяти и синхронизирует с файлом."""

    def __init__(self, filepath: str, max_messages: int = 50) -> None:
        self._path = Path(filepath)
        self._max = max_messages
        self._messages: List[Message] = []
        self._load()

    # ------------------------------------------------------------------
    # Публичный API
    # ------------------------------------------------------------------

    @property
    def messages(self) -> List[Message]:
        """Все сообщения (без системного промпта)."""
        return list(self._messages)

    def add(self, role: str, content: str) -> None:
        """Добавить сообщение и сохранить на диск."""
        self._messages.append({"role": role, "content": content})
        self._trim()
        self._save()

    def clear(self) -> None:
        """Очистить историю в памяти и удалить файл."""
        self._messages.clear()
        if self._path.exists():
            self._path.unlink()
        logger.info("История диалога очищена.")

    def summary(self) -> str:
        """Короткая сводка для лога."""
        n = len(self._messages)
        return f"{n} сообщ." if n else "пусто"

    # ------------------------------------------------------------------
    # Приватные методы
    # ------------------------------------------------------------------

    def _load(self) -> None:
        if not self._path.exists():
            logger.debug("Файл истории не найден — начинаем чистый диалог.")
            return
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self._messages = data
                self._trim()
                logger.info(
                    "История загружена из %s (%s)", self._path, self.summary()
                )
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Не удалось прочитать историю (%s) — начинаем заново.", exc)

    def _save(self) -> None:
        try:
            self._path.write_text(
                json.dumps(self._messages, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            logger.warning("Не удалось сохранить историю: %s", exc)

    def _trim(self) -> None:
        """Обрезать историю до max_messages (0 = без лимита)."""
        if self._max and len(self._messages) > self._max:
            self._messages = self._messages[-self._max :]
