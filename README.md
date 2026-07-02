# telegram-suite

> MCP-сервер для разработки Telegram-ботов (aiogram 3) и Mini Apps. Шаблоны, деплой через Docker, отладка, форматирование.

[![MIT License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org)
[![MCP](https://img.shields.io/badge/MCP-compatible-purple.svg)](https://modelcontextprotocol.io)
[![GitHub stars](https://img.shields.io/github/stars/shekelstrong/telegram-suite.svg)](https://github.com/shekelstrong/telegram-suite)

## 🎯 Что это

MCP-сервер с 5 инструментами для разработки Telegram-ботов и Mini Apps:

- 🏗 **bot_scaffold** — генерация скелета aiogram 3 бота
- 🐛 **miniapp_debug** — отладка Telegram Mini App (WebApp SDK, theme, viewport, кнопки)
- 🚀 **docker_deploy** — генерация Docker + GitHub Actions для деплоя на VPS
- 🎨 **format_message** — форматирование для Telegram (MarkdownV2, Rich Messages, HTML)
- 🗂 **bot_navigation** — каталог ботов по категориям

## 📦 Установка

```bash
git clone https://github.com/shekelstrong/telegram-suite.git
cd telegram-suite
pip install -r requirements.txt
```

## 🛠 MCP Tools

### bot_scaffold
Генерирует полный скелет aiogram 3 бота с фичами (FSM, LLM, payments, admin, webapp).

```python
result = await bot_scaffold.run(
    name="lead-qualifier",
    features=["fsm", "llm", "admin"],
    output_dir="./"
)
# Создаст: bot.py, config.py, handlers/fsm.py, handlers/admin.py, Dockerfile, ...
```

### miniapp_debug
Проверяет код Mini App на типовые проблемы.

```python
result = await miniapp_debug.run(
    code=open("App.tsx").read(),
    checks=["telegram_sdk", "init_data", "theme_params"]
)
# → {"ok": True/False, "issues": [...], "recommendations": [...]}
```

### docker_deploy
Генерирует `.github/workflows/deploy.yml` для автодеплоя на VPS.

```python
result = await docker_deploy.run(
    name="my-bot",
    vps_host="108.165.164.85"
)
```

### format_message
Форматирует markdown в Rich Messages (Telegram 2026).

```python
result = await format_message.run(
    text="**bold** *italic* ||spoiler||",
    style="rich"
)
# → {"formatted_text": "<b>bold</b> <i>italic</i> <tg-spoiler>spoiler</tg-spoiler>", ...}
```

### bot_navigation
Каталог ботов по категориям (ai/productivity/ecom/...).

## 📁 Структура

```
telegram-suite/
├── README.md
├── LICENSE (MIT)
├── SKILL.md
├── requirements.txt
├── src_mcp/
│   ├── server.py
│   └── tools/
│       ├── bot_scaffold.py
│       ├── miniapp_debug.py
│       ├── docker_deploy.py
│       ├── format_message.py
│       └── bot_navigation.py
├── examples/
├── templates/
├── references/
├── tests/
└── .github/workflows/ci.yml
```

## 🚀 Использование

См. [`examples/`](examples/).

## 📄 License

MIT © Vasiliy Nedopekin (shekelstrong)
