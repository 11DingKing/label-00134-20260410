"""
自选股 API 控制器

Watchlist API Controller
提供自选股管理接口
"""

from typing import Optional, List
from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.services.watchlist_service import WatchlistService

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])
watchlist_service = WatchlistService()


class AddStockRequest(BaseModel):
    """添加自选股请求"""
    stock_code: str
    stock_name: Optional[str] = None
    group_name: Optional[str] = None
    notes: Optional[str] = None


class UpdateStockRequest(BaseModel):
    """更新自选股请求"""
    stock_name: Optional[str] = None
    group_name: Optional[str] = None
    notes: Optional[str] = None


class ReorderRequest(BaseModel):
    """重新排序请求"""
    stock_codes: List[str]


@router.get("")
async def get_watchlist(
    group_name: Optional[str] = Query(default=None, description="分组名称"),
    order_by: str = Query(default="sort_order", description="排序字段"),
):
    """
    获取自选股列表
    
    - **group_name**: 分组名称（可选）
    - **order_by**: 排序字段（sort_order, signal_strength, added_at）
    """
    items = watchlist_service.get_all(group_name, order_by)
    return {
        "count": len(items),
        "items": items,
    }


@router.post("")
async def add_stock(request: AddStockRequest):
    """
    添加股票到自选股
    
    - **stock_code**: 股票代码
    - **stock_name**: 股票名称（可选）
    - **group_name**: 分组名称（可选）
    - **notes**: 备注（可选）
    """
    return watchlist_service.add_stock(
        request.stock_code,
        request.stock_name,
        request.group_name,
        request.notes,
    )


@router.get("/{code}")
async def get_stock(code: str):
    """
    获取单个自选股信息
    
    - **code**: 股票代码
    """
    return watchlist_service.get_stock(code)


@router.put("/{code}")
async def update_stock(code: str, request: UpdateStockRequest):
    """
    更新自选股信息
    
    - **code**: 股票代码
    - **stock_name**: 股票名称
    - **group_name**: 分组名称
    - **notes**: 备注
    """
    return watchlist_service.update_stock(
        code,
        request.stock_name,
        request.group_name,
        request.notes,
    )


@router.delete("/{code}")
async def remove_stock(code: str):
    """
    从自选股移除股票
    
    - **code**: 股票代码
    """
    success = watchlist_service.remove_stock(code)
    return {"success": success, "stock_code": code}


@router.post("/reorder")
async def reorder_watchlist(request: ReorderRequest):
    """
    重新排序自选股
    
    - **stock_codes**: 按新顺序排列的股票代码列表
    """
    count = watchlist_service.reorder(request.stock_codes)
    return {"success": True, "updated_count": count}


@router.get("/groups/list")
async def get_groups():
    """获取所有分组名称"""
    groups = watchlist_service.get_groups()
    return {"groups": groups}


@router.get("/signals/new")
async def get_new_signals():
    """获取有新信号的自选股"""
    items = watchlist_service.get_with_new_signals()
    return {
        "count": len(items),
        "items": items,
    }


@router.post("/signals/clear")
async def clear_new_signals():
    """清除所有新信号标记"""
    count = watchlist_service.clear_new_signal_flags()
    return {"success": True, "cleared_count": count}
