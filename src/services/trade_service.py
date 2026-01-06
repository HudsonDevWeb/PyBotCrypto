from services.binance_client import BinanceClient
from utils.telegram_notifier import TelegramNotifier

class TradeService:
    def __init__(self):
        self.client = BinanceClient()
        self.notifier = TelegramNotifier()

    def get_balance(self, asset="USDT"):
        balance = self.client.client.get_asset_balance(asset=asset)
        if balance:
            free = float(balance.get("free", 0))
            locked = float(balance.get("locked", 0))
            print(f"[TradeService] Saldo {asset} -> Livre: {free}, Travado: {locked}")
            return free, locked
        return 0, 0
    
    def get_klines(self, symbol, interval, limit):
        """Busca dados de candles da Binance"""
        return self.client.client.get_klines(
            symbol=symbol,
            interval=interval,
            limit=limit
        )

    def buy(self, symbol="BTCUSDT", quantity=0.001):
        try:
            order = self.client.client.order_market_buy(symbol=symbol, quantity=quantity)
            print(f"[TradeService] Ordem de COMPRA executada: {quantity} {symbol}")
            # self.notifier.send_message(f"💰 COMPRA executada: {quantity} {symbol}")
            return order
        except Exception as e:
            print(f"[TradeService] Erro ao comprar: {e}")
            self.notifier.send_message(f"⚠️ Erro ao comprar {symbol}: {e}")
            return None

    def sell(self, symbol="BTCUSDT", quantity=0.001):
        try:
            order = self.client.client.order_market_sell(symbol=symbol, quantity=quantity)
            print(f"[TradeService] Ordem de VENDA executada: {quantity} {symbol}")
            # self.notifier.send_message(f"📉 VENDA executada: {quantity} {symbol}")
            return order
        except Exception as e:
            print(f"[TradeService] Erro ao vender: {e}")
            self.notifier.send_message(f"⚠️ Erro ao vender {symbol}: {e}")
            return None
