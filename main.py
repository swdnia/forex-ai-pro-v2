import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(
    page_title="FOREX AI PRO",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 FOREX AI PRO")
st.caption("Advanced Market Analysis Dashboard")

st.sidebar.header("تنظیمات تحلیل")

symbols = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "AUD/USD": "AUDUSD=X",
    "USD/CAD": "USDCAD=X",
    "XAU/USD (Gold)": "GC=F"
}

selected_symbol = st.sidebar.selectbox(
    "انتخاب جفت ارز",
    list(symbols.keys())
)

symbol = symbols[selected_symbol]

timeframes = {
    "15 دقیقه": ("5d", "15m"),
    "30 دقیقه": ("1mo", "30m"),
    "1 ساعت": ("3mo", "1h"),
    "1 روز": ("1y", "1d")
}

selected_timeframe = st.sidebar.selectbox(
    "تایم فریم",
    list(timeframes.keys())
)

period, interval = timeframes[selected_timeframe]

if st.sidebar.button("شروع تحلیل بازار"):

    with st.spinner("در حال دریافت اطلاعات بازار..."):

        try:
            data = yf.download(
                symbol,
                period=period,
                interval=interval,
                progress=False
            )

            if data.empty:
                st.error("اطلاعات بازار دریافت نشد.")

            else:

                close = data["Close"]

                if isinstance(close, pd.DataFrame):
                    close = close.iloc[:, 0]

                data["SMA20"] = close.rolling(20).mean()
                data["SMA50"] = close.rolling(50).mean()

                delta = close.diff()

                gain = delta.clip(lower=0)
                loss = -delta.clip(upper=0)

                avg_gain = gain.rolling(14).mean()
                avg_loss = loss.rolling(14).mean()

                rs = avg_gain / avg_loss

                data["RSI"] = 100 - (100 / (1 + rs))

                ema12 = close.ewm(span=12).mean()
                ema26 = close.ewm(span=26).mean()

                data["MACD"] = ema12 - ema26

                data["MACD_SIGNAL"] = (
                    data["MACD"].ewm(span=9).mean()
                )

                price = float(close.iloc[-1])
                sma20 = float(data["SMA20"].iloc[-1])
                sma50 = float(data["SMA50"].iloc[-1])
                rsi = float(data["RSI"].iloc[-1])

                macd = float(data["MACD"].iloc[-1])
                macd_signal = float(
                    data["MACD_SIGNAL"].iloc[-1]
                )

                score = 0

                if sma20 > sma50:
                    score += 1
                else:
                    score -= 1

                if macd > macd_signal:
                    score += 1
                else:
                    score -= 1

                if rsi > 50:
                    score += 1
                else:
                    score -= 1

                if score >= 2:
                    signal = "BUY"
                elif score <= -2:
                    signal = "SELL"
                else:
                    signal = "WAIT"

                st.success("تحلیل با موفقیت انجام شد.")

                st.subheader(
                    f"تحلیل {selected_symbol}"
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "قیمت فعلی",
                    f"{price:.5f}"
                )

                col2.metric(
                    "RSI",
                    f"{rsi:.2f}"
                )

                col3.metric(
                    "MACD",
                    f"{macd:.5f}"
                )

                st.subheader("نتیجه تحلیل")

                if signal == "BUY":
                    st.success("سیگنال: BUY 🟢")

                elif signal == "SELL":
                    st.error("سیگنال: SELL 🔴")

                else:
                    st.warning("سیگنال: WAIT 🟡")

                st.write(
                    f"جفت ارز: {selected_symbol}"
                )

                st.write(
                    f"تایم فریم: {selected_timeframe}"
                )

                st.write(
                    f"زمان تحلیل: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                )

                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=close,
                        name="Price"
                    )
                )

                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=data["SMA20"],
                        name="SMA20"
                    )
                )

                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=data["SMA50"],
                        name="SMA50"
                    )
                )

                fig.update_layout(
                    template="plotly_dark",
                    title=f"{selected_symbol} Market Chart",
                    xaxis_title="Time",
                    yaxis_title="Price"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.info(
                    "این تحلیل آزمایشی است و سیگنال معاملاتی "
                    "تضمین‌شده محسوب نمی‌شود."
                )

        except Exception as e:
            st.error(f"خطا در تحلیل: {e}")

else:
    st.info(
        "ابتدا جفت ارز و تایم فریم را انتخاب کنید، "
        "سپس شروع تحلیل بازار را بزنید."
    )