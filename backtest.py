import pandas as pd


def run_backtest(data, initial_balance=10000):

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
        raise ValueError("اندیکاتورها کامل نیستند.")

    data = data.dropna(subset=required).copy()

    if len(data) < 200:
        raise ValueError("داده کافی برای بک‌تست وجود ندارد.")

    buy_condition = (
        (data["Close"] > data["EMA200"]) &
        (data["EMA20"] > data["EMA50"]) &
        (data["MACD"] > data["MACD_SIGNAL"]) &
        (data["RSI"] > 50)
    )

    sell_condition = (
        (data["Close"] < data["EMA200"]) &
        (data["EMA20"] < data["EMA50"]) &
        (data["MACD"] < data["MACD_SIGNAL"]) &
        (data["RSI"] < 50)
    )

    data["Position"] = 0

    data.loc[buy_condition, "Position"] = 1
    data.loc[sell_condition, "Position"] = -1

    # اعمال سیگنال با یک کندل تأخیر
    data["Position"] = data["Position"].shift(1).fillna(0)

    data["Market_Return"] = data["Close"].pct_change().fillna(0)

    data["Strategy_Return"] = (
        data["Position"] * data["Market_Return"]
    )

    data["Equity"] = (
        initial_balance *
        (1 + data["Strategy_Return"]).cumprod()
    )

    data["Peak"] = data["Equity"].cummax()

    data["Drawdown"] = (
        data["Equity"] / data["Peak"] - 1
    )

    total_return = (
        data["Equity"].iloc[-1] / initial_balance - 1
    ) * 100

    max_drawdown = data["Drawdown"].min() * 100

    active_periods = data[data["Position"] != 0]

    win_rate = 0

    if len(active_periods) > 0:
        wins = (
            active_periods["Strategy_Return"] > 0
        ).sum()

        win_rate = wins / len(active_periods) * 100

    return {
        "initial_balance": initial_balance,
        "final_balance": round(data["Equity"].iloc[-1], 2),
        "total_return": round(total_return, 2),
        "max_drawdown": round(max_drawdown, 2),
        "win_rate": round(win_rate, 2),
        "history": data
    }
