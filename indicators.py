import pandas as pd
import numpy as np


def calculate_rsi(data, period=14):
    delta = data["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(avg_loss.eq(0) & avg_gain.gt(0), 100)
    rsi = rsi.mask(avg_gain.eq(0) & avg_loss.gt(0), 0)

    return rsi


def calculate_ema(data, period=20):
    return data["Close"].ewm(
        span=period,
        adjust=False
    ).mean()


def calculate_macd(data):
    ema12 = calculate_ema(data, 12)
    ema26 = calculate_ema(data, 26)

    macd = ema12 - ema26

    signal = macd.ewm(
        span=9,
        adjust=False
    ).mean()

    return macd, signal


def get_indicators(data):
    data = data.copy()

    if "Close" not in data.columns:
        raise ValueError("Close column is missing")

    data["RSI"] = calculate_rsi(data)
    data["EMA20"] = calculate_ema(data, 20)
    data["EMA50"] = calculate_ema(data, 50)
    data["EMA200"] = calculate_ema(data, 200)

    data["MACD"], data["MACD_SIGNAL"] = calculate_macd(data)

    data["MACD_HIST"] = (
        data["MACD"] - data["MACD_SIGNAL"]
    )

    return data