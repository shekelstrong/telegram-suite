---
name: telegram-suite
description: Создание и деплой Telegram-ботов (aiogram 3) и Mini Apps. Генерация скелета, отладка WebApp, форматирование сообщений, деплой через Docker + GitHub Actions.
---

# Telegram Suite

Единый MCP-сервер для разработки Telegram-ботов и Mini Apps.

## Когда использовать

- Юзер говорит «сделай Telegram-бота», «создай бот», «нужен бот в Telegram»
- Юзер показывает скриншот Mini App с проблемой
- Юзер хочет задеплоить бота на VPS
- Юзер просит отформатировать длинный текст для Telegram

## НЕ использовать

- Юзеру нужен бот на другой платформе (WhatsApp, Discord)
- Нужна глубокая кастомизация (fork + правь вручную)

## 5 tools

```
задача → bot_scaffold → miniapp_debug → docker_deploy → format_message
                      ↘ bot_navigation (поиск ботов)
```

## Алгоритм

### 1. Скелет бота (`bot_scaffold`)

Создаёт готовую структуру:
- `bot.py` — точка входа с webhook/polling
- `config.py` — pydantic-settings
- `handlers/fsm.py` — если есть фича `fsm`
- `handlers/admin.py` — если есть фича `admin`
- `Dockerfile` + `docker-compose.yml` + `.env.example`

### 2. Отладка Mini App (`miniapp_debug`)

Проверки (10 типов):
- telegram_sdk — подключён ли WebApp SDK
- init_data — безопасная ли передача данных
- theme_params — адаптация к теме
- viewport — мобильная оптимизация
- back_button / main_button — наличие и обработчики
- send_data — JSON.stringify
- safe_area — отступы

### 3. Деплой (`docker_deploy`)

Генерирует `.github/workflows/deploy.yml` через appleboy/ssh-action.

Нужны секреты в GitHub: `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`.

### 4. Форматирование (`format_message`)

4 стиля:
- `plain` — без форматирования
- `markdown` — MarkdownV2 с экранированием
- `html` — базовый HTML
- `rich` — Rich Messages 2026 (H1-H6, таблицы, спойлеры, code)

Длинные тексты автоматически режутся на чанки по 4096 символов.

### 5. Каталог (`bot_navigation`)

5 категорий: ai / productivity / ecom / education / fun.

## Pitfalls

| Ошибка | Последствие | Как избежать |
|---|---|---|
| initData без проверки HMAC | Безопасность | Проверяй на backend |
| MarkdownV2 без escape | Сообщение не отправится | `format_message` с `style="markdown"` |
| Забыл .env | Бот не стартует | `cp .env.example .env` |
| webapp вне Telegram | Не работает | Тестируй через @WebAppBot |
| Много handlers в одном файле | Не поддерживается | Разделяй по фичам |

## Источники

- 10+ ботов в проде
- 6 скиллов из Hermes: telegram-bot-aiogram, telegram-bot-docker-deploy, telegram-mini-app-frontend-debugging, telegram-output-style, telegram-bot-catalog-navigation, personal-tg-bot-deploy
