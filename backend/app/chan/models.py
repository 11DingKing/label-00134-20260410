"""
缠论核心数据模型

Chan Theory Core Data Models
定义缠论分析中使用的所有数据结构，包括枚举类型和数据类。
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional
from datetime import datetime


class Direction(Enum):
    """方向枚举：上升/下降"""
    UP = "up"
    DOWN = "down"


class FractalType(Enum):
    """分型类型枚举：顶分型/底分型"""
    TOP = "top"
    BOTTOM = "bottom"


class SignalType(Enum):
    """信号类型枚举：三类买点和三类卖点"""
    BUY_1 = "buy_1"
    BUY_2 = "buy_2"
    BUY_3 = "buy_3"
    SELL_1 = "sell_1"
    SELL_2 = "sell_2"
    SELL_3 = "sell_3"


@dataclass
class RawCandle:
    """原始K线"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class MergedCandle:
    """合并K线"""
    timestamp: datetime
    high: float
    low: float
    start_index: int
    end_index: int
    direction: Direction


@dataclass
class Fractal:
    """分型"""
    type: FractalType
    timestamp: datetime
    price: float  # 顶分型取high，底分型取low
    candle_index: int
    candles: List[MergedCandle] = field(default_factory=list)


@dataclass
class Bi:
    """笔"""
    start_fractal: Fractal
    end_fractal: Fractal
    direction: Direction
    candle_count: int
    start_price: float
    end_price: float


@dataclass
class Duan:
    """段"""
    start_bi: Bi
    end_bi: Bi
    direction: Direction
    bi_list: List[Bi] = field(default_factory=list)
    start_price: float = 0.0
    end_price: float = 0.0


@dataclass
class Zhongshu:
    """中枢"""
    high: float       # 上沿
    low: float        # 下沿
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    bi_list: List[Bi] = field(default_factory=list)
    level: int = 1


@dataclass
class Signal:
    """交易信号"""
    stock_code: str
    signal_type: SignalType
    timestamp: datetime
    price: float
    level: str        # 时间周期级别
    strength: float = 0.0  # 信号强度 0-1
    details: dict = field(default_factory=dict)
