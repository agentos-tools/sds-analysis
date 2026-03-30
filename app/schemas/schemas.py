"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class PositionCreate(BaseModel):
    """创建持仓请求"""
    stock_code: str = Field(..., description="股票代码，如 000001.SZ")
    stock_name: str = Field(..., description="股票名称")
    quantity: int = Field(..., gt=0, multiple_of=100, description="买入数量，必须是100的整数倍")
    price: float = Field(..., gt=0, description="买入价格")
    brokerage: str = Field(default="华西证券", description="证券公司")


class PositionResponse(BaseModel):
    """持仓响应"""
    id: int
    stock_code: str
    stock_name: str
    quantity: int
    available_quantity: int
    avg_cost: float
    buy_price: float
    buy_date: datetime
    brokerage: str
    current_price: Optional[float] = None
    market_value: Optional[float] = None
    floating_pnl: Optional[float] = None
    pnl_rate: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PositionListResponse(BaseModel):
    """持仓列表响应"""
    positions: List[PositionResponse]
    total_value: float
    total_cost: float
    total_pnl: float
    total_pnl_rate: float


class PnLResponse(BaseModel):
    """盈亏响应"""
    total_value: float
    total_cost: float
    total_pnl: float
    total_pnl_rate: float
    positions: List[PositionResponse]


class WatchlistCreate(BaseModel):
    """添加自选请求"""
    stock_code: str = Field(..., description="股票代码")
    stock_name: str = Field(..., description="股票名称")
    notes: Optional[str] = None


class WatchlistResponse(BaseModel):
    """自选股响应"""
    id: int
    stock_code: str
    stock_name: str
    added_at: datetime
    notes: Optional[str]
    current_price: Optional[float] = None
    change_rate: Optional[float] = None
    volume: Optional[float] = None
    amount: Optional[float] = None

    class Config:
        from_attributes = True


class StockSearchResponse(BaseModel):
    """股票搜索响应"""
    stock_code: str
    stock_name: str
    market: str  # SH/SZ


class QuoteResponse(BaseModel):
    """实时行情响应"""
    stock_code: str
    stock_name: str
    current_price: float
    change_rate: float
    change_amount: float
    open: float
    high: float
    low: float
    volume: float
    amount: float
    update_time: str


class KlineData(BaseModel):
    """K线数据"""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class KlineResponse(BaseModel):
    """K线响应"""
    stock_code: str
    data: List[KlineData]
    period: str  # daily/5min


class DailyAnalysisResponse(BaseModel):
    """每日分析响应"""
    analysis_date: datetime
    total_value: float
    total_cost: float
    daily_pnl: float
    daily_pnl_rate: float
    position_changes: Optional[dict] = None
    operations: Optional[List[dict]] = None


class ErrorResponse(BaseModel):
    """错误响应"""
    detail: str
