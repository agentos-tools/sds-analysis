"""
Watchlist API - 自选股管理
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.models.database import Watchlist, get_db
from app.schemas.schemas import WatchlistCreate, WatchlistResponse
from app.services.sds import EastMoneyQuote

router = APIRouter()


@router.post("/watchlist", response_model=WatchlistResponse)
async def add_watchlist(item: WatchlistCreate, db: Session = Depends(get_db)):
    """添加自选股"""
    # 检查是否已存在
    existing = db.query(Watchlist).filter(Watchlist.stock_code == item.stock_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="该股票已在自选列表中")
    
    # 创建自选记录
    db_item = Watchlist(
        stock_code=item.stock_code,
        stock_name=item.stock_name,
        notes=item.notes
    )
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return db_item


@router.get("/watchlist", response_model=List[WatchlistResponse])
async def get_watchlist(db: Session = Depends(get_db)):
    """获取自选列表"""
    items = db.query(Watchlist).order_by(Watchlist.added_at.desc()).all()
    
    # 获取实时行情
    stock_codes = [item.stock_code for item in items]
    quotes = {}
    if stock_codes:
        quotes_list = EastMoneyQuote.get_realtime_quote(stock_codes)
        quotes = {q["stock_code"]: q for q in quotes_list}
    
    result = []
    for item in items:
        quote = quotes.get(item.stock_code, {})
        result.append(WatchlistResponse(
            id=item.id,
            stock_code=item.stock_code,
            stock_name=item.stock_name,
            added_at=item.added_at,
            notes=item.notes,
            current_price=quote.get("current_price"),
            change_rate=quote.get("change_rate"),
            volume=quote.get("volume"),
            amount=quote.get("amount")
        ))
    
    return result


@router.delete("/watchlist/{stock_code}")
async def delete_watchlist(stock_code: str, db: Session = Depends(get_db)):
    """删除自选股"""
    item = db.query(Watchlist).filter(Watchlist.stock_code == stock_code).first()
    if not item:
        raise HTTPException(status_code=404, detail="自选股不存在")
    
    db.delete(item)
    db.commit()
    
    return {"message": "删除成功", "stock_code": stock_code}
