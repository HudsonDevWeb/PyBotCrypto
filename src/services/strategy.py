class SimpleStrategy:
    def __init__(self, buy_threshold=28000, sell_threshold=29000):
        self.buy_threshold = buy_threshold
        self.sell_threshold = sell_threshold

    def should_buy(self, price):
        return price < self.buy_threshold

    def should_sell(self, price):
        return price > self.sell_threshold
