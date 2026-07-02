"""bot_navigation: каталог Telegram-ботов по категориям."""


# Каталог популярных ботов и категорий
CATEGORIES = {
    "ai": {
        "title": "🤖 AI-боты",
        "examples": [
            {"name": "@GPT4Telegrambot", "desc": "GPT-4 в Telegram"},
            {"name": "@ClaudeAIBot", "desc": "Claude в Telegram"},
            {"name": "@PerplexityBot", "desc": "Perplexity AI"},
        ],
    },
    "productivity": {
        "title": "📋 Продуктивность",
        "examples": [
            {"name": "@TodoistBot", "desc": "Todoist в Telegram"},
            {"name": "@NotionBot", "desc": "Notion в Telegram"},
            {"name": "@TrelloBot", "desc": "Trello в Telegram"},
        ],
    },
    "ecom": {
        "title": "🛒 E-commerce",
        "examples": [
            {"name": "Боты-магазины", "desc": "Telegram Shops"},
            {"name": "@ShopifyBot", "desc": "Shopify в Telegram"},
        ],
    },
    "education": {
        "title": "📚 Образование",
        "examples": [
            {"name": "@DuolingoBot", "desc": "Языки"},
            {"name": "@MemriseBot", "desc": "Карточки"},
        ],
    },
    "fun": {
        "title": "🎮 Развлечения",
        "examples": [
            {"name": "@GameeBot", "desc": "Игры в Telegram"},
            {"name": "@StickerBot", "desc": "Стикеры"},
        ],
    },
}


async def run(category: str = None, search: str = None) -> dict:
    """Каталог ботов по категориям.

    Args:
        category: ai / productivity / ecom / education / fun (опц.).
        search: Поиск по названию/описанию (опц.).

    Returns:
        Словарь с категориями и рекомендациями.
    """
    if category and category in CATEGORIES:
        cat = CATEGORIES[category]
        return {
            "category": category,
            "title": cat["title"],
            "examples": cat["examples"],
        }

    if search:
        results = []
        for cat_key, cat in CATEGORIES.items():
            for ex in cat["examples"]:
                if search.lower() in ex["name"].lower() or search.lower() in ex["desc"].lower():
                    results.append({"category": cat_key, **ex})
        return {"search": search, "results": results}

    return {
        "categories": list(CATEGORIES.keys()),
        "all": CATEGORIES,
    }
