"""
回测 API 控制器

Backtest API Controller
提供回测执行和结果查询接口
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.services.backtest_service import BacktestService

router = APIRouter(prefix="/api/backtest", tags=["backtest"])
backtest_service = BacktestService()


class RunBacktestRequest(BaseModel):
    """执行回测请求"""
    stock_code: str
    period: str = "daily"
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    initial_capital: float = 100000.0
    position_size: float = 1.0


@router.post("/run")
async def run_backtest(request: RunBacktestRequest):
    """
    执行回测
    
    - **stock_code**: 股票代码
    - **period**: K线周期
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    - **initial_capital**: 初始资金
    - **position_size**: 仓位比例 (0-1)
    """
    start = datetime.strptime(request.start_date, "%Y-%m-%d") if request.start_date else None
    end = datetime.strptime(request.end_date, "%Y-%m-%d") if request.end_date else None
    
    return backtest_service.run_backtest(
        request.stock_code,
        request.period,
        start,
        end,
        request.initial_capital,
        request.position_size,
    )


@router.get("/{result_id}/report")
async def get_report(result_id: int):
    """
    获取回测报告
    
    - **result_id**: 回测结果ID
    """
    return backtest_service.get_result(result_id)


@router.get("/list")
async def list_results(
    stock_code: Optional[str] = Query(default=None, description="股票代码"),
    limit: int = Query(default=20, description="返回数量"),
):
    """
    获取回测结果列表
    
    - **stock_code**: 股票代码（可选）
    - **limit**: 返回数量
    """
    results = backtest_service.list_results(stock_code, limit)
    return {
        "count": len(results),
        "results": results,
    }
