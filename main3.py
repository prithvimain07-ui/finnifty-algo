# Filename: finnifty_dashboard.py
import pandas as pd
import numpy as np
import os
import streamlit as st
import plotly.express as px
from datetime import datetime

# ======================================
# DEFAULT STRATEGY PARAMETERS
# ======================================
DEFAULT_PARAMS = {
    "CAPITAL": 100000,
    "RISK_PERCENT": 1.0,
    "SL_POINTS": 50,
    "TP_POINTS": 75,
    "EMA_FAST": 20,
    "EMA_SLOW": 50,
    "RSI_LEN": 14,
    "EMA_DIFF_THRESHOLD": 15,
    "MAX_TRADES_PER_DAY": 5
}

# ======================================
# CREATE RESULTS FOLDER
# ======================================
RESULTS_FOLDER = "backtest_results"
os.makedirs(RESULTS_FOLDER, exist_ok=True)

# ======================================
# INDICATORS
# ======================================
def ema(series, period):
    return series.ewm(span=period, adjust=False).mean()

def rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# ======================================
# POSITION SIZE
# ======================================
def position_size(capital, entry, stop, risk_percent):
    risk_amount = capital * (risk_percent / 100)
    risk_per_unit = abs(entry - stop)
    return int(risk_amount / risk_per_unit) if risk_per_unit > 0 else 0

# ======================================
# BACKTEST ENGINE
# ======================================
def run_backtest(df, params):
    capital = params['CAPITAL']
    position = None
    trades = []
    trades_today = 0
    last_day = None
    equity_curve = []

    for i in range(1, len(df)):
        row = df.iloc[i]
        dt = row['datetime']
        price = row['close']

        if last_day != dt.date():
            trades_today = 0
            last_day = dt.date()

        if trades_today >= params['MAX_TRADES_PER_DAY']:
            equity_curve.append(capital)
            continue

        if not (dt.hour >= 9 and dt.hour <= 15):
            equity_curve.append(capital)
            continue

        # EXIT
        if position:
            if position['side'] == 'LONG' and (price <= position['sl'] or price >= position['tp']):
                pnl = (price - position['entry']) * position['qty']
                capital += pnl
                trades.append({'datetime': dt, 'side':'LONG','entry':position['entry'],'exit':price,'pnl':pnl})
                position = None
                trades_today += 1
            elif position['side'] == 'SHORT' and (price >= position['sl'] or price <= position['tp']):
                pnl = (position['entry'] - price) * position['qty']
                capital += pnl
                trades.append({'datetime': dt, 'side':'SHORT','entry':position['entry'],'exit':price,'pnl':pnl})
                position = None
                trades_today += 1

        # ENTRY
        if position is None:
            ema_diff = row['emaFast'] - row['emaSlow']

            # LONG
            if ema_diff > params['EMA_DIFF_THRESHOLD'] and price > row['emaSlow'] + 5 and row['rsi'] > 55:
                sl = price - params['SL_POINTS']
                tp = price + params['TP_POINTS']
                qty = position_size(capital, price, sl, params['RISK_PERCENT'])
                if qty > 0:
                    position = {"side":"LONG","entry":price,"sl":sl,"tp":tp,"qty":qty}

            # SHORT
            elif ema_diff < -params['EMA_DIFF_THRESHOLD'] and price < row['emaSlow'] - 5 and row['rsi'] < 45:
                sl = price + params['SL_POINTS']
                tp = price - params['TP_POINTS']
                qty = position_size(capital, price, sl, params['RISK_PERCENT'])
                if qty > 0:
                    position = {"side":"SHORT","entry":price,"sl":sl,"tp":tp,"qty":qty}

        equity_curve.append(capital)

    return capital, trades, equity_curve

# ======================================
# SUMMARY TABLE CALCULATION
# ======================================
def calculate_summary(overall_trades, equity_curve, initial_capital):
    total_trades = len(overall_trades)
    winning_trades = [t for t in overall_trades if t['pnl']>0]
    losing_trades = [t for t in overall_trades if t['pnl']<0]

    total_profit = sum([t['pnl'] for t in winning_trades]) if winning_trades else 0
    total_loss = sum([t['pnl'] for t in losing_trades]) if losing_trades else 0
    net_pnl = total_profit + total_loss
    win_rate = (len(winning_trades)/total_trades*100) if total_trades>0 else 0

    # Max Drawdown
    equity = equity_curve if equity_curve else [initial_capital]
    running_max = np.maximum.accumulate(equity)
    drawdown = running_max - equity
    max_drawdown = max(drawdown)

    final_capital = initial_capital + net_pnl

    summary = {
        "Initial Capital": initial_capital,
        "Total Trades": total_trades,
        "Winning Trades": len(winning_trades),
        "Losing Trades": len(losing_trades),
        "Total Profit": total_profit,
        "Total Loss": total_loss,
        "Net PnL": net_pnl,
        "Win Rate (%)": win_rate,
        "Max Drawdown": max_drawdown,
        "Final Capital": final_capital
    }

    return summary

