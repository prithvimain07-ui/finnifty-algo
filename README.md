# 📊 FINNIFTY Algo Trading Dashboard

A **Streamlit-based dashboard** for backtesting an EMA + RSI algorithmic trading strategy on FINNIFTY data. The dashboard calculates position sizing, executes a backtest, and visualizes equity curves and trades.

---

## 📝 Features

- Runs **EMA + RSI-based strategy** for intraday trading.
- Calculates **position size** based on risk percentage and stop loss.
- Supports **long and short positions**.
- Limits the **maximum trades per day**.
- Computes **PnL, win rate, total profit/loss, and max drawdown**.
- Generates **equity curves** and **trade scatter plots**.
- Saves **individual trade logs** and **overall summary** CSV files.

---

## ⚙️ Default Strategy Parameters

| Parameter | Default |
|-----------|---------|
| Capital | 100,000 |
| Risk % per trade | 1% |
| Stop Loss (points) | 50 |
| Take Profit (points) | 75 |
| EMA Fast | 20 |
| EMA Slow | 50 |
| RSI Length | 14 |
| EMA Difference Threshold | 15 |
| Max Trades per Day | 5 |

---

## 🛠 Installation

1. Clone this repository:

```bash
git clone https://github.com/your-username/finnifty-dashboard.git
cd finnifty-dashboard
Install required dependencies:

pip install pandas numpy streamlit plotly

📂 Data Preparation

Place your FINNIFTY CSV files in a folder (default: data).

Filenames should start with FINNIFTY_part (e.g., FINNIFTY_part1.csv).

CSV columns required: date, time, open, high, low, close, volume.

🚀 How to Run
streamlit run finnifty_dashboard.py


Use the sidebar to adjust parameters like risk %, stop loss, take profit, EMA lengths, and RSI length.

Click Run Backtest to execute the strategy on all CSV files in the specified folder.

Results:

Individual trade logs saved in backtest_results/.

Overall summary saved in backtest_results/overall_summary.csv.

Equity curve and trades overview visualized in the dashboard.

📊 Output Visualizations

Equity Curve: Shows portfolio value over time.

Trades Overview: Scatter plot of individual trades' PnL (green for profit, red for loss).

Summary Table: Key metrics including total trades, win rate, net PnL, and max drawdown.

🛡 Notes

Strategy trades only between 9:00 AM – 3:00 PM.

Position sizing ensures risk per trade does not exceed user-defined risk %.

Handles intraday data; ensure timestamps are accurate and consistent.

🔧 Extending the Dashboard

Add more indicators (e.g., MACD, Bollinger Bands).

Integrate live market data for real-time PnL tracking.

Implement additional strategies and compare performance.

Optimize stop loss/take profit rules using parameter sweeps.

📁 Folder Structure
finnifty-dashboard/
│
├─ data/                  # CSV input files
├─ backtest_results/      # Generated trade logs & summaries
├─ finnifty_dashboard.py  # Main Streamlit dashboard
├─ README.md
└─ requirements.txt       # Optional: list of dependencies
