import os
import time
import random
import requests
from datetime import datetime
from dataclasses import dataclass
import pandas as pd
import yfinance as yf
import bs4 as bs
import pickle
from io import StringIO

@dataclass(frozen=True)
class SP500HourlyConfig:
    interval: str = "1h"
    period: str = "7d"
    data_dir: str = "./sp500_1h_data"
    wiki_url: str = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"

class SP500HourlyCollector:
    def __init__(self, config: SP500HourlyConfig):
        self.config = config
        if not os.path.exists(self.config.data_dir):
            os.makedirs(self.config.data_dir)

    def get_sp500_tickers(self):
        url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0 Safari/537.36"
            )
        }
    
        html = requests.get(url, headers=headers, timeout=30).text
    
        df = pd.read_html(StringIO(html))[0]
    
        return (
            df["Symbol"]
            .str.replace(".", "-", regex=False)
            .tolist()
        )

    def run_sync(self):
        tickers = self.get_sp500_tickers()
        print(tickers)
        if not tickers:
            return

        print(f"[{datetime.now()}] 开始执行标普500小时级数据增量同步...")
        start_time = time.time()
        
        success_count = 0
        fail_count = 0

        # 逐一循环请求，防止被 Yahoo 服务器风控封锁 IP
        for idx, ticker in enumerate(tickers, start=1):
            print(f"[{idx}/500] 正在处理 {ticker} ...")
            
            try:
                # 1. 抓取单只股票的小时线
                new_df = yf.download(
                    tickers=ticker, 
                    period=self.config.period, 
                    interval=self.config.interval,
                    auto_adjust=True,
                    progress=False
                )
                
                if new_df.empty:
                    print(f"   ⚠️ 未能从 yfinance 拿到 {ticker} 的小时数据，跳过。")
                    fail_count += 1
                    continue
                
                # 2. 重置索引，让 Datetime 变成普通列
                new_df = new_df.reset_index()
                file_path = os.path.join(self.config.data_dir, f"{ticker}_1h.csv")
                
                # 3. 差不多的两个表连接与去重（本地历史表 vs 新下载表）
                if os.path.exists(file_path):
                    old_df = pd.read_csv(file_path)
                    
                    # 确保两边的时间类型完全统一（带有时区或不带有时区）
                    old_df['Datetime'] = pd.to_datetime(old_df['Datetime'])
                    new_df['Datetime'] = pd.to_datetime(new_df['Datetime'])
                    
                    # 纵向追加新行
                    combined_df = pd.concat([old_df, new_df], axis=0, ignore_index=True)
                    # 去重合并（按时间戳去重，保留最新下载的数据以校正可能存在的盘后修正）
                    combined_df = combined_df.drop_duplicates(subset=['Datetime'], keep='last')
                    # 按时间重新排序
                    combined_df = combined_df.sort_values(by='Datetime').reset_index(drop=True)
                else:
                    combined_df = new_df
                
                # 4. 落地存储为 CSV
                combined_df.to_csv(file_path, index=False)
                success_count += 1
                
            except Exception as ex:
                print(f"   ❌ 处理 {ticker} 时发生异常错误: {ex}")
                fail_count += 1
            
            # 5. 防封锁：请求完毕后随机休眠 0.3 到 0.8 秒（比分钟线可以稍微快一点）
            time.sleep(random.uniform(0.3, 0.8))

        end_time = time.time()
        total_minutes = (end_time - start_time) / 60
        print(f"\n==================================================")
        print(f"[{datetime.now()}] 标普500小时级全量同步完毕！")
        print(f"总耗时: {total_minutes:.2f} 分钟")
        print(f"成功: {success_count} 只 | 失败: {fail_count} 只")
        print(f"==================================================")