# ======================================
# STREAMLIT UI
# ======================================
st.set_page_config(page_title="FINNIFTY Algo Dashboard", layout="wide")
st.title("📊 FINNIFTY EMA + RSI Algo Trading Dashboard")

# Sidebar inputs
st.sidebar.header("Settings")
data_folder = st.sidebar.text_input("Data folder path:", value="data")
risk_percent = st.sidebar.slider("Risk % per trade", 0.1, 5.0, DEFAULT_PARAMS['RISK_PERCENT'], 0.1)
sl_points = st.sidebar.slider("Stop Loss (points)", 10, 200, DEFAULT_PARAMS['SL_POINTS'], 5)
tp_points = st.sidebar.slider("Take Profit (points)", 10, 300, DEFAULT_PARAMS['TP_POINTS'], 5)
ema_fast = st.sidebar.slider("EMA Fast", 5, 50, DEFAULT_PARAMS['EMA_FAST'], 1)
ema_slow = st.sidebar.slider("EMA Slow", 10, 100, DEFAULT_PARAMS['EMA_SLOW'], 1)
rsi_len = st.sidebar.slider("RSI Length", 5, 50, DEFAULT_PARAMS['RSI_LEN'], 1)
ema_diff_threshold = st.sidebar.slider("EMA Diff Threshold", 0, 50, DEFAULT_PARAMS['EMA_DIFF_THRESHOLD'], 1)
max_trades_day = st.sidebar.slider("Max Trades per Day", 1, 20, DEFAULT_PARAMS['MAX_TRADES_PER_DAY'], 1)

params = {
    "CAPITAL": DEFAULT_PARAMS['CAPITAL'],
    "RISK_PERCENT": risk_percent,
    "SL_POINTS": sl_points,
    "TP_POINTS": tp_points,
    "EMA_FAST": ema_fast,
    "EMA_SLOW": ema_slow,
    "RSI_LEN": rsi_len,
    "EMA_DIFF_THRESHOLD": ema_diff_threshold,
    "MAX_TRADES_PER_DAY": max_trades_day
}

# Run Backtest Button
if st.button("Run Backtest"):

    overall_trades = []
    equity_overall = []

    files = sorted([f for f in os.listdir(data_folder) if f.startswith("FINNIFTY_part") and f.endswith(".csv")])
    if not files:
        st.error("No CSV files found in folder.")
    else:
        for file in files:
            df = pd.read_csv(os.path.join(data_folder, file))
            df.columns = df.columns.str.strip().str.lower()
            df['date'] = df['date'].astype(str).str.replace('=', '').str.replace('"','').str.strip()
            df['time'] = df['time'].astype(str).str.strip()
            df['datetime'] = pd.to_datetime(df['date'] + ' ' + df['time'], format='%d-%m-%y %H:%M:%S', errors='coerce')
            df = df.dropna(subset=['datetime']).sort_values('datetime').reset_index(drop=True)
            df = df[['datetime','open','high','low','close','volume']]
            df['emaFast'] = ema(df['close'], ema_fast)
            df['emaSlow'] = ema(df['close'], ema_slow)
            df['rsi'] = rsi(df['close'], rsi_len)

            # Run backtest
            final_capital, trades, equity_curve = run_backtest(df, params)
            overall_trades.extend(trades)
            equity_overall.extend(equity_curve)

            # ======= Save trade log for this file =======
            if trades:
                trades_df = pd.DataFrame(trades)
                trades_csv_path = os.path.join(RESULTS_FOLDER, f"{file.split('.csv')[0]}_trades.csv")
                trades_df.to_csv(trades_csv_path, index=False)

        # ======= Summary table =======
        summary = calculate_summary(overall_trades, equity_overall, params['CAPITAL'])
        st.subheader("📋 Strategy Summary")
        st.table(pd.DataFrame([summary]))

        # ======= Save overall summary =======
        summary_csv_path = os.path.join(RESULTS_FOLDER, "overall_summary.csv")
        pd.DataFrame([summary]).to_csv(summary_csv_path, index=False)

        # ======= Equity Curve =======
        st.subheader("💹 Equity Curve")
        eq_df = pd.DataFrame({'equity': equity_overall})
        fig = px.line(eq_df, y='equity', title='Equity Curve')
        st.plotly_chart(fig, use_container_width=True)

        # ======= Trades Scatter =======
        st.subheader("📊 Trades Overview")
        if overall_trades:
            trades_df = pd.DataFrame(overall_trades)
            trades_df['color'] = trades_df['pnl'].apply(lambda x: 'green' if x>0 else 'red')
            fig2 = px.scatter(trades_df, x='datetime', y='pnl', color='color', title='Trades PnL Scatter')
            st.plotly_chart(fig2, use_container_width=True)
