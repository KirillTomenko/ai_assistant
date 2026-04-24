# 🤖 AI Assistant — консольный помощник с reasoning

Консольный AI-ассистент с поддержкой двух режимов работы, хранением истории диалога и подключением через [ProxyAPI](https://proxyapi.ru) — без VPN и долларовых платежей.

![banner](screenshots/banner.png)

## 🤔 Зачем это нужно?

- Хочешь подключить ChatGPT к своему коду, но нет доступа к OpenAI из России?
- Хочешь видеть **как думает** нейросеть, а не только финальный ответ?
- Нужен ассистент, который **помнит контекст** между сессиями?
---

## ✨ Возможности

- **Два режима** — обычная модель (GPT-4o mini) и думающая (Claude 4.5 Sonnet с Extended Thinking)
- **История диалога** — сохраняется между сессиями в JSON, подгружается при запуске
- **Отображение reasoning** — видно ход мыслей модели перед ответом
- **Статистика** — время ответа, токены input/output/thinking после каждого сообщения
- **Обработка ошибок** — таймауты, сетевые сбои, неверный ключ — всё с понятным сообщением
- **Красивый интерфейс** — Rich-панели, цвета, правила

---

## 📸 Скриншоты

### Выбор режима при запуске
![mode select](screenshots/mode_select.png)

### Режим 1 — обычная модель (GPT-4o mini)
![openai mode](screenshots/openai_mode.png)

### Режим 2 — думающая модель (Claude Extended Thinking)
![thinking mode](screenshots/thinking_mode.png)

### Блок reasoning и статистика токенов
![reasoning block](screenshots/reasoning_block.png)

### История диалога (/history)
![history](screenshots/history.png)

---

## 🚀 Быстрый старт

### 1. Клонировать репозиторий
```bash
git clone https://github.com/ВАШ_НИК/ai_assistant.git
cd ai_assistant
```

### 2. Создать виртуальное окружение и установить зависимости

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS:**
```bash
bash setup.sh
source .venv/bin/activate
```

### 3. Настроить `.env`
```bash
cp .env.example .env
```
Открыть `.env` и вставить ключ:
```
PROXYAPI_KEY=ваш_ключ_от_proxyapi.ru
```

### 4. Запустить
```bash
python main.py
```

---

## ⚙️ Конфигурация (`.env`)

| Параметр | По умолчанию | Описание |
|---|---|---|
| `PROXYAPI_KEY` | — | Ключ от [proxyapi.ru](https://proxyapi.ru) *(обязательно)* |
| `DEFAULT_OPENAI_MODEL` | `gpt-4o-mini` | Модель для режима 1 |
| `DEFAULT_ANTHROPIC_MODEL` | `claude-sonnet-4-5-20250929` | Модель для режима 2 |
| `THINKING_BUDGET_TOKENS` | `8000` | Бюджет токенов на reasoning |
| `HISTORY_FILE` | `dialog_history.json` | Файл истории диалога |
| `MAX_HISTORY_MESSAGES` | `50` | Лимит сообщений в истории (0 = ∞) |
| `SYSTEM_PROMPT` | см. `.env.example` | Системный промпт ассистента |
| `REQUEST_TIMEOUT` | `60` | Таймаут запроса в секундах |

---

## 💬 Команды в диалоге

| Команда | Действие |
|---|---|
| `exit` / `quit` / `q` | Завершить сессию |
| `/clear` | Очистить историю диалога |
| `/history` | Показать список сообщений |

---

## 📁 Структура проекта

```
ai_assistant/
├── main.py          # Точка входа, главный цикл
├── agents.py        # OpenAIAgent + AnthropicAgent
├── history.py       # Хранение истории между сессиями
├── config.py        # Загрузка настроек из .env
├── ui.py            # Весь вывод через Rich
├── requirements.txt
├── .env.example     # Шаблон конфигурации
├── setup.sh         # Быстрая установка (Linux/macOS)
├── setup.bat        # Быстрая установка (Windows cmd)
└── screenshots/     # Скриншоты для README
```

---

## 🔑 Получение ключа ProxyAPI

1. Зайти на [proxyapi.ru](https://proxyapi.ru)
2. Зарегистрироваться по e-mail
3. Перейти в раздел **Ключи API** → создать новый ключ
4. Вставить ключ в `.env`

Один ключ даёт доступ к моделям OpenAI, Anthropic, DeepSeek и OpenRouter.

---

## 🛠 Зависимости

- [openai](https://pypi.org/project/openai/) ≥ 1.30
- [anthropic](https://pypi.org/project/anthropic/) ≥ 0.28
- [python-dotenv](https://pypi.org/project/python-dotenv/) ≥ 1.0
- [rich](https://pypi.org/project/rich/) ≥ 13.7
