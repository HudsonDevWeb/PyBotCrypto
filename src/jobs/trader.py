import time
from services.trade_service import TradeService
from services.strategy import ImprovedStrategy

class TraderJob:
    def __init__(self, 
                 symbol="BTCUSDT", 
                 interval=60,
                 klines_interval="15m",
                 klines_limit=100,
                 min_usdt_balance=10,
                 trade_quantity=0.001):
        """
        Bot de trading automatizado
        
        Parâmetros:
        - symbol: Par de trading (ex: BTCUSDT)
        - interval: Intervalo entre verificações em segundos (padrão: 60s)
        - klines_interval: Timeframe dos candles (1m, 5m, 15m, 1h, 4h, 1d)
        - klines_limit: Quantidade de candles para análise (padrão: 100)
        - min_usdt_balance: Saldo mínimo em USDT para operar (padrão: 10)
        - trade_quantity: Quantidade por operação em BTC (padrão: 0.001)
        """
        self.symbol = symbol
        self.interval = interval
        self.klines_interval = klines_interval
        self.klines_limit = klines_limit
        self.min_usdt_balance = min_usdt_balance
        self.trade_quantity = trade_quantity
        
        self.trade_service = TradeService()
        
        self.strategy = ImprovedStrategy(
            rsi_period=14,
            rsi_oversold=30,
            rsi_overbought=70,
            ema_short=9,
            ema_long=21,
            min_volume_ratio=1.2,
            stop_loss_pct=2.0,
            take_profit_pct=3.0
        )
        
        self.has_position = False
        self.position_managed_by_bot = False 
        self.cycle_count = 0
        
        self._check_initial_position()

    def _check_initial_position(self):
        """Verifica posição inicial ao iniciar o bot"""
        btc_balance, _ = self.trade_service.get_balance("BTC")
        
        if btc_balance >= self.trade_quantity:
            print(f"[TraderJob] ⚠️  Detectado saldo BTC existente: {btc_balance:.6f}")
            print(f"[TraderJob] 🤔 Essa posição foi aberta por este bot?")
            
            response = input("[TraderJob] Gerenciar essa posição? (s/n): ").lower().strip()
            
            if response == 's':
                self.has_position = True
                self.position_managed_by_bot = True
                print(f"[TraderJob] ✅ Bot irá gerenciar a posição existente")
            else:
                self.has_position = False
                self.position_managed_by_bot = False
                print(f"[TraderJob] ⏭️  Bot irá ignorar posição existente e buscar novas oportunidades")
        else:
            print(f"[TraderJob] ✅ Sem posição aberta. Bot irá buscar oportunidades de COMPRA")

    def check_position(self):
        """Verifica se há posição aberta gerenciada pelo bot"""
        if not self.position_managed_by_bot:
            return False
        
        btc_balance, _ = self.trade_service.get_balance("BTC")
        self.has_position = btc_balance >= self.trade_quantity
        return self.has_position

    def execute_buy(self):
        """Executa ordem de compra se houver saldo suficiente"""
        free_usdt, _ = self.trade_service.get_balance("USDT")
        
        if free_usdt < self.min_usdt_balance:
            print(f"[TraderJob] ⚠️  Saldo USDT insuficiente: ${free_usdt:.2f} (mín: ${self.min_usdt_balance})")
            return False
        
        print(f"[TraderJob] 🟢 Executando COMPRA de {self.trade_quantity} {self.symbol}")
        order = self.trade_service.buy(self.symbol, quantity=self.trade_quantity)
        
        if order:
            self.has_position = True
            self.position_managed_by_bot = True
            return True
        return False

    def execute_sell(self):
        """Executa ordem de venda se houver saldo suficiente"""
        btc_balance, _ = self.trade_service.get_balance("BTC")
        
        if btc_balance < self.trade_quantity:
            print(f"[TraderJob] ⚠️  Saldo BTC insuficiente: {btc_balance:.6f} (mín: {self.trade_quantity})")
            return False
        
        print(f"[TraderJob] 🔴 Executando VENDA de {self.trade_quantity} {self.symbol}")
        order = self.trade_service.sell(self.symbol, quantity=self.trade_quantity)
        
        if order:
            self.has_position = False
            self.position_managed_by_bot = False 
            return True
        return False

    def run_cycle(self):
        """Executa um ciclo de análise e trading"""
        self.cycle_count += 1
        print(f"\n{'='*60}")
        print(f"[TraderJob] 🔄 Ciclo #{self.cycle_count} - {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        
        print(f"[TraderJob] 📊 Buscando dados de mercado...")
        klines = self.trade_service.get_klines(
            symbol=self.symbol,
            interval=self.klines_interval,
            limit=self.klines_limit
        )
        
        if not klines or len(klines) < self.klines_limit:
            print(f"[TraderJob] ⚠️  Dados insuficientes, aguardando próximo ciclo...")
            return
        
        
        current_price = float(klines[-1][4])
        print(f"[TraderJob] 💵 Preço atual: ${current_price:.2f}")
        
        
        self.check_position()
        print(f"[TraderJob] 📍 Posição aberta: {'SIM' if self.has_position else 'NÃO'}")
        
        
        print(f"\n{'─'*60}")
        
        if not self.has_position:
            print(f"[TraderJob] 🔍 Analisando oportunidade de COMPRA...")
            if self.strategy.should_buy(klines):
                self.execute_buy()
            else:
                print(f"[TraderJob] ⏸️  Nenhum sinal de compra. Aguardando...")
        
        else:
            print(f"[TraderJob] 🔍 Analisando oportunidade de VENDA...")
            if self.strategy.should_sell(klines):
                self.execute_sell()
            else:
                print(f"[TraderJob] ⏸️  Mantendo posição. Aguardando sinal de venda...")
        
        status = self.strategy.get_status()
        if status.get('entry_price'):
            current_pnl = ((current_price - status['entry_price']) / status['entry_price']) * 100
            print(f"\n[TraderJob] 📈 P&L atual: {current_pnl:+.2f}%")
            print(f"[TraderJob] 🎯 Take Profit em: {status['take_profit_pct']}%")
            print(f"[TraderJob] 🛑 Stop Loss em: -{status['stop_loss_pct']}%")

    def start(self):
        """Inicia o bot de trading"""
        print(f"\n{'='*60}")
        print(f"[TraderJob] 🤖 BOT DE TRADING INICIADO")
        print(f"{'='*60}")
        print(f"Par: {self.symbol}")
        print(f"Intervalo de verificação: {self.interval}s")
        print(f"Timeframe dos candles: {self.klines_interval}")
        print(f"Quantidade por trade: {self.trade_quantity} BTC")
        print(f"Saldo mínimo USDT: ${self.min_usdt_balance}")
        print(f"{'='*60}\n")
        
        self.trade_service.get_symbol_info(self.symbol)
        
        try:
            while True:
                try:
                    self.run_cycle()
                except Exception as e:
                    print(f"\n[TraderJob] ❌ Erro no ciclo: {e}")
                    print(f"[TraderJob] Continuando em {self.interval}s...")
                
                print(f"\n[TraderJob] ⏰ Próxima verificação em {self.interval}s...")
                print(f"{'='*60}\n")
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            print(f"\n\n{'='*60}")
            print(f"[TraderJob] 🛑 Bot interrompido pelo usuário")
            print(f"[TraderJob] Total de ciclos executados: {self.cycle_count}")
            print(f"{'='*60}\n")

if __name__ == "__main__":
    bot = TraderJob(
        symbol="BTCUSDT",
        interval=60,              
        klines_interval="15m",    
        klines_limit=100,         
        min_usdt_balance=10,      
        trade_quantity=0.001      
    )
    
    bot.start()