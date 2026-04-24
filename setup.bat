@echo off
REM setup.bat — первоначальная настройка проекта (Windows)

echo.
echo === AI Assistant — настройка окружения ===
echo.

REM 1. Создать виртуальное окружение
IF NOT EXIST ".venv" (
    echo [1/4] Создаём виртуальное окружение .venv ...
    python -m venv .venv
) ELSE (
    echo [1/4] Виртуальное окружение .venv уже существует — пропускаем.
)

REM 2. Активировать venv
echo [2/4] Активируем .venv ...
call .venv\Scripts\activate.bat

REM 3. Установить зависимости
echo [3/4] Устанавливаем зависимости из requirements.txt ...
pip install --upgrade pip -q
pip install -r requirements.txt

REM 4. Создать .env если его нет
IF NOT EXIST ".env" (
    echo [4/4] Создаём .env из шаблона .env.example ...
    copy .env.example .env
    echo.
    echo   ^⚠  Откройте файл .env и вставьте свой ключ ProxyAPI:
    echo      PROXYAPI_KEY=ваш_ключ_здесь
) ELSE (
    echo [4/4] Файл .env уже существует — пропускаем.
)

echo.
echo === Готово! ===
echo.
echo Для запуска:
echo   .venv\Scripts\activate
echo   python main.py
echo.
pause
