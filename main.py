"""
main.py — точка входа AI-ассистента.

Запуск:
    python main.py

Зависит от:
    config.py   — загрузка .env
    history.py  — хранение истории диалога
    agents.py   — OpenAIAgent / AnthropicAgent
    ui.py       — красивый вывод через Rich
"""
from __future__ import annotations

import logging
import sys

# ── Настройка логирования (до импорта остального) ───────────────────────────
logging.basicConfig(
    level=logging.WARNING,               # в консоли не мусорим
    format="%(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ── Проверяем зависимости до старта ─────────────────────────────────────────
def _check_deps() -> None:
    missing = []
    for pkg in ("openai", "anthropic", "dotenv", "rich"):
        try:
            __import__(pkg if pkg != "dotenv" else "dotenv")
        except ImportError:
            missing.append(pkg if pkg != "dotenv" else "python-dotenv")
    if missing:
        print(
            "⚠  Не установлены пакеты: " + ", ".join(missing) + "\n"
            "   Выполните:  pip install -r requirements.txt"
        )
        sys.exit(1)


_check_deps()

# ── Импорты проекта ──────────────────────────────────────────────────────────
from config import Config
from history import DialogHistory
from agents import OpenAIAgent, AnthropicAgent
import ui


# ── Команды пользователя ─────────────────────────────────────────────────────
EXIT_COMMANDS = {"exit", "quit", "выход", "q", ":q"}
CLEAR_COMMAND = "/clear"
HISTORY_COMMAND = "/history"


def run() -> None:
    # 1. Загрузить конфигурацию
    try:
        cfg = Config.load()
    except EnvironmentError as exc:
        print(f"\n⚠  {exc}\n")
        sys.exit(1)

    # 2. Выбор режима
    mode = ui.show_mode_prompt()
    is_thinking = mode == "2"

    # 3. Создать агента
    if is_thinking:
        agent = AnthropicAgent(cfg)
        mode_name = "Думающая модель (Claude Extended Thinking)"
        model_label = agent.model
    else:
        agent = OpenAIAgent(cfg)
        mode_name = "Обычная модель (OpenAI Chat Completions)"
        model_label = agent.model

    # 4. Баннер и параметры запуска
    ui.show_banner(mode_name, model_label)
    ui.show_startup_log(
        {
            "ProxyAPI base": cfg.PROXYAPI_BASE_URL,
            "История":       cfg.HISTORY_FILE,
            "Макс. сообщ.":  cfg.MAX_HISTORY_MESSAGES or "∞",
            "Таймаут":       f"{cfg.REQUEST_TIMEOUT} с",
            **(
                {"Бюджет thinking": f"{cfg.THINKING_BUDGET_TOKENS} токенов"}
                if is_thinking
                else {}
            ),
        }
    )

    # 5. Загрузить историю
    history = DialogHistory(cfg.HISTORY_FILE, cfg.MAX_HISTORY_MESSAGES)
    if history.messages:
        ui.print_warning(
            f"📂 Загружена предыдущая история: {history.summary()}. "
            "Напишите /clear чтобы начать заново."
        )

    # 6. Главный цикл
    while True:
        ui.print_user_label()
        try:
            user_input = ui.get_user_input()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input:
            continue

        # Служебные команды
        if user_input.lower() in EXIT_COMMANDS:
            break

        if user_input.lower() == CLEAR_COMMAND:
            history.clear()
            ui.print_cleared()
            continue

        if user_input.lower() == HISTORY_COMMAND:
            ui.print_history(history.messages)
            continue

        # Добавить сообщение пользователя в историю
        history.add("user", user_input)

        # Отправить запрос к агенту
        try:
            response = agent.send(history.messages, cfg.SYSTEM_PROMPT)
        except (TimeoutError, RuntimeError, ConnectionError) as exc:
            ui.print_error(str(exc))
            # Убрать последнее сообщение пользователя из истории,
            # чтобы не сломать контекст при повторе
            history._messages.pop()
            history._save()
            continue

        # Сохранить ответ в историю
        history.add("assistant", response.text)

        # Отобразить результат
        if response.has_thinking:
            ui.print_thinking(response.thinking)  # type: ignore[arg-type]

        ui.print_response(response.text)
        ui.print_stats(
            model=response.model,
            elapsed=response.elapsed,
            in_tok=response.input_tokens,
            out_tok=response.output_tokens,
            think_tok=response.thinking_tokens,
        )

    # 7. Прощание
    ui.print_goodbye(len(history.messages))


if __name__ == "__main__":
    run()
