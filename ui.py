"""
ui.py — весь вывод в консоль через библиотеку Rich.
Здесь собраны функции для красивого отображения:
  баннера, сообщений, reasoning-блока, статистики, ошибок.
"""
from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.rule import Rule
from rich.table import Table
from rich import box
from rich.padding import Padding
from rich.style import Style

console = Console()

# ── Цветовая палитра ────────────────────────────────────────────────────────
C_BRAND   = "bold cyan"
C_USER    = "bold green"
C_BOT     = "bold white"
C_THINK   = "dim italic yellow"
C_STAT    = "dim cyan"
C_WARN    = "bold yellow"
C_ERR     = "bold red"
C_SUCCESS = "bold green"
C_MUTED   = "dim white"


# ── Баннер при запуске ──────────────────────────────────────────────────────

BANNER = r"""
   ___  _____    ___              _     _              _   
  / _ \/\___ \  / _ \  ___ _ __ | |_  /_\  ___ ___  (_)  
 / /_\/ / __/ |/ /_\\ / __| '_ \| __|//_\\/ __/ __| | |  
/ /_\\ / /___  / /_\\ \__ \ | | | |_/  _  \__ \__ \ | |  
\____/ \____/ \____/ |___/_| |_|\__\_/ \_/___/___/ |_|  
"""


def show_banner(mode_name: str, model: str) -> None:
    console.print(Text(BANNER, style=C_BRAND))
    console.print(
        Panel(
            f"[{C_MUTED}]Режим:[/]  [{C_BRAND}]{mode_name}[/]\n"
            f"[{C_MUTED}]Модель:[/] [{C_BRAND}]{model}[/]\n\n"
            f"[{C_MUTED}]Команды:[/] [bold]exit[/] / [bold]quit[/] — выход  •  "
            "[bold]/clear[/] — очистить историю  •  "
            "[bold]/history[/] — показать историю",
            title="[bold]AI Assistant[/]",
            border_style="cyan",
            padding=(0, 2),
        )
    )


def show_startup_log(cfg_info: dict) -> None:
    """Таблица с параметрами запуска."""
    table = Table(
        box=box.SIMPLE,
        show_header=False,
        padding=(0, 1),
        border_style="dim",
    )
    table.add_column("key", style=C_MUTED)
    table.add_column("val", style="white")
    for k, v in cfg_info.items():
        table.add_row(k, str(v))
    console.print(table)
    console.print()


def show_mode_prompt() -> str:
    """Выводит меню выбора режима и возвращает выбор."""
    console.print(
        Panel(
            "[bold]1[/]  Обычная модель  [dim](OpenAI Chat Completions)[/]\n"
            "[bold]2[/]  Думающая модель [dim](Claude 4.5 Sonnet · Extended Thinking)[/]",
            title="[bold cyan]Выберите режим работы[/]",
            border_style="cyan",
            padding=(0, 2),
        )
    )
    while True:
        choice = console.input("[bold cyan]→ [/]").strip()
        if choice in ("1", "2"):
            return choice
        console.print("[dim yellow]Введите 1 или 2[/]")


def print_user_label() -> None:
    console.print(Rule(style="dim green"))
    console.print(f"[{C_USER}]Вы:[/]")


def get_user_input() -> str:
    return console.input(f"[{C_USER}]❯ [/]").strip()


def print_thinking(thinking: str) -> None:
    """Отображает полный блок reasoning."""
    console.print(
        Panel(
            f"[{C_THINK}]{thinking}[/]",
            title=f"[bold yellow]💭 Ход мыслей модели[/]",
            border_style="yellow",
            padding=(0, 1),
        )
    )


def print_response(text: str) -> None:
    console.print(Rule(style="dim white"))
    console.print(f"[{C_BOT}]Ассистент:[/]")
    console.print(Padding(text, (0, 0, 0, 2)))


def print_stats(
    model: str,
    elapsed: float,
    in_tok: int,
    out_tok: int,
    think_tok: int = 0,
) -> None:
    parts = [
        f"[{C_STAT}]⏱ {elapsed:.1f}с[/]",
        f"[{C_STAT}]in:{in_tok}[/]",
        f"[{C_STAT}]out:{out_tok}[/]",
    ]
    if think_tok:
        parts.append(f"[bold yellow]think:{think_tok}[/]")
    parts.append(f"[{C_MUTED}]{model}[/]")
    console.print("   " + "  •  ".join(parts))


def print_history(messages: list) -> None:
    if not messages:
        console.print("[dim]История пуста.[/]")
        return
    console.print(Rule("История диалога", style="dim cyan"))
    for i, m in enumerate(messages, 1):
        role_label = "[green]Вы[/]" if m["role"] == "user" else "[white]Бот[/]"
        snippet = m["content"][:120].replace("\n", " ")
        if len(m["content"]) > 120:
            snippet += "…"
        console.print(f"  [dim]{i:>3}.[/] {role_label}: {snippet}")
    console.print(Rule(style="dim cyan"))


def print_error(msg: str) -> None:
    console.print(f"\n[{C_ERR}]⚠ {msg}[/]\n")


def print_warning(msg: str) -> None:
    console.print(f"[{C_WARN}]{msg}[/]")


def print_cleared() -> None:
    console.print("[dim green]✓ История очищена.[/]")


def print_goodbye(n_messages: int) -> None:
    console.print(
        Panel(
            f"[{C_MUTED}]Диалог завершён. Сообщений в истории: [{C_BRAND}]{n_messages}[/][/]",
            border_style="dim cyan",
            padding=(0, 2),
        )
    )
