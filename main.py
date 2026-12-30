import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go

from indicators import get_indicators
from backtest import run_backtest

st.set_page_config(
    page_title="FOREX AI PRO",
    page_icon="📈",
    layout="wide"
)

st.title("🚀 FOREX AI PRO")
st.caption("Multi-Timeframe Analysis & Backtesting")

try:
    API_KEY = st.secrets["TWELVE_DATA_API_KEY"]
except Exception:
    st.error("API Key پیدا نشد.")
    st.stop()

symbols = {
    "EUR/USD": "EUR/USD",
    "GBP/USD": "GBP/USD",
    "USD/JPY": "USD/JPY",
    "AUD/USD": "AUD/USD",
    "USD/CAD": "USD/CAD",
    "XAU/USD": "XAU/USD"
}

timeframes = {
    "۱۵ دقیقه": "15min",
    "۱ ساعت": "1h",
    "روزانه": "1day"
}

selected_symbol = st.sidebar.selectbox(
    "انتخاب نماد",
    list(symbols.keys())
)


def get_market_data(symbol, interval):

    response = requests.get(
        "https://api.twelvedata.com/time_series",
        params={
            "symbol": symbol,
            "interval": interval,
            "outputsize": 500,
            "order": "ASC",
            "apikey": API_KEY
        },
        timeout=30
    )

    result = response.json()

    if "values" not in result:
        raise ValueError(
            result.get("message", "خطا در دریافت اطلاعات")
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

    return get_indicators(data)


def market_status(data):

    last = data.iloc[-1]

    if (
        last["Close"] > last["EMA200"]
        and last["EMA20"] > last["EMA50"]
    ):
        return "صعودی"

    if (
        last["Close"] < last["EMA200"]
        and last["EMA20"] < last["EMA50"]
    ):
        return "نزولی"

    return "نامشخص"


if st.button("شروع تحلیل و بک‌تست"):

    try:

        all_data = {}

        with st.spinner("دریافت اطلاعات بازار..."):

            for name, interval in timeframes.items():

                data = get_market_data(
                    symbols[selected_symbol],
                    interval
                )

                all_data[name] = data

        st.success("اطلاعات بازار دریافت شد.")

        st.subheader("تحلیل سه تایم‌فریم")

        report = []

        for name, data in all_data.items():

            last = data.iloc[-1]

            report.append({
                "تایم‌فریم": name,
                "قیمت": round(float(last["Close"]), 5),
                "RSI": round(float(last["RSI"]), 2),
                "MACD": round(float(last["MACD"]), 6),
                "روند": market_status(data),
                "آخرین کندل": str(data.index[-1])
            })

        st.dataframe(
            pd.DataFrame(report),
            use_container_width=True,
            hide_index=True
        )

        tabs = st.tabs(list(timeframes.keys()))

        for tab, (name, data) in zip(tabs, all_data.items()):

            with tab:

                fig = go.Figure()

                for column in [
                    "Close",
                    "EMA20",
                    "EMA50",
                    "EMA200"
                ]:

                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=data[column],
                        name=column
                    ))

                fig.update_layout(
                    template="plotly_dark",
                    title=f"{selected_symbol} - {name}"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        st.divider()

        st.header("📊 بک‌تست تاریخی")

        selected_backtest = st.selectbox(
            "تایم‌فریم بک‌تست",
            list(timeframes.keys())
        )

        initial_balance = st.number_input(
            "موجودی فرضی اولیه",
            min_value=100,
            value=10000,
            step=100
        )

        if st.button("اجرای بک‌تست"):

            result = run_backtest(
                all_data[selected_backtest],
                initial_balance
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "موجودی نهایی فرضی",
                result["final_balance"]
            )

            c2.metric(
                "بازده تاریخی",
                f'{result["total_return"]}%'
            )

            c3.metric(
                "حداکثر افت سرمایه",
                f'{result["max_drawdown"]}%'
            )

            c4.metric(
                "نرخ کندل‌های مثبت",
                f'{result["win_rate"]}%'
            )

            history = result["history"]

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=history.index,
                y=history["Equity"],
                name="Equity"
            ))

            fig.update_layout(
                template="plotly_dark",
                title="Historical Backtest"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.warning(
                "نتایج تاریخی فرضی هستند و کارمزد، اسپرد و لغزش قیمت "
                "را در نظر نمی‌گیرند. تضمینی برای عملکرد آینده نیستند."
            )

    except Exception as e:

        st.error(f"خطا: {e}")

else:

    st.info("برای شروع، دکمه تحلیل را بزن.")