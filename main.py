import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

from indicators import get_indicators
from strategy import analyze_market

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
    "15 دقیقه": ("1mo", "15m"),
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

    with st.spinner("در حال دریافت و تحلیل اطلاعات بازار..."):

        try:
            data = yf.download(
                symbol,
                period=period,
                interval=interval,
                progress=False,
                auto_adjust=False
            )

            if data.empty:
                st.error("اطلاعات بازار دریافت نشد.")

            else:

                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(0)

                data = data.loc[:, ~data.columns.duplicated()]
                data = data.dropna(subset=["Close"])

                if len(data) < 50:
                    st.warning("تعداد داده‌های دریافتی برای تحلیل کافی نیست.")

                else:

                    data = get_indicators(data)

                    result = analyze_market(data)

                    price = float(data["Close"].iloc[-1])
                    rsi = float(data["RSI"].iloc[-1])
                    macd = float(data["MACD"].iloc[-1])

                    st.success("تحلیل انجام شد.")

                    st.subheader(f"تحلیل {selected_symbol}")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("آخرین قیمت دریافتی", f"{price:.5f}")
                    col2.metric("RSI", f"{rsi:.2f}")
                    col3.metric("MACD", f"{macd:.5f}")

                    st.subheader("نتیجه تحلیل")

                    signal = result["signal"]

                    if signal == "BUY":
                        st.success("سیگنال احتمالی: BUY 🟢")

                    elif signal == "SELL":
                        st.error("سیگنال احتمالی: SELL 🔴")

                    else:
                        st.warning("سیگنال: WAIT 🟡")

                    st.metric(
                        "امتیاز توافق اندیکاتورها",
                        f'{result["confidence"]}%'
                    )

                    st.write("دلیل تحلیل:", result["reason"])

                    st.write("جفت ارز:", selected_symbol)
                    st.write("تایم فریم:", selected_timeframe)

                    st.write(
                        "زمان دریافت اطلاعات:",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    )

                    fig = go.Figure()

                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=data["Close"],
                        name="Price"
                    ))

                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=data["EMA20"],
                        name="EMA20"
                    ))

                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=data["EMA50"],
                        name="EMA50"
                    ))

                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=data["EMA200"],
                        name="EMA200"
                    ))

                    fig.update_layout(
                        template="plotly_dark",
                        title=f"{selected_symbol} Market Analysis",
                        xaxis_title="Time",
                        yaxis_title="Price"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.info(
                        "داده‌های Yahoo Finance ممکن است با تأخیر باشند. "
                        "این تحلیل آموزشی و آزمایشی است و تضمین‌کننده "
                        "درستی پیش‌بینی بازار نیست."
                    )

        except Exception as e:
            st.error(f"خطا در تحلیل: {e}")

else:
    st.info(
        "ابتدا جفت ارز و تایم فریم را انتخاب کنید، "
        "سپس شروع تحلیل بازار را بزنید."
    )