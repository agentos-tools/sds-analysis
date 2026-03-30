"""
Charts API - K线数据
"""
from fastapi import APIRouter, Query
from typing import Optional

from app.services.sds import SDSService
from app.schemas.schemas import KlineData, KlineResponse

router = APIRouter()


@router.get("/charts/kline", response_model=KlineResponse)
async def get_kline(
    stock_code: str = Query(..., description="股票代码"),
    period: str = Query("daily", description="周期：daily/5min"),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD")
):
    """获取K线数据"""
    # 默认获取最近一年的数据
    if not end_date:
        from datetime import datetime, timedelta
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        from datetime import datetime, timedelta
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
    
    if period == "5min":
        bars = await SDSService.get_5min_bars(stock_code, start_date, end_date)
    else:
        bars = await SDSService.get_bars(stock_code, start_date, end_date)
    
    kline_data = [
        KlineData(
            date=bar.get("date", bar.get("datetime", "")),
            open=float(bar.get("open", 0)),
            high=float(bar.get("high", 0)),
            low=float(bar.get("low", 0)),
            close=float(bar.get("close", 0)),
            volume=float(bar.get("volume", 0))
        )
        for bar in bars
    ]
    
    return KlineResponse(
        stock_code=stock_code,
        data=kline_data,
        period=period
    )
