import pandas as pd


def run_backtest(data, initial_balance=1000):

    data = data.copy()

    required = [
        "Close",
        "EMA20",
        "EMA50",
        "EMA200",
        "RSI",
        "MACD",
        "MACD_SIGNAL"
    ]

    if not all(col in data.columns for col in required):
        raise ValueError("داده‌های اندیکاتورها کامل نیستند")

    if len(data) < 200:
        return {
            "Initial Balance": initial_balance,
            "Final Balance": initial_balance,
            "Profit": 0,
            "Profit Percent": 0,
            "Trades": 0,
            "Win Rate": 0
        }

    balance = float(initial_balance)
    position = 0
    entry_price = 0

    trades = []
    wins = 0

    for i in range(1, len(data)):

        price = float(data["Close"].iloc[i])

        ema20 = data["EMA20"].iloc[i]
        ema50 = data["EMA50"].iloc[i]
        ema200 = data["EMA200"].iloc[i]

        rsi = data["RSI"].iloc[i]

        macd = data["MACD"].iloc[i]
        signal = data["MACD_SIGNAL"].iloc[i]

        if pd.isna([ema20, ema50, ema200, rsi, macd, signal]).any():
            continue

        buy_signal = (
            ema20 > ema50 > ema200
            and rsi > 50
            and macd > signal
        )

        sell_signal = (
            ema20 < ema50 < ema200
            and rsi < 50
            and macd < signal
        )

        if position == 0:

            if buy_signal:
                position = 1
                entry_price = price

            elif sell_signal:
                position = -1
                entry_price = price

        elif position == 1 and sell_signal:

            profit_percent = (price - entry_price) / entry_price
            profit = balance * profit_percent

            balance += profit

            trades.append(profit)

            if profit > 0:
                wins += 1

            position = 0

        elif position == -1 and buy_signal:

            profit_percent = (entry_price - price) / entry_price
            profit = balance * profit_percent

            balance += profit

            trades.append(profit)

            if profit > 0:
                wins += 1

            position = 0

    total_trades = len(trades)

    win_rate = (
        (wins / total_trades) * 100
        if total_trades > 0 else 0
    )

    total_profit = balance - initial_balance

    profit_percent = (
        (total_profit / initial_balance) * 100
    )

    return {
        "Initial Balance": round(initial_balance, 2),
        "Final Balance": round(balance, 2),
        "Profit": round(total_profit, 2),
        "Profit Percent": round(profit_percent, 2),
        "Trades": total_trades,
        "Win Rate": round(win_rate, 2)
    }