"""
数据采集模块

Data Fetcher Module
导出数据采集器
"""

from app.data.fetcher import DataFetcher, FetchResult
from app.data.akshare_fetcher import AKShareFetcher
from app.data.yahoo_fetcher import YahooFetcher

__all__ = [
    "DataFetcher",
    "FetchResult",
    "AKShareFetcher",
    "YahooFetcher",
]
