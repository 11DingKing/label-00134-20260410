"""
缠论分析 API 控制器

Analysis API Controller
提供缠论分析执行和结果查询接口
"""

from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Query

from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/api/analysis", tags=["analysis"])
analysis_service = AnalysisService()


@router.get("/{code}")
async def get_analysis(
    code: str,
    period: str = Query(default="daily", description="K线周期"),
):
    """
    获取最新分析结果摘要
    
    - **code**: 股票代码
    - **period**: K线周期
    """
    return analysis_service.get_result(code, period)


@router.post("/{code}/run")
async def run_analysis(
    code: str,
    period: str = Query(default="daily", description="K线周期"),
    start_date: Optional[str] = Query(default=None, description="开始日期"),
    end_date: Optional[str] = Query(default=None, description="结束日期"),
):
    """
    执行缠论分析
    
    完整流程：K线 → 合并 → 分型 → 笔 → 段 → 中枢 → 买卖点
    
    - **code**: 股票代码
    - **period**: K线周期
    - **start_date**: 开始日期
    - **end_date**: 结束日期
    """
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
    
    return analysis_service.run_analysis(code, period, start, end)


@router.get("/{code}/signals")
async def get_signals(
    code: str,
    period: str = Query(default="daily", description="K线周期"),
):
    """
    获取买卖点信号列表
    
    - **code**: 股票代码
    - **period**: K线周期
    """
    return {
        "stock_code": code,
        "period": period,
        "signals": analysis_service.get_signals(code, period),
    }


@router.get("/{code}/full")
async def get_full_analysis(
    code: str,
    period: str = Query(default="daily", description="K线周期"),
):
    """
    获取完整分析结果（含所有组件）
    
    返回分型、笔、段、中枢、买卖点的完整数据
    
    - **code**: 股票代码
    - **period**: K线周期
    """
    return analysis_service.get_full_result(code, period)


@router.post("/{code}/multi-level")
async def run_multi_level_analysis(
    code: str,
    primary_period: str = Query(default="daily", description="主周期（定方向）"),
    secondary_periods: Optional[str] = Query(
        default="60min,30min",
        description="辅助周期（找买点），逗号分隔",
    ),
    start_date: Optional[str] = Query(default=None, description="开始日期"),
    end_date: Optional[str] = Query(default=None, description="结束日期"),
):
    """
    执行多周期联立分析
    
    实现"日线定方向，30分钟找买点"的经典缠论策略：
    - 大级别确定趋势方向
    - 小级别寻找精确买卖点
    - 识别强确认信号（大级别1买 + 小级别2买）
    - 检测信号冲突（大小级别方向相反）
    
    - **code**: 股票代码
    - **primary_period**: 主周期，如 daily, weekly
    - **secondary_periods**: 辅助周期，如 60min,30min
    """
    start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
    
    sec_periods: List[str] = []
    if secondary_periods:
        sec_periods = [p.strip() for p in secondary_periods.split(",") if p.strip()]
    
    return analysis_service.run_multi_level_analysis(
        code, primary_period, sec_periods or None, start, end
    )


@router.get("/{code}/multi-level/recommendation")
async def get_multi_level_recommendation(
    code: str,
    primary_period: str = Query(default="daily", description="主周期"),
    secondary_periods: Optional[str] = Query(
        default="60min,30min",
        description="辅助周期，逗号分隔",
    ),
):
    """
    获取多周期联立分析的交易建议
    
    简化版接口，直接返回交易建议
    
    - **code**: 股票代码
    - **primary_period**: 主周期
    - **secondary_periods**: 辅助周期
    """
    sec_periods: List[str] = []
    if secondary_periods:
        sec_periods = [p.strip() for p in secondary_periods.split(",") if p.strip()]
    
    result = analysis_service.run_multi_level_analysis(
        code, primary_period, sec_periods or None
    )
    
    return {
        "stock_code": code,
        "primary_period": primary_period,
        "secondary_periods": sec_periods,
        "recommendation": result["summary"]["recommendation"],
        "strong_confirmations": result["summary"]["strong_confirmations"],
        "conflicts": result["summary"]["conflicts"],
    }
