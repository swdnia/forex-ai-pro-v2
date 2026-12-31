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

    balance = float(initial_balance)
    position = 0
    entry_price = 0.0

    equity_history = []
    trades = []

    for i in range(1, len(data)):

        price = float(data["Close"].iloc[i])

        ema20 = data["EMA20"].iloc[i]
        ema50 = data["EMA50"].iloc[i]
        ema200 = data["EMA200"].iloc[i]
        rsi = data["RSI"].iloc[i]
        macd = data["MACD"].iloc[i]
        signal = data["MACD_SIGNAL"].iloc[i]

        if pd.isna([
            ema20, ema50, ema200,
            rsi, macd, signal
        ]).any():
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

            profit = balance * (
                (price - entry_price) / entry_price
            )

            balance += profit
            trades.append(profit)
            position = 0

        elif position == -1 and buy_signal:

            profit = balance * (
                (entry_price - price) / entry_price
            )

            balance += profit
            trades.append(profit)
            position = 0

        equity_history.append({
            "Time": data.index[i],
            "Equity": balance
        })

    # بستن موقعیت باز در آخرین قیمت
    if position != 0:

        price = float(data["Close"].iloc[-1])

        if position == 1:
            profit = balance * (
                (price - entry_price) / entry_price
            )
        else:
            profit = balance * (
                (entry_price - price) / entry_price
            )

        balance += profit
        trades.append(profit)

    total_trades = len(trades)

    wins = sum(1 for trade in trades if trade > 0)

    win_rate = (
        wins / total_trades * 100
        if total_trades else 0
    )

    total_profit = balance - initial_balance

    profit_percent = (
        total_profit / initial_balance * 100
    )

    history = pd.DataFrame(equity_history)

    return {
        "Initial Balance": round(initial_balance, 2),
        "Final Balance": round(balance, 2),
        "Profit": round(total_profit, 2),
        "Profit Percent": round(profit_percent, 2),
        "Trades": total_trades,
        "Win Rate": round(win_rate, 2),
        "history": history
    }