"""miniapp_debug: отладка Telegram Mini App."""

import re
from typing import Optional, List


async def run(code: str, checks: Optional[List[str]] = None) -> dict:
    """Проверяет код Mini App на типовые проблемы.

    Args:
        code: Код Mini App (JS/TS/HTML).
        checks: Какие проверки запустить (по умолчанию все).

    Returns:
        Словарь с issues и recommendations.
    """
    all_checks = [
        "telegram_sdk", "init_data", "theme_params", "viewport",
        "back_button", "main_button", "send_data", "expand",
        "haptic_feedback", "safe_area",
    ]
    checks = checks or all_checks

    issues = []
    recommendations = []

    if "telegram_sdk" in checks:
        if "telegram-web-app.js" not in code and "WebApp" not in code:
            issues.append({
                "severity": "high",
                "check": "telegram_sdk",
                "message": "Не подключён Telegram Web App SDK",
                "fix": 'Добавь: <script src="https://telegram.org/js/telegram-web-app.js"></script>',
            })

    if "init_data" in checks:
        if "initData" in code and "initDataUnsafe" not in code:
            if "sendData" in code or "web_app_data" in code:
                issues.append({
                    "severity": "high",
                    "check": "init_data",
                    "message": "Используется initData (raw) вместо initDataUnsafe + валидации на backend",
                    "fix": "Отправляй initData на backend, проверяй HMAC SHA-256, и только потом доверяй данным",
                })

    if "theme_params" in checks:
        if "themeParams" not in code and "color-scheme" not in code:
            issues.append({
                "severity": "medium",
                "check": "theme_params",
                "message": "Mini App не адаптируется к теме Telegram",
                "fix": 'Используй WebApp.themeParams: const tp = window.Telegram.WebApp.themeParams; document.body.style.backgroundColor = tp.bg_color;',
            })

    if "viewport" in checks:
        if "viewport" in code and "viewport-fit=cover" not in code and "user-scalable" not in code:
            issues.append({
                "severity": "low",
                "check": "viewport",
                "message": "Viewport не оптимизирован для мобильных",
                "fix": 'Используй: <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">',
            })
        if "expand" in code and "viewport" not in code.lower():
            recommendations.append("Вызови WebApp.expand() перед отображением для полноэкранного режима")

    if "back_button" in checks:
        if "BackButton" in code:
            if ".show()" not in code and "showBackButton" not in code:
                issues.append({
                    "severity": "high",
                    "check": "back_button",
                    "message": "BackButton создан но не показан",
                    "fix": "Вызови BackButton.show() чтобы кнопка появилась",
                })
            if ".onClick" not in code and "backButton" not in code.lower():
                issues.append({
                    "severity": "high",
                    "check": "back_button",
                    "message": "BackButton без обработчика onClick",
                    "fix": 'BackButton.onClick(() => { /* navigate back */ })',
                })

    if "main_button" in checks:
        if "MainButton" in code:
            if "setText" not in code:
                issues.append({
                    "severity": "medium",
                    "check": "main_button",
                    "message": "MainButton без setText",
                    "fix": 'MainButton.setText("Подтвердить")',
                })
            if "show()" not in code:
                issues.append({
                    "severity": "medium",
                    "check": "main_button",
                    "message": "MainButton создан но не показан",
                    "fix": "MainButton.show()",
                })

    if "send_data" in checks:
        if "sendData" in code:
            if "WebApp" not in code or "window.Telegram" not in code:
                issues.append({
                    "severity": "high",
                    "check": "send_data",
                    "message": "sendData вызывается не через window.Telegram.WebApp",
                    "fix": "window.Telegram.WebApp.sendData(JSON.stringify(data))",
                })
            if "JSON.stringify" not in code and "JSON" not in code:
                issues.append({
                    "severity": "high",
                    "check": "send_data",
                    "message": "sendData без JSON.stringify — бот получит строку, не объект",
                    "fix": "WebApp.sendData(JSON.stringify(payload))",
                })

    if "expand" in checks:
        if "ready()" not in code and "ready" in code.lower():
            recommendations.append("Вызови WebApp.ready() чтобы скрыть loading spinner")

    if "haptic_feedback" in checks:
        if "HapticFeedback" not in code and "haptic" in code.lower():
            recommendations.append("Используй WebApp.HapticFeedback.impactOccurred('medium') для тактильного отклика")

    if "safe_area" in checks:
        if "safeAreaInset" not in code and "contentSafeAreaInset" not in code:
            recommendations.append("Учитывай safe area: WebApp.safeAreaInset и WebApp.contentSafeAreaInset для отступов")

    return {
        "ok": len([i for i in issues if i["severity"] == "high"]) == 0,
        "issues_count": len(issues),
        "issues": issues,
        "recommendations": recommendations,
    }
