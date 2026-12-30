import pandas as pd


def analyze_market(data):

    if data is None or len(data) < 200:
        return {
            "signal": "WAIT",
            "confidence": 0,
            "reason": "داده کافی برای تحلیل وجود ندارد"
        }

    data = data.copy()

    required = [
        "Close",
        "RSI",
        "EMA20",
        "EMA50",
        "EMA200",
        "MACD",
        "MACD_SIGNAL"
    ]

    if not all(col in data.columns for col in required):
        return {
            "signal": "WAIT",
            "confidence": 0,
            "reason": "اندیکاتورها محاسبه نشده‌اند"
        }

    last = data.iloc[-1]

    close = last["Close"]
    rsi = last["RSI"]
    ema20 = last["EMA20"]
    ema50 = last["EMA50"]
    ema200 = last["EMA200"]
    macd = last["MACD"]
    macd_signal = last["MACD_SIGNAL"]

    values = [
        close, rsi, ema20, ema50,
        ema200, macd, macd_signal
    ]

    if any(pd.isna(v) for v in values):
        return {
            "signal": "WAIT",
            "confidence": 0,
            "reason": "داده‌های تحلیل ناقص هستند"
        }

    buy_score = 0
    sell_score = 0

    if close > ema200:
        buy_score += 1
    elif close < ema200:
        sell_score += 1

    if ema20 > ema50:
        buy_score += 1
    elif ema20 < ema50:
        sell_score += 1

    if macd > macd_signal:
        buy_score += 1
    elif macd < macd_signal:
        sell_score += 1

    if 50 < rsi < 70:
        buy_score += 1
    elif 30 < rsi < 50:
        sell_score += 1

    confidence = max(buy_score, sell_score) * 25

    if buy_score >= 3 and buy_score > sell_score:
        signal = "BUY"
        reason = "نشانه‌های صعودی در اندیکاتورها دیده می‌شود"

    elif sell_score >= 3 and sell_score > buy_score:
        signal = "SELL"
        reason = "نشانه‌های نزولی در اندیکاتورها دیده می‌شود"

    else:
        signal = "WAIT"
        reason = "تأیید کافی برای جهت بازار وجود ندارد"

    return {
        "signal": signal,
        "confidence": confidence,
        "reason": reason
    }