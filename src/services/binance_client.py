from binance.client import Client
from config.settings import settings

class BinanceClient:
    def __init__(self):
        self.client = Client(
            api_key=settings["BINANCE_API_KEY"],
            api_secret=settings["BINANCE_SECRET_KEY"]
        )

        self.client.API_URL = "https://testnet.binance.vision/api"

    def get_balance(self, asset="BTC"):
        """retorna o salde de um ativo"""
        try:
            info = self.client.get_asset_balance(asset=asset)
            return info
        except Exception as e:
            print(e)
            return None
        
    def get_price(self, symbol="BTCUSDT"):
        """RETORNA PREÇO ATUAL"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker["price"])
        except Exception as e:
            print(f'erro ao buscar saldo: {e}')
            return None