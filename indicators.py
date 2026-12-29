import pandas as pd
import numpy as np


def calculate_rsi(data, period=14):

    delta = data["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()

    rs = avg_gain / avg_loss

    rsi = 100 - (100 / (1 + rs))

    return rsi


def calculate_ema(data, period=20):

    return data["Close"].ewm(
        span=period,
        adjust=False
    ).mean()


def calculate_macd(data):

    ema12 = data["Close"].ewm(
        span=12,
        adjust=False
    ).mean()

    ema26 = data["Close"].ewm(
        span=26,
        adjust=False
    ).mean()

    macd = ema12 - ema26

    signal = macd.ewm(
        span=9,
        adjust=False
    ).mean()

    return macd, signal


def get_indicators(data):

    data = data.copy()

    data["RSI"] = calculate_rsi(data)
    data["EMA20"] = calculate_ema(data)

    data["MACD"], data["MACD_SIGNAL"] = calculate_macd(data)

    return data
