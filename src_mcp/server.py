"""Telegram Suite MCP Server."""

import asyncio
import os
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from src_mcp.tools import bot_scaffold, miniapp_debug, docker_deploy, format_message, bot_navigation


app = Server("telegram-suite")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="bot_scaffold",
            description="Генерация скелета Telegram-бота на aiogram 3: bot.py, Dockerfile, docker-compose.yml, .env.example, FSM, healthcheck.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Имя бота (например 'lead-qualifier')"},
                    "features": {"type": "array", "items": {"type": "string"},
                                 "description": "Фичи: fsm, llm, payments, admin, webapp, scheduler"},
                    "output_dir": {"type": "string", "default": "./"},
                },
                "required": ["name"],
            },
        ),
        Tool(
            name="miniapp_debug",
            description="Отладка Telegram Mini App: проверить tg.WebView API, initData, themeParams, viewport, кнопки BackButton/MainButton.",
            inputSchema={
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "Код Mini App"},
                    "checks": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["code"],
            },
        ),
        Tool(
            name="docker_deploy",
            description="Генерация Dockerfile + docker-compose.yml + GitHub Actions workflow для деплоя aiogram-бота на VPS.",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "vps_host": {"type": "string", "description": "SSH host"},
                    "vps_user": {"type": "string", "default": "root"},
                    "vps_path": {"type": "string", "default": "/root/Projects/<name>"},
                },
                "required": ["name"],
            },
        ),
        Tool(
            name="format_message",
            description="Форматирование сообщения для Telegram: MarkdownV2 escape, Rich Messages (H1-H6, списки, таблицы, code, спойлеры), ограничения длины.",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "style": {"type": "string", "enum": ["plain", "markdown", "rich", "html"],
                              "default": "rich"},
                    "max_length": {"type": "integer", "default": 4096},
                },
                "required": ["text"],
            },
        ),
        Tool(
            name="bot_navigation",
            description="Каталог Telegram-ботов по категориям. Поиск по нише, стеку, цене. Рекомендации для старта.",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "ai / productivity / ecom / education / health / fun"},
                    "search": {"type": "string"},
                },
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    import json
    try:
        if name == "bot_scaffold":
            result = await bot_scaffold.run(**arguments)
        elif name == "miniapp_debug":
            result = await miniapp_debug.run(**arguments)
        elif name == "docker_deploy":
            result = await docker_deploy.run(**arguments)
        elif name == "format_message":
            result = await format_message.run(**arguments)
        elif name == "bot_navigation":
            result = await bot_navigation.run(**arguments)
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {type(e).__name__}: {e}")]


async def main():
    async with stdio_server() as (rs, ws):
        await app.run(rs, ws, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
