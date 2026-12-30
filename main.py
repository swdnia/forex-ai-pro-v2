import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
from datetime import datetime

from indicators import get_indicators

st.set_page_config(
    page_title="FOREX AI PRO",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 FOREX AI PRO")
st.caption("Market Analysis Dashboard - Twelve Data")

# دریافت کلید API از Secrets
try:
    API_KEY = st.secrets["TWELVE_DATA_API_KEY"]
except Exception:
    API_KEY = ""

if not API_KEY:
    st.error("کلید API در بخش Secrets پیدا نشد.")
    st.stop()

st.sidebar.header("تنظیمات تحلیل")

symbols = {
    "EUR/USD": "EUR/USD",
    "GBP/USD": "GBP/USD",
    "USD/JPY": "USD/JPY",
    "AUD/USD": "AUD/USD",
    "USD/CAD": "USD/CAD",
    "XAU/USD": "XAU/USD"
}

selected_symbol = st.sidebar.selectbox(
    "انتخاب نماد",
    list(symbols.keys())
)

timeframes = {
    "15 دقیقه": "15min",
    "30 دقیقه": "30min",
    "1 ساعت": "1h",
    "1 روز": "1day"
}

selected_timeframe = st.sidebar.selectbox(
    "تایم فریم",
    list(timeframes.keys())
)

if st.sidebar.button("شروع تحلیل بازار"):

    with st.spinner("در حال دریافت اطلاعات بازار..."):

        try:
            response = requests.get(
                "https://api.twelvedata.com/time_series",
                params={
                    "symbol": symbols[selected_symbol],
                    "interval": timeframes[selected_timeframe],
                    "outputsize": 250,
                    "order": "ASC",
                    "apikey": API_KEY
                },
                timeout=30
            )

            result = response.json()

            if "values" not in result:
                st.error(
                    "خطای دریافت اطلاعات: "
                    + result.get("message", "پاسخ نامعتبر از API")
                )
                st.stop()

            data = pd.DataFrame(result["values"])

            data["datetime"] = pd.to_datetime(data["datetime"])

            data = data.set_index("datetime")

            for column in ["open", "high", "low", "close"]:
                data[column] = pd.to_numeric(data[column])

            data = data.rename(columns={
                "open": "Open",
                "high": "High",
                "low": "Low",
                "close": "Close"
            })

            data = data.sort_index()

            if len(data) < 200:
                st.warning(
                    "تعداد داده‌ها برای محاسبه همه اندیکاتورها کافی نیست."
                )
                st.stop()

            data = get_indicators(data)

            last = data.iloc[-1]

            price = float(last["Close"])
            rsi = float(last["RSI"])
            macd = float(last["MACD"])

            st.success("اطلاعات با موفقیت دریافت شد.")

            st.subheader(f"تحلیل {selected_symbol}")

            col1, col2, col3 = st.columns(3)

            col1.metric("آخرین قیمت", f"{price:.5f}")
            col2.metric("RSI", f"{rsi:.2f}")
            col3.metric("MACD", f"{macd:.5f}")

            st.subheader("وضعیت اندیکاتورها")

            if last["EMA20"] > last["EMA50"]:
                st.success("EMA20 بالاتر از EMA50 است.")
            else:
                st.warning("EMA20 پایین‌تر از EMA50 است.")

            if last["MACD"] > last["MACD_SIGNAL"]:
                st.info("MACD بالاتر از خط سیگنال قرار دارد.")
            else:
                st.info("MACD پایین‌تر از خط سیگنال قرار دارد.")

            if rsi >= 70:
                st.warning("RSI در محدوده بالای 70 است.")
            elif rsi <= 30:
                st.warning("RSI در محدوده پایین 30 است.")
            else:
                st.info("RSI در محدوده میانی قرار دارد.")

            st.subheader("نمودار قیمت و میانگین‌ها")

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
                title=selected_symbol,
                xaxis_title="Time",
                yaxis_title="Price"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.write(
                "آخرین زمان ثبت‌شده در داده‌ها:",
                data.index[-1]
            )

            st.caption(
                "این اطلاعات ممکن است با تأخیر ارائه شوند. "
                "تحلیل صرفاً آموزشی است و پیش‌بینی قطعی بازار نیست."
            )

        except Exception as e:
            st.error(f"خطا: {e}")

else:
    st.info(
        "نماد و تایم‌فریم را انتخاب کن و شروع تحلیل بازار را بزن."
    )