import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import random
import time
from datetime import datetime, timedelta

# Настройка для мобилок
st.set_page_config(page_title="CryptoSim Mobile", layout="centered")

# --- ИНИЦИАЛИЗАЦИЯ (ДАННЫЕ) ---
if 'balance' not in st.session_state:
    st.session_state.balance = 15000.0
    st.session_state.portfolio = 0.0
    st.session_state.price = 64500.0
    st.session_state.history = [[64500, 64550, 64450, 64500] for _ in range(20)]
    st.session_state.logs = []
    st.session_state.last_claim = None

# --- ДВИЖОК ЦЕНЫ ---
last_close = st.session_state.history[-1][3]
new_open = last_close
new_close = new_open * (1 + random.uniform(-0.002, 0.002))
new_high = max(new_open, new_close) + random.uniform(0, 30)
new_low = min(new_open, new_close) - random.uniform(0, 30)

st.session_state.price = new_close
st.session_state.history.append([new_open, new_high, new_low, new_close])
if len(st.session_state.history) > 30: st.session_state.history.pop(0)

# --- ВЕРХНЯЯ ПАНЕЛЬ ---
st.markdown(f"<h1 style='text-align: center; color: #00ff41;'>💰 ${st.session_state.balance:,.2f}</h1>", unsafe_allow_html=True)

# --- ВКЛАДКИ (МЕНЮ) ---
tab1, tab2, tab3 = st.tabs(["📈 ГРАФИК", "📝 ЛОГ", "🎁 МАГАЗИН"])

# --- ВКЛАДКА 1: ГРАФИК И ТОРГОВЛЯ ---
with tab1:
    # График
    df = pd.DataFrame(st.session_state.history, columns=['Open', 'High', 'Low', 'Close'])
    fig = go.Figure(data=[go.Candlestick(
        open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
        increasing_line_color='#00ff41', decreasing_line_color='#ff3131'
    )])
    fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False, height=300, margin=dict(l=0,r=0,t=0,b=0))
    st.plotly_chart(fig, width='stretch')

    st.write(f"💼 В портфеле: **{st.session_state.portfolio:.5f} BTC**")
    
    amount = st.number_input("Сумма ($)", min_value=0.0, step=500.0, value=1000.0)
    col_buy, col_sell = st.columns(2)

    if col_buy.button("КУПИТЬ", width='stretch', type="primary"):
        if st.session_state.balance >= amount:
            st.session_state.balance -= amount
            qty = amount / st.session_state.price
            st.session_state.portfolio += qty
            st.session_state.logs.insert(0, f"{datetime.now().strftime('%H:%M')} | КУПИЛ | {qty:.4f} BTC")
            st.rerun()

    if col_sell.button("ПРОДАТЬ ВСЁ", width='stretch'):
        if st.session_state.portfolio > 0:
            val = st.session_state.portfolio * st.session_state.price
            st.session_state.balance += val
            st.session_state.logs.insert(0, f"{datetime.now().strftime('%H:%M')} | ПРОДАЛ | ${val:,.2f}")
            st.session_state.portfolio = 0.0
            st.rerun()

# --- ВКЛАДКА 2: ЛОГ СДЕЛOK ---
with tab2:
    st.subheader("История операций")
    if not st.session_state.logs:
        st.write("Сделок пока нет")
    for log in st.session_state.logs:
        st.text(log)

# --- ВКЛАДКА 3: МАГАЗИН ---
with tab3:
    st.subheader("Бесплатные монеты")
    now = datetime.now()
    
    can_claim = False
    if st.session_state.last_claim is None:
        can_claim = True
    else:
        wait_time = st.session_state.last_claim + timedelta(days=1)
        if now >= wait_time:
            can_claim = True
        else:
            diff = wait_time - now
            st.info(f"Награда будет доступна через {str(diff).split('.')[0]}")

    if st.button("ЗАБРАТЬ $15,000", disabled=not can_claim, width='stretch'):
        st.session_state.balance += 15000
        st.session_state.last_claim = now
        st.session_state.logs.insert(0, f"{datetime.now().strftime('%H:%M')} | БОНУС | +$15,000")
        st.success("Деньги начислены!")
        st.rerun()

# Авто-обновление цены
time.sleep(3)
st.rerun()
