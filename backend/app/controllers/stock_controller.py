"""
股票数据 API 控制器

Stock Data API Controller
提供 K 线数据获取和查询接口
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Query

from app.services.stock_service import StockService

router = APIRouter(prefix="/api/stocks", tags=["stocks"])
stock_service = StockService()


@router.get("/{code}/candles")
async def get_candles(
    code: str,
    period: str = Query(default="daily", description="K线周期: daily, 60min, 30min"),
    start_date: Optional[str] = Query(default=None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(default=None, description="结束日期 YYYY-MM-DD"),
):
    """
    获取股票K线数据
    
    - **code**: 股票代码（如 000001, sh600000, AAPL）
    - **period**: K线周期（daily, 60min, 30min）
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    """
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
    
    candles = stock_service.get_candles(code, period, start, end)
    
    return {
        "stock_code": code,
        "period": period,
        "count": len(candles),
        "candles": [
            {
                "timestamp": c.timestamp.isoformat(),
                "open": c.open,
                "high": c.high,
                "low": c.low,
                "close": c.close,
                "volume": c.volume,
            }
            for c in candles
        ],
    }


@router.post("/{code}/fetch")
async def fetch_candles(
    code: str,
    period: str = Query(default="daily", description="K线周期"),
    start_date: Optional[str] = Query(default=None, description="开始日期"),
    end_date: Optional[str] = Query(default=None, description="结束日期"),
):
    """
    强制从数据源获取并更新K线数据
    
    - **code**: 股票代码
    - **period**: K线周期
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    """
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
    
    result = stock_service.fetch_and_update(code, period, start, end)
    return result
