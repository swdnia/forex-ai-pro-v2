import pandas as pd


def calculate_indicators(data):
    data = data.copy()

    data["SMA20"] = data["Close"].rolling(20).mean()
    data["SMA50"] = data["Close"].rolling(50).mean()

    return data


def analyze_market(data):

    if len(data) < 50:
        return "WAIT"

    data = calculate_indicators(data)

    sma20 = data["SMA20"].iloc[-1]
    sma50 = data["SMA50"].iloc[-1]

    if pd.isna(sma20) or pd.isna(sma50):
        return "WAIT"

    if sma20 > sma50:
        return "BUY"

    elif sma20 < sma50:
        return "SELL"

    return "WAIT"
