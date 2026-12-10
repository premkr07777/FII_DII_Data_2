"""Optional: post the PNG to a Telegram chat/channel. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID."""
import os, requests

def send_telegram(path, caption=""):
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return
    with open(path, "rb") as f:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendDocument",
                          data={"chat_id": chat, "caption": caption}, files={"document": f}, timeout=60)
    print("Telegram:", r.status_code)
