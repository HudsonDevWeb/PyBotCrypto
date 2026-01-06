import time
from services.trade_service import TradeService
from services.strategy import SimpleStrategy

class TraderJob:
    def __init__(self, symbol="BTCUSDT", interval=30):
        self.symbol = symbol
        self.interval = interval
        self.trade_service = TradeService()
        self.strategy = SimpleStrategy(
            buy_threshold=28000,  # exemplo
            sell_threshold=29000
        )

    def start(self):
        print(f"[TraderJob] Iniciando bot para {self.symbol}")
        while True:
            price = self.trade_service.client.get_price(self.symbol)
            print(f"[TraderJob] Preço atual: {price}")

            free_balance, _ = self.trade_service.get_balance("USDT")

            if self.strategy.should_buy(price) and free_balance >= 10: 
                self.trade_service.buy(self.symbol, quantity=0.001)

            btc_balance, _ = self.trade_service.get_balance("BTC")
            if self.strategy.should_sell(price) and btc_balance >= 0.001:
                self.trade_service.sell(self.symbol, quantity=0.001)

            time.sleep(self.interval)
