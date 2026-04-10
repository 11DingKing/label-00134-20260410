"""
数据采集器抽象基类

Data Fetcher Abstract Base Class
定义数据采集的统一接口
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

from app.chan.models import RawCandle


@dataclass
class FetchResult:
    """数据采集结果"""
    candles: List[RawCandle]
    stock_code: str
    period: str
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    source: str
    success: bool
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class DataFetcher(ABC):
    """
    数据采集器抽象基类
    
    定义数据采集的统一接口，支持多数据源实现
    """
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """数据源名称"""
        pass
    
    @abstractmethod
    def fetch_candles(
        self,
        stock_code: str,
        period: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> FetchResult:
        """
        获取K线数据
        
        Args:
            stock_code: 股票代码
            period: K线周期 (daily, 60min, 30min)
            start_date: 开始日期（可选）
            end_date: 结束日期（可选）
        
        Returns:
            FetchResult 包含K线数据和元信息
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查数据源是否可用"""
        pass
    
    def clean_candles(self, candles: List[RawCandle]) -> List[RawCandle]:
        """
        清洗K线数据
        
        - 过滤停牌数据（volume=0）
        - 移除价格异常值（high<low等）
        - 按时间排序
        """
        cleaned = []
        for c in candles:
            # 跳过停牌数据
            if c.volume == 0:
                continue
            # 跳过价格异常
            if c.high < c.low:
                continue
            if c.open <= 0 or c.close <= 0:
                continue
            cleaned.append(c)
        
        # 按时间排序
        cleaned.sort(key=lambda x: x.timestamp)
        return cleaned
    
    def align_timestamps(
        self,
        candles: List[RawCandle],
        period: str,
    ) -> List[RawCandle]:
        """
        对齐时间戳
        
        确保同一交易日内的时间戳对齐
        """
        # 基础实现：直接返回，子类可覆盖
        return candles
    
    def mark_missing_data(
        self,
        candles: List[RawCandle],
        start_date: datetime,
        end_date: datetime,
        period: str,
    ) -> Dict[str, Any]:
        """
        标记缺失数据区间
        
        Returns:
            包含缺失区间信息的字典
        """
        if not candles:
            return {
                "has_missing": True,
                "missing_ranges": [(start_date, end_date)],
            }
        
        missing_ranges = []
        
        # 检查开始时间之前的缺失
        if candles[0].timestamp > start_date:
            missing_ranges.append((start_date, candles[0].timestamp))
        
        # 检查结束时间之后的缺失
        if candles[-1].timestamp < end_date:
            missing_ranges.append((candles[-1].timestamp, end_date))
        
        # 检查中间的缺失（简化实现，只检查日线）
        if period == "daily" and len(candles) > 1:
            from datetime import timedelta
            for i in range(1, len(candles)):
                gap = (candles[i].timestamp - candles[i-1].timestamp).days
                if gap > 3:  # 超过3天视为缺失（考虑周末）
                    missing_ranges.append((
                        candles[i-1].timestamp,
                        candles[i].timestamp,
                    ))
        
        return {
            "has_missing": len(missing_ranges) > 0,
            "missing_ranges": missing_ranges,
        }
