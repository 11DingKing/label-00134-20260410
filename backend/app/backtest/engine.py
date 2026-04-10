"""
回测引擎

Backtest Engine
实现基于缠论信号的回测功能
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
import logging

from app.chan.models import Signal, SignalType, RawCandle

logger = logging.getLogger(__name__)


@dataclass
class Trade:
    """交易记录"""
    entry_time: datetime
    entry_price: float
    entry_signal: SignalType
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    exit_signal: Optional[SignalType] = None
    shares: float = 0.0
    profit: float = 0.0
    profit_pct: float = 0.0
    is_closed: bool = False


@dataclass
class BacktestConfig:
    """回测配置"""
    stock_code: str
    period: str
    start_date: datetime
    end_date: datetime
    initial_capital: float = 100000.0
    position_size: float = 1.0  # 仓位比例 0-1
    commission_rate: float = 0.001  # 手续费率
    slippage: float = 0.001  # 滑点


@dataclass
class BacktestResult:
    """回测结果"""
    config: BacktestConfig
    trades: List[Trade] = field(default_factory=list)
    equity_curve: List[Dict[str, Any]] = field(default_factory=list)
    
    # 统计指标
    final_capital: float = 0.0
    total_return: float = 0.0
    annual_return: float = 0.0
    max_drawdown: float = 0.0
    win_rate: float = 0.0
    profit_loss_ratio: float = 0.0
    sharpe_ratio: float = 0.0
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0


class BacktestEngine:
    """
    回测引擎
    
    基于缠论买卖点信号执行回测
    """
    
    def __init__(self):
        self.position = 0.0  # 当前持仓
        self.capital = 0.0   # 当前资金
        self.trades: List[Trade] = []
        self.equity_curve: List[Dict[str, Any]] = []
    
    def run(
        self,
        config: BacktestConfig,
        candles: List[RawCandle],
        signals: List[Signal],
    ) -> BacktestResult:
        """
        执行回测
        
        Args:
            config: 回测配置
            candles: K线数据
            signals: 买卖点信号
        
        Returns:
            回测结果
        """
        # 初始化
        self.position = 0.0
        self.capital = config.initial_capital
        self.trades = []
        self.equity_curve = []
        
        # 按时间排序
        candles = sorted(candles, key=lambda x: x.timestamp)
        signals = sorted(signals, key=lambda x: x.timestamp)
        
        # 创建信号索引（使用日期字符串作为 key，避免时间戳精度问题）
        signal_map = {}
        for s in signals:
            date_key = s.timestamp.strftime("%Y-%m-%d")
            signal_map[date_key] = s
        
        logger.info(f"Backtest signals: {len(signals)}, signal_dates: {list(signal_map.keys())}")
        
        # 遍历K线执行回测
        current_trade: Optional[Trade] = None
        
        for candle in candles:
            # 检查是否有信号（使用日期字符串匹配）
            candle_date = candle.timestamp.strftime("%Y-%m-%d")
            signal = signal_map.get(candle_date)
            
            if signal:
                # 处理买入信号
                if signal.signal_type in (SignalType.BUY_1, SignalType.BUY_2, SignalType.BUY_3):
                    if self.position == 0:  # 无持仓时买入
                        current_trade = self._open_position(
                            config, candle, signal.signal_type
                        )
                
                # 处理卖出信号
                elif signal.signal_type in (SignalType.SELL_1, SignalType.SELL_2, SignalType.SELL_3):
                    if self.position > 0 and current_trade:  # 有持仓时卖出
                        self._close_position(
                            config, candle, signal.signal_type, current_trade
                        )
                        current_trade = None
            
            # 记录权益曲线
            equity = self.capital + self.position * candle.close
            self.equity_curve.append({
                "timestamp": candle.timestamp.isoformat(),
                "equity": equity,
                "position": self.position,
                "price": candle.close,
            })
        
        # 如果还有持仓，按最后价格平仓
        if self.position > 0 and current_trade and candles:
            self._close_position(
                config, candles[-1], None, current_trade
            )
        
        # 计算统计指标
        result = self._calculate_statistics(config)
        
        return result
    
    def _open_position(
        self,
        config: BacktestConfig,
        candle: RawCandle,
        signal_type: SignalType,
    ) -> Trade:
        """开仓"""
        # 计算买入价格（含滑点）
        price = candle.close * (1 + config.slippage)
        
        # 计算可买入股数
        available = self.capital * config.position_size
        commission = available * config.commission_rate
        shares = (available - commission) / price
        
        # 更新状态
        cost = shares * price + commission
        self.capital -= cost
        self.position = shares
        
        # 创建交易记录
        trade = Trade(
            entry_time=candle.timestamp,
            entry_price=price,
            entry_signal=signal_type,
            shares=shares,
        )
        self.trades.append(trade)
        
        logger.debug(f"Open position: {shares:.2f} shares at {price:.2f}")
        
        return trade
    
    def _close_position(
        self,
        config: BacktestConfig,
        candle: RawCandle,
        signal_type: Optional[SignalType],
        trade: Trade,
    ) -> None:
        """平仓"""
        # 计算卖出价格（含滑点）
        price = candle.close * (1 - config.slippage)
        
        # 计算收益
        revenue = self.position * price
        commission = revenue * config.commission_rate
        net_revenue = revenue - commission
        
        # 计算盈亏
        cost = trade.shares * trade.entry_price
        profit = net_revenue - cost
        profit_pct = profit / cost if cost > 0 else 0
        
        # 更新交易记录
        trade.exit_time = candle.timestamp
        trade.exit_price = price
        trade.exit_signal = signal_type
        trade.profit = profit
        trade.profit_pct = profit_pct
        trade.is_closed = True
        
        # 更新状态
        self.capital += net_revenue
        self.position = 0.0
        
        logger.debug(f"Close position: {trade.shares:.2f} shares at {price:.2f}, profit: {profit:.2f}")
    
    def _calculate_statistics(self, config: BacktestConfig) -> BacktestResult:
        """计算统计指标"""
        result = BacktestResult(config=config)
        result.trades = self.trades
        result.equity_curve = self.equity_curve
        
        # 基本统计
        result.final_capital = self.capital
        result.total_return = (self.capital - config.initial_capital) / config.initial_capital
        result.total_trades = len(self.trades)
        
        # 胜率统计
        closed_trades = [t for t in self.trades if t.is_closed]
        if closed_trades:
            result.winning_trades = sum(1 for t in closed_trades if t.profit > 0)
            result.losing_trades = sum(1 for t in closed_trades if t.profit <= 0)
            result.win_rate = result.winning_trades / len(closed_trades)
            
            # 盈亏比
            avg_win = sum(t.profit for t in closed_trades if t.profit > 0) / max(result.winning_trades, 1)
            avg_loss = abs(sum(t.profit for t in closed_trades if t.profit <= 0)) / max(result.losing_trades, 1)
            result.profit_loss_ratio = avg_win / avg_loss if avg_loss > 0 else 0
        
        # 最大回撤
        if self.equity_curve:
            equities = [e["equity"] for e in self.equity_curve]
            result.max_drawdown = self._calculate_max_drawdown(equities)
        
        # 年化收益率
        if config.start_date and config.end_date:
            days = (config.end_date - config.start_date).days
            if days > 0:
                result.annual_return = (1 + result.total_return) ** (365 / days) - 1
        
        # 夏普比率（简化计算）
        if self.equity_curve and len(self.equity_curve) > 1:
            returns = []
            for i in range(1, len(self.equity_curve)):
                prev = self.equity_curve[i-1]["equity"]
                curr = self.equity_curve[i]["equity"]
                if prev > 0:
                    returns.append((curr - prev) / prev)
            
            if returns:
                import statistics
                avg_return = statistics.mean(returns)
                std_return = statistics.stdev(returns) if len(returns) > 1 else 0
                risk_free_rate = 0.03 / 252  # 日化无风险利率
                if std_return > 0:
                    result.sharpe_ratio = (avg_return - risk_free_rate) / std_return * (252 ** 0.5)
        
        return result
    
    def _calculate_max_drawdown(self, equities: List[float]) -> float:
        """计算最大回撤"""
        if not equities:
            return 0.0
        
        max_equity = equities[0]
        max_drawdown = 0.0
        
        for equity in equities:
            if equity > max_equity:
                max_equity = equity
            drawdown = (max_equity - equity) / max_equity if max_equity > 0 else 0
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        return max_drawdown
