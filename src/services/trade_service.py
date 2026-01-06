from services.binance_client import BinanceClient
from utils.telegram_notifier import TelegramNotifier

class TradeService:
    def __init__(self):
        self.client = BinanceClient()
        self.notifier = TelegramNotifier()

    def get_balance(self, asset="USDT"):
        """Retorna saldo livre e travado de um ativo"""
        balance = self.client.client.get_asset_balance(asset=asset)
        if balance:
            free = float(balance.get("free", 0))
            locked = float(balance.get("locked", 0))
            print(f"[TradeService] Saldo {asset} -> Livre: {free}, Travado: {locked}")
            return free, locked
        return 0, 0
    
    def get_klines(self, symbol="BTCUSDT", interval="15m", limit=100):

       # Busca dados de candles da Binance
        
        try:
            klines = self.client.client.get_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            print(f"[TradeService] Obtidos {len(klines)} candles de {symbol} ({interval})")
            return klines
        except Exception as e:
            print(f"[TradeService] Erro ao buscar klines: {e}")
            return []

    def get_current_price(self, symbol="BTCUSDT"):
        # Retorna preço atual do símbolo
        try:
            ticker = self.client.client.get_symbol_ticker(symbol=symbol)
            price = float(ticker['price'])
            print(f"[TradeService] Preço atual {symbol}: ${price:.2f}")
            return price
        except Exception as e:
            print(f"[TradeService] Erro ao buscar preço: {e}")
            return None

    def buy(self, symbol="BTCUSDT", quantity=0.001):

        # Executa ordem de compra a mercado
        
        try:
            order = self.client.client.order_market_buy(
                symbol=symbol, 
                quantity=quantity
            )
            
            filled_qty = float(order.get('executedQty', 0))
            avg_price = float(order.get('cummulativeQuoteQty', 0)) / filled_qty if filled_qty > 0 else 0
            
            print(f"[TradeService] ✅ COMPRA executada: {filled_qty} {symbol} @ ${avg_price:.2f}")
            
            self.notifier.send_message(
                f"💰 COMPRA EXECUTADA\n"
                f"Par: {symbol}\n"
                f"Quantidade: {filled_qty}\n"
                f"Preço médio: ${avg_price:.2f}\n"
                f"Total: ${avg_price * filled_qty:.2f}"
            )
            
            return order
        except Exception as e:
            error_msg = str(e)
            print(f"[TradeService] ❌ Erro ao comprar: {error_msg}")
            self.notifier.send_message(f"⚠️ Erro ao comprar {symbol}: {error_msg}")
            return None

    def sell(self, symbol="BTCUSDT", quantity=0.001):

        # Executa ordem de venda a mercado
        
        try:
            order = self.client.client.order_market_sell(
                symbol=symbol, 
                quantity=quantity
            )
            
            filled_qty = float(order.get('executedQty', 0))
            avg_price = float(order.get('cummulativeQuoteQty', 0)) / filled_qty if filled_qty > 0 else 0
            
            print(f"[TradeService] ✅ VENDA executada: {filled_qty} {symbol} @ ${avg_price:.2f}")
            

            self.notifier.send_message(
                f"📉 VENDA EXECUTADA\n"
                f"Par: {symbol}\n"
                f"Quantidade: {filled_qty}\n"
                f"Preço médio: ${avg_price:.2f}\n"
                f"Total: ${avg_price * filled_qty:.2f}"
            )
            
            return order
        except Exception as e:
            error_msg = str(e)
            print(f"[TradeService] ❌ Erro ao vender: {error_msg}")
            self.notifier.send_message(f"⚠️ Erro ao vender {symbol}: {error_msg}")
            return None

    def get_symbol_info(self, symbol="BTCUSDT"):
        try:
            info = self.client.client.get_symbol_info(symbol)
            
            filters = {f['filterType']: f for f in info['filters']}
            
            lot_size = filters.get('LOT_SIZE', {})
            min_qty = float(lot_size.get('minQty', 0))
            step_size = float(lot_size.get('stepSize', 0))
            
            print(f"[TradeService] Info {symbol}:")
            print(f"  Quantidade mínima: {min_qty}")
            print(f"  Step size: {step_size}")
            
            return info
        except Exception as e:
            print(f"[TradeService] Erro ao buscar info do símbolo: {e}")
            return None