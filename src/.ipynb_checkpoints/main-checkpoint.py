import yfinance as yf
import pandas as pd
import numpy as np

# ══════════════════════════════════════════════════════════
#  计算年化夏普比率（已还原分红 & 拆股）— SPY / NVDA / NOK
# ══════════════════════════════════════════════════════════

# ── 1. 参数设置 ────────────────────────────────────────────
TICKERS        = ['SPY', 'NVDA', 'NOK']
PERIOD         = '5y'
RISK_FREE_RATE = 0.05   # 年化无风险利率（当前约 5%）
TRADING_DAYS   = 252

# ── 2. 逐只下载，获取复权价 + 分红 + 拆股明细 ─────────────
all_prices    = {}
all_dividends = {}
all_splits    = {}

for ticker in TICKERS:
    tk = yf.Ticker(ticker)

    # ── 2-1. 复权收盘价
    #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
    #   back_adjust=False → 以最新价格为基准向前调整（默认）
    hist = tk.history(period=PERIOD, auto_adjust=True, back_adjust=False)
    all_prices[ticker] = hist['Close']

    # ── 2-2. 分红记录
    div = tk.dividends
    if not div.empty:
        div.index = div.index.tz_localize(None) if div.index.tzinfo else div.index
        all_dividends[ticker] = div

    # ── 2-3. 拆股记录
    spl = tk.splits
    if not spl.empty:
        spl.index = spl.index.tz_localize(None) if spl.index.tzinfo else spl.index
        all_splits[ticker] = spl

# ── 3. 合并价格，对齐时间轴 ───────────────────────────────
prices = pd.DataFrame(all_prices)
prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
prices.dropna(how='all', inplace=True)
prices.ffill(inplace=True)   # 少量缺失日用前值填充

print("=" * 60)
print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
print(f"数据行数：{len(prices)} 个交易日")

# ── 4. 打印分红 & 拆股明细 ────────────────────────────────
print("\n【分红记录（近 5 条）】")
for ticker, div in all_dividends.items():
    print(f"  {ticker}: 共 {len(div)} 次分红，最近 5 次 ↓")
    print(div.tail(5).to_string())
    print()

print("【拆股记录】")
for ticker, spl in all_splits.items():
    print(f"  {ticker}: 共 {len(spl)} 次拆股 ↓")
    print(spl.to_string())
    print()

# ── 5. 计算对数收益率 ─────────────────────────────────────
#   使用 auto_adjust=True 的复权价，收益率已天然包含分红再投资效果
log_returns = np.log(prices / prices.shift(1)).dropna()

# ── 6. 计算年化夏普比率 ───────────────────────────────────
daily_rf   = RISK_FREE_RATE / TRADING_DAYS
excess     = log_returns - daily_rf

ann_mean   = log_returns.mean() * TRADING_DAYS
ann_vol    = log_returns.std()  * np.sqrt(TRADING_DAYS)
ann_sharpe = (excess.mean() / excess.std()) * np.sqrt(TRADING_DAYS)

# ── 7. 汇总输出 ───────────────────────────────────────────
result = pd.DataFrame({
    '年化平均收益率': ann_mean.map('{:.2%}'.format),
    '年化波动率':     ann_vol.map('{:.2%}'.format),
    '年化夏普比率':   ann_sharpe.round(4),
})

print("=" * 60)
print("【年化夏普比率汇总（已还原分红 & 拆股）】")
print(result.to_string())
print("=" * 60)
print(f"注：无风险利率（年化）= {RISK_FREE_RATE:.2%}，使用对数收益率")
print("    价格来源：yfinance auto_adjust=True 前复权价")
        