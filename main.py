import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from indicators import get_indicators

st.set_page_config(
    page_title="FOREX AI PRO",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 FOREX AI PRO")
st.caption("Multi-Timeframe Market Analysis")

try:
    API_KEY = st.secrets["TWELVE_DATA_API_KEY"]
except Exception:
    st.error("API Key پیدا نشد. بخش Secrets را بررسی کن.")
    st.stop()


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
    "۱۵ دقیقه": "15min",
    "۱ ساعت": "1h",
    "روزانه": "1day"
}


def get_market_data(symbol, interval):

    response = requests.get(
        "https://api.twelvedata.com/time_series",
        params={
            "symbol": symbol,
            "interval": interval,
            "outputsize": 250,
            "order": "ASC",
            "apikey": API_KEY
        },
        timeout=30
    )

    result = response.json()

    if "values" not in result:
        raise ValueError(
            result.get("message", "دریافت اطلاعات ناموفق بود")
        )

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
        raise ValueError("داده کافی برای تحلیل وجود ندارد.")

    return get_indicators(data)


def market_status(data):

    last = data.iloc[-1]

    close = last["Close"]
    ema20 = last["EMA20"]
    ema50 = last["EMA50"]
    ema200 = last["EMA200"]

    if close > ema200 and ema20 > ema50:
        return "روند صعودی"

    elif close < ema200 and ema20 < ema50:
        return "روند نزولی"

    return "روند نامشخص"


if st.button("شروع تحلیل سه تایم‌فریم"):

    all_data = {}

    with st.spinner("در حال تحلیل سه تایم‌فریم..."):

        try:

            for timeframe_name, interval in timeframes.items():

                data = get_market_data(
                    symbols[selected_symbol],
                    interval
                )

                all_data[timeframe_name] = data

            st.success("هر سه تایم‌فریم دریافت شدند.")

            st.subheader(f"تحلیل {selected_symbol}")

            results = []

            for name, data in all_data.items():

                last = data.iloc[-1]

                results.append({
                    "تایم‌فریم": name,
                    "آخرین قیمت": round(float(last["Close"]), 5),
                    "RSI": round(float(last["RSI"]), 2),
                    "MACD": round(float(last["MACD"]), 6),
                    "وضعیت روند": market_status(data),
                    "زمان آخرین کندل": str(data.index[-1])
                })

            report = pd.DataFrame(results)

            st.dataframe(
                report,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("نمودارهای تایم‌فریم‌ها")

            tabs = st.tabs(list(timeframes.keys()))

            for tab, (name, data) in zip(tabs, all_data.items()):

                with tab:

                    last = data.iloc[-1]

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "قیمت",
                        f'{last["Close"]:.5f}'
                    )

                    col2.metric(
                        "RSI",
                        f'{last["RSI"]:.2f}'
                    )

                    col3.metric(
                        "وضعیت روند",
                        market_status(data)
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
                        title=f"{selected_symbol} - {name}",
                        xaxis_title="Time",
                        yaxis_title="Price"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

            st.info(
                "این داشبورد برای تحلیل آموزشی و آزمایشی است. "
                "داده‌ها ممکن است تأخیر داشته باشند و "
                "نتایج تضمین‌کننده جهت آینده بازار نیستند."
            )

        except Exception as e:

            st.error(f"خطا در تحلیل: {e}")

else:

    st.info(
        "نماد را انتخاب کن و روی شروع تحلیل سه تایم‌فریم بزن."
    )