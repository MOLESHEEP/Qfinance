# ══════════════════════════════════════════════════════════════════════
#  专业回测引擎  v1.0
#  依赖：numpy / pandas / matplotlib（已在前序 cell import yf/pd/np）
# ══════════════════════════════════════════════════════════════════════
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from dataclasses import dataclass, field
from typing import Optional
# ─────────────────────────────────────────────
#  数据结构
# ─────────────────────────────────────────────
@dataclass
class BacktestResult:
    nav:       pd.Series            # 净值序列（初始=1）
    returns:   pd.Series            # 每日策略净收益率
    positions: pd.DataFrame         # 每日目标权重
    trades:    pd.DataFrame         # 换仓记录
    metrics:   dict = field(default_factory=dict)

class backTesting_ver_1:
    def __init__(self):
        return
    # ─────────────────────────────────────────────
    #  核心回测函数
    # ─────────────────────────────────────────────
    def backtest(
        prices:         pd.DataFrame,
        signals:        pd.DataFrame,
        init_capital:   float = 100_000.0,
        commission:     float = 0.001,    # 单边手续费率（0.1%）
        slippage:       float = 0.0005,   # 单边滑点率（0.05%）
        weight_mode:    str   = 'equal',  # 'equal' | 'signal_prop'
        allow_short:    bool  = True,
        risk_free_rate: float = 0.05,
        trading_days:   int   = 252,
    ) -> BacktestResult:
        """
        向量化回测引擎（无前视偏差）
    
        Parameters
        ----------
        prices       : 复权收盘价 DataFrame
        signals      : 信号 DataFrame，值域 {-1,0,1}，已 shift(1)
        weight_mode  : 'equal' 等权  |  'signal_prop' 按信号比例
        allow_short  : False 时将 -1 置 0（纯多头模式）
        """
        common_idx = prices.index.intersection(signals.index)
        px  = prices.loc[common_idx].copy()
        sig = signals.loc[common_idx].copy()
    
        if not allow_short:
            sig = sig.clip(lower=0)
    
        def _calc_weights(row: pd.Series) -> pd.Series:
            if weight_mode == 'equal':
                w = pd.Series(0.0, index=row.index)
                long_mask, short_mask = row > 0, row < 0
                n_long, n_short = long_mask.sum(), short_mask.sum()
                if n_long:  w[long_mask]  =  1.0 / n_long
                if n_short: w[short_mask] = -1.0 / n_short
                return w
            else:
                total = row.abs().sum()
                return row / total if total > 0 else row * 0
    
        weights  = sig.apply(_calc_weights, axis=1)
        log_ret  = np.log(px / px.shift(1)).fillna(0)
    
        # 策略毛收益 = 持仓权重（昨日） × 今日对数收益
        gross_ret    = (weights.shift(1).fillna(0) * log_ret).sum(axis=1)
    
        # 交易成本 = 换手率 × (手续费 + 滑点)
        turnover     = weights.diff().abs().sum(axis=1).fillna(0)
        cost_per_day = turnover * (commission + slippage)
        net_ret      = gross_ret - cost_per_day
    
        # 净值
        nav = (1 + net_ret).cumprod()
        nav.iloc[0] = 1.0
    
        # 换仓记录
        weight_diff = weights.diff().fillna(weights)
        trade_rows  = []
        for date, row in weight_diff.iterrows():
            for ticker, dw in row.items():
                if abs(dw) > 1e-6:
                    trade_rows.append({
                        'date':      date,
                        'ticker':    ticker,
                        'direction': 'BUY' if dw > 0 else 'SELL',
                        'delta_w':   round(dw, 6),
                        'cost':      round(abs(dw) * (commission + slippage) * init_capital, 2),
                    })
        trades = pd.DataFrame(trade_rows)
    
        result = BacktestResult(
            nav=nav, returns=net_ret, positions=weights, trades=trades
        )
        result.metrics = calc_metrics(net_ret, nav, risk_free_rate, trading_days)
        return result
    
    
    # ─────────────────────────────────────────────
    #  性能指标
    # ─────────────────────────────────────────────
    def calc_metrics(
        returns:        pd.Series,
        nav:            pd.Series,
        risk_free_rate: float = 0.05,
        trading_days:   int   = 252,
    ) -> dict:
        """
        计算完整量化绩效指标。
    
        返回键：total_return / ann_return / ann_vol / sharpe / sortino /
                calmar / max_drawdown / max_dd_duration / win_rate /
                profit_factor / skewness / kurtosis / var_95 / cvar_95
        """
        daily_rf = risk_free_rate / trading_days
        excess   = returns - daily_rf
    
        ann_return = returns.mean() * trading_days
        ann_vol    = returns.std()  * np.sqrt(trading_days)
        sharpe     = (excess.mean() / excess.std()) * np.sqrt(trading_days) if excess.std() > 0 else float('nan')
    
        downside      = returns[returns < daily_rf] - daily_rf
        sortino_denom = downside.std() * np.sqrt(trading_days) if len(downside) > 1 else float('nan')
        sortino       = (excess.mean() * trading_days) / sortino_denom if sortino_denom and sortino_denom > 0 else float('nan')
    
        rolling_max = nav.cummax()
        drawdown    = (nav - rolling_max) / rolling_max
        max_dd      = drawdown.min()
    
        in_dd = drawdown < 0
        dd_dur, cur = 0, 0
        for v in in_dd:
            cur = cur + 1 if v else 0
            dd_dur = max(dd_dur, cur)
    
        calmar = -ann_return / max_dd if max_dd < 0 else float('nan')
    
        wins, losses = returns[returns > 0], returns[returns < 0]
        win_rate      = len(wins) / len(returns) if len(returns) > 0 else float('nan')
        profit_factor = wins.sum() / abs(losses.sum()) if losses.sum() != 0 else float('nan')
    
        var_95  = float(np.percentile(returns, 5))
        cvar_95 = float(returns[returns <= var_95].mean())
    
        import math
        def _fmt(v, fmt='f4'):
            if isinstance(v, float) and math.isnan(v): return 'N/A'
            return v
    
        return {
            'total_return':    f'{nav.iloc[-1]-1:.2%}',
            'ann_return':      f'{ann_return:.2%}',
            'ann_vol':         f'{ann_vol:.2%}',
            'sharpe':          _fmt(round(sharpe,  4)),
            'sortino':         _fmt(round(sortino, 4)),
            'calmar':          _fmt(round(calmar,  4)),
            'max_drawdown':    f'{max_dd:.2%}',
            'max_dd_duration': f'{dd_dur} days',
            'win_rate':        f'{win_rate:.2%}',
            'profit_factor':   _fmt(round(profit_factor, 4)),
            'skewness':        round(float(returns.skew()), 4),
            'kurtosis':        round(float(returns.kurtosis()), 4),
            'var_95':          f'{var_95:.4%}',
            'cvar_95':         f'{cvar_95:.4%}',
            'n_days':          len(returns),
            'n_trade_days':    int((returns != 0).sum()),
        }
    
    
    # ─────────────────────────────────────────────
    #  可视化
    # ─────────────────────────────────────────────
    def plot_backtest(
        result:    BacktestResult,
        benchmark: Optional[pd.Series] = None,
        title:     str   = 'Backtest Report',
        figsize:   tuple = (14, 9),
    ) -> None:
        """
        四格回测报告图
          左上：净值曲线 + benchmark
          左下：回撤曲线
          右上：月度收益热力图
          右下：日收益分布直方图
        """
        fig = plt.figure(figsize=figsize, constrained_layout=True)
        gs  = gridspec.GridSpec(2, 2, figure=fig, height_ratios=[2, 1])
        ax_nav  = fig.add_subplot(gs[0, 0])
        ax_dd   = fig.add_subplot(gs[1, 0], sharex=ax_nav)
        ax_heat = fig.add_subplot(gs[0, 1])
        ax_hist = fig.add_subplot(gs[1, 1])
        fig.suptitle(title, fontsize=14, fontweight='bold')
    
        nav, ret = result.nav, result.returns
    
        # 净值曲线
        ax_nav.plot(nav.index, nav.values, color='steelblue', lw=1.5, label='Strategy')
        if benchmark is not None:
            bm_nav = (1 + benchmark.reindex(nav.index).fillna(0)).cumprod()
            ax_nav.plot(bm_nav.index, bm_nav.values, color='gray', lw=1, ls='--', label='Benchmark')
        ax_nav.axhline(1.0, color='black', lw=0.5, ls=':')
        ax_nav.set_ylabel('NAV')
        ax_nav.legend(fontsize=9)
        ax_nav.grid(True, alpha=0.3)
        m = result.metrics
        info = (f"Total: {m['total_return']}  Ann: {m['ann_return']}\n"
                f"Sharpe: {m['sharpe']}  Sortino: {m['sortino']}\n"
                f"MaxDD: {m['max_drawdown']}  Calmar: {m['calmar']}")
        ax_nav.text(0.02, 0.05, info, transform=ax_nav.transAxes, fontsize=8, va='bottom',
                    bbox=dict(boxstyle='round,pad=0.3', fc='lightyellow', alpha=0.8))
    
        # 回撤
        dd = (nav - nav.cummax()) / nav.cummax() * 100
        ax_dd.fill_between(dd.index, dd.values, 0, color='tomato', alpha=0.5)
        ax_dd.set_ylabel('Drawdown (%)')
        ax_dd.grid(True, alpha=0.3)
    
        # 月度热力图
        monthly = (1 + ret).resample('ME').prod() - 1
        mdf = monthly.to_frame('r')
        mdf['year'], mdf['month'] = mdf.index.year, mdf.index.month
        pivot = mdf.pivot(index='year', columns='month', values='r')
        month_labels = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
        pivot.columns = [month_labels[c-1] for c in pivot.columns]
        im = ax_heat.imshow(pivot.values, cmap='RdYlGn', aspect='auto', vmin=-0.15, vmax=0.15)
        ax_heat.set_xticks(range(len(pivot.columns)))
        ax_heat.set_xticklabels(pivot.columns, fontsize=7)
        ax_heat.set_yticks(range(len(pivot.index)))
        ax_heat.set_yticklabels(pivot.index, fontsize=7)
        ax_heat.set_title('Monthly Returns', fontsize=10)
        for i in range(len(pivot.index)):
            for j in range(len(pivot.columns)):
                v = pivot.values[i, j]
                if not np.isnan(v):
                    ax_heat.text(j, i, f'{v:.1%}', ha='center', va='center', fontsize=6)
        fig.colorbar(im, ax=ax_heat, fraction=0.03)
    
        # 收益分布
        ax_hist.hist(ret.values * 100, bins=50, color='steelblue', edgecolor='white', alpha=0.8)
        ax_hist.axvline(0, color='black', lw=0.8)
        v95 = np.percentile(ret.values, 5) * 100
        ax_hist.axvline(v95, color='red', lw=1, ls='--', label=f'VaR95: {v95:.2f}%')
        ax_hist.set_xlabel('Daily Return (%)')
        ax_hist.set_title('Return Distribution', fontsize=10)
        ax_hist.legend(fontsize=8)
        ax_hist.grid(True, alpha=0.3)
    
        plt.savefig('backtest_report.png', dpi=150, bbox_inches='tight')
        plt.show()
        print('图表已保存至 backtest_report.png')
    
    
    # ══════════════════════════════════════════════════════════════════════
    #  示例调用：均值回归策略回测（SPY / NVDA / ORCL，过去 1 年日线）
    # ══════════════════════════════════════════════════════════════════════
    _tickers = ['SPY', 'NVDA', 'ORCL']
    _prices  = pd.DataFrame({
        t: yf.Ticker(t).history(period='1y', auto_adjust=True)['Close']
        for t in _tickers
    })
    _prices.index = _prices.index.tz_localize(None) if _prices.index.tzinfo else _prices.index
    _prices.dropna(how='all', inplace=True)
    _prices.ffill(inplace=True)
    
    _signals = mean_reversion_calc_signals(_prices, window=10, threshold=1.5)
    
    bt = backtest(
        prices         = _prices,
        signals        = _signals,
        init_capital   = 100_000,
        commission     = 0.001,
        slippage       = 0.0005,
        weight_mode    = 'equal',
        allow_short    = False,
        risk_free_rate = 0.05,
        trading_days   = 252,
    )
    
    print('=' * 60)
    print('【回测绩效指标】')
    for k, v in bt.metrics.items():
        print(f'  {k:<20} {v}')
    print('=' * 60)
    
    if not bt.trades.empty:
        print(f'\n共 {len(bt.trades)} 笔换仓记录，前 10 笔：')
        print(bt.trades.head(10).to_string(index=False))
    
    _spy_ret = np.log(_prices['SPY'] / _prices['SPY'].shift(1)).dropna()
    plot_backtest(bt, benchmark=_spy_ret, title='Mean-Reversion Backtest — SPY / NVDA / ORCL')
