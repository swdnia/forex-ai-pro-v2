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
st.caption("AI Market Analysis & Historical Backtesting")


if "all_data" not in st.session_state:
    st.session_state.all_data = None


try:
    API_KEY = st.secrets["TWELVE_DATA_API_KEY"]
except Exception:
    st.error("API Key پیدا نشد.")
    st.stop()


# جفت ارزها

symbols = {
    "EUR/USD": "EUR/USD",
    "GBP/USD": "GBP/USD",
    "USD/JPY": "USD/JPY",
    "AUD/USD": "AUD/USD",
    "USD/CAD": "USD/CAD",
    "XAU/USD": "XAU/USD"
}


# تایم فریم ها

timeframes = {
    "۱۵ دقیقه": "15min",
    "۳۰ دقیقه": "30min",
    "۱ ساعت": "1h"
}


selected_symbol = st.sidebar.selectbox(
    "انتخاب جفت ارز",
    list(symbols.keys())
)


# دریافت اطلاعات بازار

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
            result.get(
                "message",
                "خطا در دریافت اطلاعات بازار"
            )
        )

    data = pd.DataFrame(result["values"])

    data["datetime"] = pd.to_datetime(data["datetime"])

    data = data.set_index("datetime")

    for column in ["open", "high", "low", "close"]:

        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    data = data.rename(columns={
        "open": "Open",
        "high": "High",
        "low": "Low",
        "close": "Close"
    })

    data = data.sort_index()

    data = data.dropna()

    if len(data) < 200:
        raise ValueError(
            "اطلاعات کافی برای تحلیل EMA200 وجود ندارد."
        )

    return get_indicators(data)


# تشخیص روند بازار

def market_status(data):

    last = data.iloc[-1]

    if (
        last["Close"] > last["EMA200"]
        and last["EMA20"] > last["EMA50"]
    ):
        return "صعودی"

    elif (
        last["Close"] < last["EMA200"]
        and last["EMA20"] < last["EMA50"]
    ):
        return "نزولی"

    return "نامشخص"


# دریافت اطلاعات

if st.button("🚀 شروع تحلیل بازار", use_container_width=True):

    try:

        all_data = {}

        with st.spinner("در حال دریافت اطلاعات بازار..."):

            for name, interval in timeframes.items():

                data = get_market_data(
                    symbols[selected_symbol],
                    interval
                )

                all_data[name] = data

        st.session_state.all_data = all_data

        st.session_state.selected_symbol = selected_symbol

        st.success("اطلاعات بازار دریافت شد.")

    except Exception as e:

        st.error(f"خطا: {e}")


# نمایش تحلیل

if st.session_state.all_data is not None:

    all_data = st.session_state.all_data

    current_symbol = st.session_state.selected_symbol

    st.header("📊 تحلیل چند تایم فریم")

    report = []

    for name, data in all_data.items():

        last = data.iloc[-1]

        report.append({

            "تایم فریم": name,

            "قیمت": round(
                float(last["Close"]), 5
            ),

            "RSI": round(
                float(last["RSI"]), 2
            ),

            "MACD": round(
                float(last["MACD"]), 6
            ),

            "روند": market_status(data),

            "آخرین کندل": str(data.index[-1])

        })

    st.dataframe(
        pd.DataFrame(report),
        use_container_width=True,
        hide_index=True
    )


    # نمودارها

    st.subheader("📈 نمودار تکنیکال")

    tabs = st.tabs(list(timeframes.keys()))

    for tab, (name, data) in zip(
        tabs,
        all_data.items()
    ):

        with tab:

            fig = go.Figure()

            for column in [
                "Close",
                "EMA20",
                "EMA50",
                "EMA200"
            ]:

                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=data[column],
                        name=column
                    )
                )

            fig.update_layout(
                template="plotly_dark",
                title=f"{current_symbol} - {name}",
                xaxis_title="Time",
                yaxis_title="Price"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


    # بک تست

    st.divider()

    st.header("💰 بک تست حساب ۱۰۰۰ دلاری")

    selected_backtest = st.selectbox(
        "انتخاب تایم فریم بک تست",
        list(all_data.keys())
    )

    initial_balance = st.number_input(
        "سرمایه اولیه (دلار)",
        min_value=100,
        value=1000,
        step=100
    )


    if st.button(
        "اجرای بک تست",
        use_container_width=True
    ):

        try:

            result = run_backtest(
                all_data[selected_backtest],
                initial_balance
            )

            st.subheader("نتایج بک تست")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "سرمایه اولیه",
                f'${result["Initial Balance"]:,.2f}'
            )

            c2.metric(
                "سرمایه نهایی",
                f'${result["Final Balance"]:,.2f}'
            )

            c3.metric(
                "سود / زیان",
                f'${result["Profit"]:,.2f}',
                f'{result["Profit Percent"]}%'
            )

            c4.metric(
                "نرخ معاملات موفق",
                f'{result["Win Rate"]}%'
            )

            st.metric(
                "تعداد معاملات انجام شده",
                result["Trades"]
            )

            st.warning(
                "این نتایج شبیه سازی تاریخی هستند. "
                "اسپرد، کمیسیون و لغزش قیمت محاسبه نشده‌اند. "
                "نتایج گذشته تضمین کننده سود آینده نیستند."
            )

        except Exception as e:

            st.error(f"خطا در بک تست: {e}")


else:

    st.info(
        "برای شروع تحلیل، جفت ارز را انتخاب کن "
        "و دکمه شروع تحلیل بازار را بزن."
    )