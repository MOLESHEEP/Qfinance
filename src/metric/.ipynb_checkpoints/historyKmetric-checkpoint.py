class historyKmetric:
    def __init__(self):
        pass
        
    def getSharpRatio(prices, risk_free_rate = 0.05, trading_days = 252):
        if not prices:
            print("无数据，请重试")
            return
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
            'yeild_rate': ann_mean.map('{:.2%}'.format),
            'fluctuation':     ann_vol.map('{:.2%}'.format),
            'sharp_ratio':   ann_sharpe.round(4),
        })
        return result

          