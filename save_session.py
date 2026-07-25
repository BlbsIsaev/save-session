"""save-session — сохранение сессии hh.ru в файл куков.

Запуск:
    save-session cookies.json
    save-session my_account.json
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Stealth-скрипт (идентичен browser.py основного парсера)
# ---------------------------------------------------------------------------

_STEALTH_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    configurable: true,
});

Object.defineProperty(navigator, 'plugins', {
    get: () => [
        {filename: 'internal-pdf-viewer', description: 'Portable Document Format'},
        {filename: 'chrome-extension', description: 'Chrome PDF Plugin'},
    ],
    configurable: true,
});

Object.defineProperty(navigator, 'languages', {
    get: () => ['ru-RU', 'ru', 'en-US', 'en'],
    configurable: true,
});

window.chrome = window.chrome || {};
window.chrome.runtime = window.chrome.runtime || {};

const originalQuery = window.navigator.permissions.query;
window.navigator.permissions.query = (parameters) =>
    parameters.name === 'notifications'
        ? Promise.resolve({state: Notification.permission})
        : originalQuery(parameters);
"""

# ---------------------------------------------------------------------------
# Случайный viewport (идентично utils.py основного парсера)
# ---------------------------------------------------------------------------

import random


def _random_viewport() -> dict:
    presets = [
        {"width": 1920, "height": 1080},
        {"width": 1440, "height": 900},
        {"width": 1366, "height": 768},
        {"width": 1536, "height": 864},
    ]
    return random.choice(presets)


# ---------------------------------------------------------------------------
# Основная логика
# ---------------------------------------------------------------------------


async def save_session(cookies_path: Path) -> None:
    from playwright.async_api import async_playwright

    print(f"\n🌐 Открываем браузер для авторизации на hh.ru...")
    print("   Войдите в аккаунт вручную, затем нажмите Enter в терминале.\n")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-infobars",
                "--window-size=1920,1080",
            ],
        )

        viewport = _random_viewport()
        context = await browser.new_context(
            viewport=viewport,
            locale="ru-RU",
            timezone_id="Europe/Moscow",
        )
        await context.add_init_script(script=_STEALTH_SCRIPT)

        page = await context.new_page()
        await page.goto("https://hh.ru/account/login", wait_until="domcontentloaded")

        # input() блокирует поток — выносим в executor, чтобы не заморозить event loop
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, input, "\nНажмите Enter после успешной авторизации...\n")

        # Сохраняем куки
        cookies = await context.cookies()
        cookies_path.parent.mkdir(parents=True, exist_ok=True)
        with cookies_path.open("w", encoding="utf-8") as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)

        await context.close()
        await browser.close()

    print(f"\n✅ Сессия сохранена в: {cookies_path}")
    print("   Теперь можно использовать этот файл в hh-scraper apply --cookies\n")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def main() -> None:
    if len(sys.argv) != 2:
        print("Использование:  save-session <имя_файла.json>")
        print("Пример:         save-session cookies.json")
        sys.exit(1)

    cookies_path = Path(sys.argv[1])
    if not cookies_path.suffix:
        cookies_path = cookies_path.with_suffix(".json")

    asyncio.run(save_session(cookies_path))


if __name__ == "__main__":
    main()
