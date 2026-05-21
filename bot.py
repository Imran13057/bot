# ==============================
# SIMPLE CRYPTO PAPER TRADING BOT
# ==============================

import ccxt
import pandas as pd
import ta
import time

SYMBOL = "BTC/USDT"
TIMEFRAME = "1h"
LIMIT = 100
BALANCE = 1000
POSITION = None
ENTRY_PRICE = 0

exchange = ccxt.binance()

def get_data():
    bars = exchange.fetch_ohlcv(SYMBOL, timeframe=TIMEFRAME, limit=LIMIT)
    df = pd.DataFrame(bars, columns=["time","open","high","low","close","volume"])
    return df

def apply_strategy(df):
    df['rsi'] = ta.momentum.RSIIndicator(df['close']).rsi()
    df['ema'] = ta.trend.EMAIndicator(df['close'], window=50).ema_indicator()
    return df

def check_signal(df):
    last = df.iloc[-1]

    if last['rsi'] < 30 and last['close'] > last['ema']:
        return "BUY"
    elif last['rsi'] > 70:
        return "SELL"
    return "HOLD"

def run_bot():
    global BALANCE, POSITION, ENTRY_PRICE

    while True:
        try:
            df = get_data()
            df = apply_strategy(df)
            signal = check_signal(df)
            price = df['close'].iloc[-1]

            print(f"Price: {price} | Signal: {signal}")

            if signal == "BUY" and POSITION is None:
                POSITION = "LONG"
                ENTRY_PRICE = price
                print(f"BUY at {price}")

            elif signal == "SELL" and POSITION == "LONG":
                profit = (price - ENTRY_PRICE)
                BALANCE += profit
                print(f"SELL at {price} | Profit: {profit} | Balance: {BALANCE}")
                POSITION = None

            if POSITION == "LONG":
                change = (price - ENTRY_PRICE) / ENTRY_PRICE

                if change <= -0.02:
                    print("STOP LOSS HIT")
                    POSITION = None
                elif change >= 0.04:
                    print("TAKE PROFIT HIT")
                    BALANCE += price - ENTRY_PRICE
                    POSITION = None

            time.sleep(60)

        except Exception as e:
            print("Error:", e)
            time.sleep(10)

run_bot()
