from datetime import date
from dateutil.relativedelta import relativedelta

class yahooTickerInfo:
    one_year_ago = (date.today() - relativedelta(years=1)).strftime("%Y-%m-%d")
    today = date.today().strftime("%Y-%m-%d")
    def __init__(self, auto_adjust = True, back_adjust = False, start_time = one_year_ago, end_time = today, interval = '1d', period = '1y'):
        self.AUTO_ADJUST_STATUS = auto_adjust
        self.BACK_ADJUST = back_adjust
        self.START_TIME = start_time
        self.END_TIME = end_time
        self.INTERVAL = interval
        self.PERIOD = period
        pass
        
    ###获取收盘价
    def getClosePricesByDate(tickers, start_time = self.START_TIME, end_time = self.END_TIME, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(start = start_time, end = end_time, interval = interval, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['Close']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices

    def getClosePricesByPeriod(tickers, period = self.PERIOD, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(period = period, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['Close']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices
        
    ###获取开盘价
    def getOpenPricesByDate(tickers, start_time = self.START_TIME, end_time = self.END_TIME, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(start = start_time, end = end_time, interval = interval, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['Open']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices
    
    def getOpenPricesByPeriod(tickers, period = self.PERIOD, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(period = period, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['Open']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices
        
    ###最获取高价
    def getHighPricesByDate(tickers, start_time = self.START_TIME, end_time = self.END_TIME, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(start = start_time, end = end_time, interval = interval, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['High']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices
    
    def getHighPricesByPeriod(tickers, period = self.PERIOD, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(period = period, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['High']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices
        
    ###获取最低价
    def getLowPricesByDate(tickers, start_time = self.START_TIME, end_time = self.END_TIME, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(start = start_time, end = end_time, interval = interval, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['Low']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices
    
    def getLowPricesByPeriod(tickers, period = self.PERIOD, interval = self.INTERVAL):
        all_prices    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(period = period, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            if hist.empty:
                print(f"ticker:{ticker} yahoo数据中不存在")
                continue
            all_prices[ticker] = hist['Low']
        if not all_prices:
            print("找不到股票数据，请重新输入参数!!!")
            return
        # ── 3. 合并价格，对齐时间轴 ───────────────────────────────
        prices = pd.DataFrame(all_prices)
        prices.index = prices.index.tz_localize(None) if prices.index.tzinfo else prices.index
        prices.dropna(how='all', inplace=True)
        prices.ffill(inplace=True)   # 少量缺失日用前值填充
        
        print("=" * 60)
        print(f"数据区间：{prices.index[0].date()} ～ {prices.index[-1].date()}")
        print(f"数据行数：{len(prices)} 个交易时间单位")
        return prices

    ###获取分红记录，拆股记录
    def getLowPricesByPeriod(tickers, period = self.PERIOD, interval = self.INTERVAL):
        all_dividends = {}
        all_splits    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(period = period, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            div = tk.dividends
            if not div.empty:
                div.index = div.index.tz_localize(None) if div.index.tzinfo else div.index
                all_dividends[ticker] = div
            # ── 2-3. 拆股记录
            spl = tk.splits
            if not spl.empty:
                spl.index = spl.index.tz_localize(None) if spl.index.tzinfo else spl.index
                all_splits[ticker] = spl
                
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
        return all_dividends, all_splits

    def getLowPricesByDate(tickers, start_time = self.START_TIME, end_time = self.END_TIME, interval = self.INTERVAL):
        all_dividends = {}
        all_splits    = {}
        for ticker in tickers:
            tk = yf.Ticker(ticker)
        
            # ── 2-1. 复权收盘价
            #   auto_adjust=True  → 价格已按 拆股 + 分红 做前复权
            #   back_adjust=False → 以最新价格为基准向前调整（默认）
            hist = tk.history(start = start_time, end = end_time, interval = interval, auto_adjust=self.AUTO_ADJUST_STATUS, back_adjust=self.BACK_ADJUST)
            div = tk.dividends
            if not div.empty:
                div.index = div.index.tz_localize(None) if div.index.tzinfo else div.index
                all_dividends[ticker] = div
            # ── 2-3. 拆股记录
            spl = tk.splits
            if not spl.empty:
                spl.index = spl.index.tz_localize(None) if spl.index.tzinfo else spl.index
                all_splits[ticker] = spl
                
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
        return all_dividends, all_splits