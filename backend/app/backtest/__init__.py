"""
回测模块

Backtest Module
导出回测引擎和报告生成器
"""

from app.backtest.engine import (
    BacktestEngine,
    BacktestConfig,
    BacktestResult,
    Trade,
)
from app.backtest.report import (
    BacktestReportGenerator,
    format_report_text,
)

__all__ = [
    "BacktestEngine",
    "BacktestConfig",
    "BacktestResult",
    "Trade",
    "BacktestReportGenerator",
    "format_report_text",
]
