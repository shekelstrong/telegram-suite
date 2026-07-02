"""bot_scaffold: генерация скелета aiogram 3 бота."""

import os
from pathlib import Path
from typing import Optional


async def run(
    name: str,
    features: Optional[list] = None,
    output_dir: str = "./",
) -> dict:
    """Создаёт структуру Telegram-бота.

    Args:
        name: Имя бота (kebab-case).
        features: ['fsm', 'llm', 'payments', 'admin', 'webapp', 'scheduler'].
        output_dir: Куда создать файлы.

    Returns:
        Словарь с путями к созданным файлам.
    """
    features = features or []
    base = Path(output_dir) / name
    base.mkdir(parents=True, exist_ok=True)

    files = {}

    # bot.py — основной файл
    files["bot.py"] = _gen_bot_py(name, features)
    (base / "bot.py").write_text(files["bot.py"])

    # config.py
    files["config.py"] = _gen_config_py()
    (base / "config.py").write_text(files["config.py"])

    # handlers/
    handlers = base / "handlers"
    handlers.mkdir(exist_ok=True)
    (handlers / "__init__.py").write_text("")
    if "fsm" in features:
        (handlers / "fsm.py").write_text(_gen_fsm_handler())
        files["handlers/fsm.py"] = _gen_fsm_handler()
    if "admin" in features:
        (handlers / "admin.py").write_text(_gen_admin_handler())
        files["handlers/admin.py"] = _gen_admin_handler()

    # Dockerfile + docker-compose
    files["Dockerfile"] = _gen_dockerfile()
    (base / "Dockerfile").write_text(files["Dockerfile"])
    files["docker-compose.yml"] = _gen_compose(name)
    (base / "docker-compose.yml").write_text(files["docker-compose.yml"])
    files[".dockerignore"] = "venv/\n__pycache__/\n*.pyc\n.env\n.git/\n"
    (base / ".dockerignore").write_text(files[".dockerignore"])

    # .env.example
    files[".env.example"] = _gen_env_example(features)
    (base / ".env.example").write_text(files[".env.example"])

    # requirements.txt
    files["requirements.txt"] = _gen_requirements(features)
    (base / "requirements.txt").write_text(files["requirements.txt"])

    # README.md
    files["README.md"] = _gen_readme(name, features)
    (base / "README.md").write_text(files["README.md"])

    return {
        "name": name,
        "output_dir": str(base),
        "files": list(files.keys()),
        "features": features,
    }


def _gen_bot_py(name: str, features: list) -> str:
    fsm_import = "from aiogram.fsm.state import State, StatesGroup\nfrom aiogram.fsm.context import FSMContext" if "fsm" in features else ""
    llm_import = "import httpx  # OpenRouter" if "llm" in features else ""
    webapp_import = "from aiogram.webapp import WebAppInfo, SafeData" if "webapp" in features else ""
    admin_router = "from handlers.admin import router as admin_router" if "admin" in features else ""
    fsm_router = "from handlers.fsm import router as fsm_router" if "fsm" in features else ""
    routers_init = "    " + ",\n    ".join(filter(None, [admin_router, fsm_router])) if (admin_router or fsm_router) else ""

    return f'''"""Telegram bot: {name}."""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message
{llm_import}
{fsm_import}
{webapp_import}

from config import settings


async def healthcheck(request) -> int:
    return 200


async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {{message.from_user.first_name}}!\\n\\n"
        f"Я бот <b>{name}</b>."
    )


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )

    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    dp.message.register(cmd_start, Command("start"))
{routers_init}

    # Webhook или polling
    if settings.WEBHOOK_DOMAIN:
        from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
        from aiohttp import web

        app = web.Application()
        app.router.add_get("/health", lambda r: web.Response(text="ok"))
        SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=settings.WEBHOOK_PATH)
        setup_application(app, dp, bot=bot)

        await bot.set_webhook(f"{{settings.WEBHOOK_DOMAIN}}{{settings.WEBHOOK_PATH}}")
        logging.info("Webhook set, starting aiohttp server")

        web.run_app(app, host="0.0.0.0", port=8080)
    else:
        logging.info("Starting polling")
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
'''


def _gen_config_py() -> str:
    return '''"""Configuration via environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    BOT_TOKEN: str

    # Webhook (опционально)
    WEBHOOK_DOMAIN: str = ""
    WEBHOOK_PATH: str = "/webhook"

    # LLM
    OPENROUTER_API_KEY: str = ""

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///bot.db"


settings = Settings()
'''


def _gen_fsm_handler() -> str:
    return '''"""FSM handler example."""

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery


class Form(StatesGroup):
    name = State()
    age = State()


router = Router()


@router.message(Form.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer(f"Приятно познакомиться, {message.text}! Сколько тебе лет?")
    await state.set_state(Form.age)


@router.message(Form.age)
async def process_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введи число")
        return
    data = await state.get_data()
    await message.answer(f"Готово! Имя: {data['name']}, возраст: {message.text}")
    await state.clear()
'''


def _gen_admin_handler() -> str:
    return '''"""Admin handler."""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from config import settings


router = Router(name="admin")
ADMIN_IDS = [int(x) for x in settings.ADMIN_IDS.split(",") if x]


@router.message(Command("admin"), F.from_user.id.in_(ADMIN_IDS))
async def cmd_admin(message: Message):
    await message.answer("Админ-панель\\n/stats — статистика\\n/users — пользователи")


@router.message(Command("stats"), F.from_user.id.in_(ADMIN_IDS))
async def cmd_stats(message: Message):
    await message.answer("Статистика: TODO")
'''


def _gen_dockerfile() -> str:
    return '''FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \\
    gcc && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \\
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

CMD ["python", "bot.py"]
'''


def _gen_compose(name: str) -> str:
    return f'''services:
  {name}:
    build: .
    container_name: {name}
    restart: unless-stopped
    env_file: .env
    ports:
      - "8080:8080"
    volumes:
      - ./data:/app/data
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
'''


def _gen_env_example(features: list) -> str:
    base = '''BOT_TOKEN=*** from @BotFather
ADMIN_IDS=123456789
'''
    if "llm" in features:
        base += "OPENROUTER_API_KEY=sk-or-v1-...\n"
    base += '''# Webhook (опционально)
# WEBHOOK_DOMAIN=https://your.domain.com
# WEBHOOK_PATH=/webhook

DATABASE_URL=sqlite+aiosqlite:///bot.db
'''
    return base


def _gen_requirements(features: list) -> str:
    base = '''aiogram>=3.13.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
aiohttp>=3.9.0
'''
    if "llm" in features:
        base += "httpx>=0.27.0\n"
    if "payments" in features:
        base += "yookassa>=3.0.0\n"
    return base


def _gen_readme(name: str, features: list) -> str:
    return f'''# {name}

Telegram-бот на aiogram 3. {"Features: " + ", ".join(features) if features else "Базовый бот."}

## Запуск

```bash
# 1. Скопировать .env.example → .env и заполнить BOT_TOKEN
cp .env.example .env
nano .env

# 2. Запустить через Docker
docker compose up -d --build

# 3. Логи
docker compose logs -f
```

## Структура

```
{name}/
├── bot.py              # точка входа
├── config.py           # настройки через pydantic-settings
├── handlers/           # хендлеры
│   ├── fsm.py          # FSM сценарии
│   └── admin.py        # админ-команды
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

## Деплой на VPS

```bash
# На локальной машине
git push origin main

# На сервере
cd ~/Projects/{name}
git pull
docker compose up -d --build
```

Сгенерировано через [telegram-suite](https://github.com/shekelstrong/telegram-suite) MCP.
'''
