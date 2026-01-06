from jobs.trader import TraderJob

def main():
    print("Bot da Binance iniciado!")
    trader = TraderJob(symbol="BTCUSDT", interval=30)
    trader.start()

if __name__ == "__main__":
    main()
