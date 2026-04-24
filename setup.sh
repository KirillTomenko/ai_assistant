#!/bin/bash
# setup.sh — первоначальная настройка проекта (Linux / macOS)

set -e  # прерваться при любой ошибке

echo ""
echo "=== AI Assistant — настройка окружения ==="
echo ""

# 1. Создать виртуальное окружение
if [ ! -d ".venv" ]; then
    echo "[1/4] Создаём виртуальное окружение .venv ..."
    python3 -m venv .venv
else
    echo "[1/4] Виртуальное окружение .venv уже существует — пропускаем."
fi

# 2. Активировать venv
echo "[2/4] Активируем .venv ..."
source .venv/bin/activate

# 3. Установить зависимости
echo "[3/4] Устанавливаем зависимости из requirements.txt ..."
pip install --upgrade pip -q
pip install -r requirements.txt

# 4. Создать .env если его нет
if [ ! -f ".env" ]; then
    echo "[4/4] Создаём .env из шаблона .env.example ..."
    cp .env.example .env
    echo ""
    echo "  ⚠  Откройте файл .env и вставьте свой ключ ProxyAPI:"
    echo "     PROXYAPI_KEY=ваш_ключ_здесь"
else
    echo "[4/4] Файл .env уже существует — пропускаем."
fi

echo ""
echo "=== Готово! ==="
echo ""
echo "Для запуска:"
echo "  source .venv/bin/activate"
echo "  python main.py"
echo ""
