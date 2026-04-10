"""
实盘交易 API 控制器

Trading API Controller
提供实盘交易执行、订单管理、持仓查询等接口
"""

from typing import Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.services.trading_service import TradingService

router = APIRouter(prefix="/api/trading", tags=["trading"])
trading_service = TradingService()


class ConnectRequest(BaseModel):
    """连接请求"""
    adapter_type: str = "simulation"  # simulation, vnpy
    config: Optional[dict] = None


class BuyRequest(BaseModel):
    """买入请求"""
    stock_code: str
    quantity: int
    price: Optional[float] = None
    order_type: str = "limit"  # limit, market
    signal_type: Optional[str] = None
    signal_strength: float = 0.0


class SellRequest(BaseModel):
    """卖出请求"""
    stock_code: str
    quantity: int
    price: Optional[float] = None
    order_type: str = "limit"
    signal_type: Optional[str] = None
    signal_strength: float = 0.0


class SignalTradeRequest(BaseModel):
    """信号交易请求"""
    stock_code: str
    signal_type: str
    signal_strength: float
    price: float
    position_ratio: float = 0.1


@router.post("/connect")
async def connect(request: ConnectRequest):
    """
    连接交易接口
    
    支持的适配器类型：
    - simulation: 模拟交易（默认）
    - vnpy: VN.py 量化框架（支持华泰、中信等券商）
    
    VN.py 配置示例：
    ```json
    {
        "adapter_type": "vnpy",
        "config": {
            "gateway": "XTP",
            "account": "your_account",
            "password": "your_password",
            "td_address": "xxx",
            "md_address": "xxx"
        }
    }
    ```
    """
    success = trading_service.connect(request.adapter_type, request.config)
    return {
        "success": success,
        "adapter_type": request.adapter_type,
        "message": "连接成功" if success else "连接失败",
    }


@router.post("/disconnect")
async def disconnect():
    """断开交易连接"""
    trading_service.disconnect()
    return {"success": True, "message": "已断开连接"}


@router.get("/account")
async def get_account():
    """
    获取账户信息
    
    返回：总资产、可用资金、冻结资金、持仓市值、当日盈亏
    """
    return trading_service.get_account()


@router.get("/positions")
async def get_positions():
    """
    获取持仓列表
    
    返回所有持仓的详细信息，包括：
    - 股票代码、名称
    - 持仓数量、可用数量
    - 持仓成本、当前价格
    - 市值、盈亏金额、盈亏比例
    """
    return {"positions": trading_service.get_positions()}


@router.get("/positions/{stock_code}")
async def get_position(stock_code: str):
    """获取指定股票持仓"""
    position = trading_service.get_position(stock_code)
    if not position:
        return {"error": "未持有该股票"}
    return position


@router.post("/buy")
async def buy(request: BuyRequest):
    """
    买入股票
    
    - **stock_code**: 股票代码（如 000001, 600000）
    - **quantity**: 买入数量（必须是100的整数倍）
    - **price**: 买入价格（限价单必填）
    - **order_type**: 订单类型 (limit=限价单, market=市价单)
    - **signal_type**: 信号类型（可选，如 BUY_1, BUY_2）
    - **signal_strength**: 信号强度（可选，0-1）
    """
    return trading_service.buy(
        stock_code=request.stock_code,
        quantity=request.quantity,
        price=request.price,
        order_type=request.order_type,
        signal_type=request.signal_type,
        signal_strength=request.signal_strength,
    )


@router.post("/sell")
async def sell(request: SellRequest):
    """
    卖出股票
    
    - **stock_code**: 股票代码
    - **quantity**: 卖出数量
    - **price**: 卖出价格（限价单必填）
    - **order_type**: 订单类型 (limit=限价单, market=市价单)
    - **signal_type**: 信号类型（可选，如 SELL_1, SELL_2）
    - **signal_strength**: 信号强度（可选，0-1）
    """
    return trading_service.sell(
        stock_code=request.stock_code,
        quantity=request.quantity,
        price=request.price,
        order_type=request.order_type,
        signal_type=request.signal_type,
        signal_strength=request.signal_strength,
    )


@router.delete("/orders/{order_id}")
async def cancel_order(order_id: str):
    """撤销订单"""
    return trading_service.cancel_order(order_id)


@router.get("/orders/{order_id}")
async def get_order(order_id: str):
    """查询订单详情"""
    return trading_service.get_order(order_id)


@router.get("/orders")
async def get_orders(
    stock_code: Optional[str] = Query(default=None, description="股票代码"),
    status: Optional[str] = Query(default=None, description="订单状态"),
):
    """
    查询订单列表
    
    可选筛选条件：
    - **stock_code**: 股票代码
    - **status**: 订单状态 (pending, submitted, filled, cancelled, rejected)
    """
    return {"orders": trading_service.get_orders(stock_code, status)}


@router.get("/quote/{stock_code}")
async def get_quote(stock_code: str):
    """
    获取实时行情
    
    返回最新价、开盘价、最高价、最低价、成交量、买卖盘口等
    """
    return trading_service.get_quote(stock_code)


@router.post("/signal-trade")
async def execute_signal_trade(request: SignalTradeRequest):
    """
    根据策略信号执行交易
    
    此接口用于将缠论分析产生的买卖点信号转化为实际交易。
    
    - **stock_code**: 股票代码
    - **signal_type**: 信号类型 (BUY_1, BUY_2, BUY_3, SELL_1, SELL_2, SELL_3)
    - **signal_strength**: 信号强度 (0-1)
    - **price**: 当前价格
    - **position_ratio**: 仓位比例 (0-1)，默认 0.1 即 10%
    
    注意：需要先启用自动交易功能
    """
    result = trading_service.execute_signal(
        stock_code=request.stock_code,
        signal_type=request.signal_type,
        signal_strength=request.signal_strength,
        price=request.price,
        position_ratio=request.position_ratio,
    )
    
    if result:
        return result
    return {"message": "自动交易未启用或条件不满足"}


@router.post("/auto-trade/enable")
async def enable_auto_trade():
    """启用自动交易"""
    trading_service.enable_auto_trade(True)
    return {"success": True, "message": "自动交易已启用"}


@router.post("/auto-trade/disable")
async def disable_auto_trade():
    """禁用自动交易"""
    trading_service.enable_auto_trade(False)
    return {"success": True, "message": "自动交易已禁用"}


@router.post("/check-stop-loss")
async def check_stop_loss():
    """
    检查并执行止损止盈
    
    遍历所有持仓，检查是否触发止损或止盈条件：
    - 止损：亏损超过 8%
    - 止盈：盈利超过 15%
    
    触发后自动执行卖出
    """
    results = trading_service.check_stop_loss_take_profit()
    return {
        "triggered_count": len(results),
        "orders": results,
    }
