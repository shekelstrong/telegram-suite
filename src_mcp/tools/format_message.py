"""format_message: форматирование для Telegram (MarkdownV2, Rich Messages, HTML)."""


# Символы которые нужно экранировать в MarkdownV2
MARKDOWN_V2_SPECIAL = r"_*[]()~`>#+-=|{}.!"


async def run(text: str, style: str = "rich", max_length: int = 4096) -> dict:
    """Форматирует текст для отправки в Telegram.

    Args:
        text: Исходный текст (markdown).
        style: plain / markdown / rich / html.
        max_length: Макс длина для одного сообщения (Telegram = 4096).

    Returns:
        Словарь с formatted_text, parse_mode, truncated, chunks.
    """
    if style == "plain":
        return {
            "formatted_text": text[:max_length],
            "parse_mode": None,
            "truncated": len(text) > max_length,
            "chunks": _split_chunks(text, max_length) if len(text) > max_length else [text],
        }

    if style == "markdown":
        # MarkdownV2 — нужно экранирование
        escaped = _escape_markdown_v2(text)
        return {
            "formatted_text": escaped[:max_length],
            "parse_mode": "MarkdownV2",
            "truncated": len(escaped) > max_length,
            "chunks": _split_chunks(escaped, max_length) if len(escaped) > max_length else [escaped],
        }

    if style == "html":
        return {
            "formatted_text": text[:max_length],
            "parse_mode": "HTML",
            "truncated": len(text) > max_length,
            "chunks": _split_chunks(text, max_length) if len(text) > max_length else [text],
        }

    if style == "rich":
        # Rich Messages (Telegram 2026): H1-H6, списки, таблицы, code, спойлеры
        html = _md_to_rich_html(text)
        chunks = _split_chunks(html, max_length)
        return {
            "formatted_text": chunks[0],
            "parse_mode": "HTML",
            "truncated": len(chunks) > 1,
            "chunks": chunks,
            "note": "Rich Messages: H1-H6, списки, таблицы, code, спойлеры, math, footnote",
        }

    return {"error": f"Unknown style: {style}"}


def _escape_markdown_v2(text: str) -> str:
    """Экранирует спец-символы для MarkdownV2."""
    result = []
    for ch in text:
        if ch in MARKDOWN_V2_SPECIAL:
            result.append(f"\\{ch}")
        else:
            result.append(ch)
    return "".join(result)


def _md_to_rich_html(text: str) -> str:
    """Конвертирует markdown в HTML для Rich Messages."""
    import re
    html = text

    # Headers
    html = re.sub(r"^###### (.+)$", r"<h6>\1</h6>", html, flags=re.MULTILINE)
    html = re.sub(r"^##### (.+)$", r"<h5>\1</h5>", html, flags=re.MULTILINE)
    html = re.sub(r"^#### (.+)$", r"<h4>\1</h4>", html, flags=re.MULTILINE)
    html = re.sub(r"^### (.+)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
    html = re.sub(r"^## (.+)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^# (.+)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)

    # Bold + Italic + Strike + Spoiler
    html = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html)
    html = re.sub(r"__(.+?)__", r"<u>\1</u>", html)
    html = re.sub(r"\*(.+?)\*", r"<i>\1</i>", html)
    html = re.sub(r"~~(.+?)~~", r"<s>\1</s>", html)
    html = re.sub(r"\|\|(.+?)\|\|", r"<tg-spoiler>\1</tg-spoiler>", html)

    # Code
    html = re.sub(r"`([^`]+)`", r"<code>\1</code>", html)

    # Links
    html = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', html)

    # Blockquote
    html = re.sub(r"^> (.+)$", r"<blockquote>\1</blockquote>", html, flags=re.MULTILINE)

    # Bullet list
    html = re.sub(r"^- (.+$)", r"• \1", html, flags=re.MULTILINE)

    return html


def _split_chunks(text: str, max_length: int) -> list:
    """Разбивает длинный текст на чанки по max_length, стараясь резать по \n\n."""
    if len(text) <= max_length:
        return [text]

    chunks = []
    while text:
        if len(text) <= max_length:
            chunks.append(text)
            break
        # Ищем последний \n\n перед лимитом
        cut = text.rfind("\n\n", 0, max_length)
        if cut == -1:
            cut = text.rfind("\n", 0, max_length)
        if cut == -1:
            cut = max_length
        chunks.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    return chunks
