import requests
from config.settings import settings

TELEGRAM_TOKEN = settings["TELEGRAM_TOKEN"]
TELEGRAM_CHAT_ID = settings["TELEGRAM_CHAT_ID"]

class TelegramNotifier:
    @staticmethod
    def send_message(message: str):
        if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
            print("[TelegramNotifier] Token ou chat_id não configurado.")
            return

        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        data = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message
        }

        try:
            response = requests.post(url, data=data)
            if response.status_code == 200:
                return
            else:
                print(f"[TelegramNotifier] Erro ao enviar mensagem: {response.text}")
        except Exception as e:
            print(f"[TelegramNotifier] Exception ao enviar mensagem: {e}")
