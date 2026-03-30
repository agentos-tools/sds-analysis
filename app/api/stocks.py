"""
Stocks API - 股票搜索和行情
"""
from fastapi import APIRouter, Query
from typing import List, Optional

from app.services.sds import SDSService, EastMoneyQuote
from app.schemas.schemas import StockSearchResponse, QuoteResponse

router = APIRouter()


@router.get("/stocks/search", response_model=List[StockSearchResponse])
async def search_stocks(q: str = Query(..., min_length=1, description="搜索关键词")):
    """搜索股票"""
    stocks = await SDSService.search_stocks(q)
    return [
        StockSearchResponse(
            stock_code=s.get("stock_code", ""),
            stock_name=s.get("stock_name", ""),
            market=s.get("market", "SZ")
        )
        for s in stocks
    ]


@router.get("/stocks/quote", response_model=List[QuoteResponse])
async def get_quote(stock_codes: str = Query(..., description="股票代码，多个用逗号分隔")):
    """获取实时行情"""
    codes = [c.strip() for c in stock_codes.split(",")]
    quotes = EastMoneyQuote.get_realtime_quote(codes)
    
    return [
        QuoteResponse(
            stock_code=q["stock_code"],
            stock_name=q.get("stock_name", ""),
            current_price=q.get("current_price", 0),
            change_rate=q.get("change_rate", 0),
            change_amount=q.get("change_amount", 0),
            open=q.get("open", 0),
            high=q.get("high", 0),
            low=q.get("low", 0),
            volume=q.get("volume", 0),
            amount=q.get("amount", 0),
            update_time=""
        )
        for q in quotes
    ]


@router.get("/stocks/list")
async def get_stock_list(limit: int = Query(5000, le=10000)):
    """获取股票列表"""
    stocks = await SDSService.get_stock_list(limit)
    return {"stocks": stocks, "count": len(stocks)}
