import os
import time
import requests
from bs4 import BeautifulSoup

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "-1005890039656").strip()
OLX_URL = os.environ.get(
    "OLX_URL",
    "https://www.olx.uz/d/transport/legkovye-avtomobili/",
).strip()
CHECK_INTERVAL = int(os.environ.get("CHECK_INTERVAL", "300"))
CONTACT_PHONE = "+998(90)-030-30-30"
BRAND_NAME = "Avtovolki.uz №1"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"
    )
}


def send_telegram(text: str) -> None:
    if not BOT_TOKEN:
        print("BOT_TOKEN kiritilmagan")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(
            url,
            json={
                "chat_id": CHANNEL_ID,
                "text": text,
                "disable_web_page_preview": False,
            },
            timeout=20,
        )
    except Exception as exc:
        print(f"Telegram xatosi: {exc}")


def fetch_listings() -> list[dict]:
    resp = requests.get(OLX_URL, headers=HEADERS, timeout=25)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    items = []
    seen = set()
    for link in soup.select("a[href*='/d/obyavlenie/']"):
        href = link.get("href", "").split("?")[0]
        if not href or href in seen:
            continue
        if href.startswith("/"):
            href = "https://www.olx.uz" + href
        title = " ".join(link.get_text(" ", strip=True).split())
        if len(title) < 4:
            continue
        seen.add(href)
        items.append({"title": title, "url": href})
    return items[:25]


def main() -> None:
    if not BOT_TOKEN:
        print("Xato: Environment Variables ichida BOT_TOKEN topilmadi.")
        while True:
            time.sleep(60)

    seen_urls = set()
    try:
        initial = fetch_listings()
        for item in initial:
            seen_urls.add(item["url"])
        send_telegram(
            f"✅ {BRAND_NAME} OLX kuzatuv boti ishga tushdi.\n"
            f"Boshlang'ich e'lonlar: {len(seen_urls)} ta\n"
            f"Aloqa: {CONTACT_PHONE}"
        )
    except Exception as exc:
        print(f"Boshlang'ich tekshiruv xatosi: {exc}")

    while True:
        time.sleep(CHECK_INTERVAL)
        try:
            listings = fetch_listings()
            new_items = [x for x in listings if x["url"] not in seen_urls]
            for item in reversed(new_items):
                seen_urls.add(item["url"])
                msg = (
                    f"🚗 {BRAND_NAME} — Yangi e'lon\n"
                    f"📌 {item['title']}\n"
                    f"🔗 {item['url']}\n"
                    f"📞 {CONTACT_PHONE}"
                )
                send_telegram(msg)
                time.sleep(1)
        except Exception as exc:
            print(f"Kuzatuv xatosi: {exc}")


if __name__ == "__main__":
    main()
