class ImprovedStrategy:
    def __init__(self, 
                 rsi_period=14,
                 rsi_oversold=30,
                 rsi_overbought=70,
                 ema_short=9,
                 ema_long=21,
                 min_volume_ratio=1.2,
                 stop_loss_pct=2.0,
                 take_profit_pct=3.0):

        # Estratégia baseada em RSI + EMA + Volume
        
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.ema_short = ema_short
        self.ema_long = ema_long
        self.min_volume_ratio = min_volume_ratio
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        
        self.entry_price = None

    def calculate_rsi(self, prices):
        """Calcula o RSI (Relative Strength Index)"""
        if len(prices) < self.rsi_period + 1:
            return 50
        
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = [d if d > 0 else 0 for d in deltas]
        losses = [-d if d < 0 else 0 for d in deltas]
        
        avg_gain = sum(gains[-self.rsi_period:]) / self.rsi_period
        avg_loss = sum(losses[-self.rsi_period:]) / self.rsi_period
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def calculate_ema(self, prices, period):
        """Calcula a EMA (Exponential Moving Average)"""
        if len(prices) < period:
            return sum(prices) / len(prices)
        
        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period
        
        for price in prices[period:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
        
        return ema

    def calculate_volume_ratio(self, volumes):
        """Calcula a relação entre volume atual e média"""
        if len(volumes) < 20:
            return 1.0
        
        avg_volume = sum(volumes[-20:-1]) / 19
        current_volume = volumes[-1]
        
        if avg_volume == 0:
            return 1.0
        
        return current_volume / avg_volume

    def should_buy(self, klines_data):

        # Determina se deve comprar baseado em múltiplos indicadores
        
        if len(klines_data) < max(self.rsi_period + 1, self.ema_long):
            print("[Strategy] Dados insuficientes para análise")
            return False
        
        closes = [float(k[4]) for k in klines_data]
        volumes = [float(k[5]) for k in klines_data]
        
        rsi = self.calculate_rsi(closes)
        ema_short_val = self.calculate_ema(closes, self.ema_short)
        ema_long_val = self.calculate_ema(closes, self.ema_long)
        volume_ratio = self.calculate_volume_ratio(volumes)
        
        current_price = closes[-1]
        
        rsi_condition = rsi < self.rsi_oversold
        ema_condition = ema_short_val > ema_long_val
        volume_condition = volume_ratio >= self.min_volume_ratio
        
        print(f"[Strategy] Análise de COMPRA:")
        print(f"  Preço atual: ${current_price:.2f}")
        print(f"  RSI: {rsi:.2f} (oversold < {self.rsi_oversold}): {'✓' if rsi_condition else '✗'}")
        print(f"  EMA {self.ema_short}: ${ema_short_val:.2f} | EMA {self.ema_long}: ${ema_long_val:.2f}")
        print(f"  EMA cruzamento: {'✓' if ema_condition else '✗'}")
        print(f"  Volume ratio: {volume_ratio:.2f}x (min {self.min_volume_ratio}x): {'✓' if volume_condition else '✗'}")
        
        # Decisão: precisa de pelo menos 2 de 3 condições
        conditions_met = sum([rsi_condition, ema_condition, volume_condition])
        should_buy = conditions_met >= 2
        
        if should_buy:
            self.entry_price = current_price
            print(f"[Strategy] 🟢 SINAL DE COMPRA ({conditions_met}/3 condições)")
        
        return should_buy

    def should_sell(self, klines_data):

       # Determina se deve vender baseado em múltiplos indicadores
        

        if len(klines_data) < max(self.rsi_period + 1, self.ema_long):
            return False
        
        closes = [float(k[4]) for k in klines_data]
        current_price = closes[-1]
        
        rsi = self.calculate_rsi(closes)
        ema_short_val = self.calculate_ema(closes, self.ema_short)
        ema_long_val = self.calculate_ema(closes, self.ema_long)
        
        rsi_condition = rsi > self.rsi_overbought
        ema_condition = ema_short_val < ema_long_val
        
        stop_loss_hit = False
        take_profit_hit = False
        
        if self.entry_price:
            price_change_pct = ((current_price - self.entry_price) / self.entry_price) * 100
            stop_loss_hit = price_change_pct <= -self.stop_loss_pct
            take_profit_hit = price_change_pct >= self.take_profit_pct
            
            print(f"[Strategy] Mudança desde entrada: {price_change_pct:+.2f}%")
            if stop_loss_hit:
                print(f"[Strategy] 🔴 STOP LOSS atingido!")
            if take_profit_hit:
                print(f"[Strategy] 🎯 TAKE PROFIT atingido!")
        
        print(f"[Strategy] Análise de VENDA:")
        print(f"  Preço atual: ${current_price:.2f}")
        print(f"  RSI: {rsi:.2f} (overbought > {self.rsi_overbought}): {'✓' if rsi_condition else '✗'}")
        print(f"  EMA {self.ema_short}: ${ema_short_val:.2f} | EMA {self.ema_long}: ${ema_long_val:.2f}")
        print(f"  EMA cruzamento baixa: {'✓' if ema_condition else '✗'}")
        
        if stop_loss_hit or take_profit_hit:
            self.entry_price = None
            return True
        
        conditions_met = sum([rsi_condition, ema_condition])
        should_sell = conditions_met >= 2
        
        if should_sell:
            self.entry_price = None
            print(f"[Strategy] 🔴 SINAL DE VENDA ({conditions_met}/2 condições)")
        
        return should_sell

    def get_status(self):
        """Retorna status atual da estratégia"""
        return {
            "rsi_period": self.rsi_period,
            "rsi_oversold": self.rsi_oversold,
            "rsi_overbought": self.rsi_overbought,
            "ema_short": self.ema_short,
            "ema_long": self.ema_long,
            "min_volume_ratio": self.min_volume_ratio,
            "stop_loss_pct": self.stop_loss_pct,
            "take_profit_pct": self.take_profit_pct,
            "entry_price": self.entry_price
        }