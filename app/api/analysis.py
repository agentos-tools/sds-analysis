"""
Analysis API - 每日收盘分析
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import Optional

from app.models.database import Position, DailyAnalysis, get_db
from app.schemas.schemas import DailyAnalysisResponse
from app.services.sds import EastMoneyQuote

router = APIRouter()


@router.get("/analysis/daily", response_model=DailyAnalysisResponse)
async def get_daily_analysis(
    analysis_date: Optional[str] = Query(None, description="分析日期 YYYY-MM-DD"),
    db: Session = Depends(get_db)
):
    """获取每日收盘分析"""
    if not analysis_date:
        analysis_date = date.today().strftime("%Y-%m-%d")
    
    # 尝试获取已有的分析记录
    existing = db.query(DailyAnalysis).filter(
        DailyAnalysis.analysis_date == analysis_date
    ).first()
    
    if existing:
        return DailyAnalysisResponse(
            analysis_date=existing.analysis_date,
            total_value=existing.total_value,
            total_cost=existing.total_cost,
            daily_pnl=existing.daily_pnl,
            daily_pnl_rate=existing.daily_pnl_rate,
            position_changes=existing.position_changes,
            operations=existing.operations
        )
    
    # 计算当日分析
    positions = db.query(Position).filter(Position.quantity > 0).all()
    
    stock_codes = [p.stock_code for p in positions]
    quotes = {}
    if stock_codes:
        quotes_list = EastMoneyQuote.get_realtime_quote(stock_codes)
        quotes = {q["stock_code"]: q for q in quotes_list}
    
    total_value = 0
    total_cost = 0
    
    for p in positions:
        current_price = quotes.get(p.stock_code, {}).get("current_price", p.buy_price)
        total_value += current_price * p.quantity
        total_cost += p.avg_cost * p.quantity
    
    daily_pnl = total_value - total_cost
    daily_pnl_rate = daily_pnl / total_cost * 100 if total_cost > 0 else 0
    
    return DailyAnalysisResponse(
        analysis_date=datetime.now(),
        total_value=round(total_value, 2),
        total_cost=round(total_cost, 2),
        daily_pnl=round(daily_pnl, 2),
        daily_pnl_rate=round(daily_pnl_rate, 2)
    )


@router.post("/analysis/daily")
async def save_daily_analysis(
    analysis_date: str = Query(..., description="分析日期 YYYY-MM-DD"),
    db: Session = Depends(get_db)
):
    """保存每日分析到数据库"""
    positions = db.query(Position).filter(Position.quantity > 0).all()
    
    stock_codes = [p.stock_code for p in positions]
    quotes = {}
    if stock_codes:
        quotes_list = EastMoneyQuote.get_realtime_quote(stock_codes)
        quotes = {q["stock_code"]: q for q in quotes_list}
    
    total_value = 0
    total_cost = 0
    position_changes = []
    
    for p in positions:
        current_price = quotes.get(p.stock_code, {}).get("current_price", p.buy_price)
        market_value = current_price * p.quantity
        cost = p.avg_cost * p.quantity
        floating_pnl = (current_price - p.avg_cost) * p.quantity
        
        total_value += market_value
        total_cost += cost
        
        position_changes.append({
            "stock_code": p.stock_code,
            "stock_name": p.stock_name,
            "quantity": p.quantity,
            "current_price": round(current_price, 2),
            "market_value": round(market_value, 2),
            "cost": round(cost, 2),
            "floating_pnl": round(floating_pnl, 2)
        })
    
    daily_pnl = total_value - total_cost
    daily_pnl_rate = daily_pnl / total_cost * 100 if total_cost > 0 else 0
    
    # 保存或更新分析记录
    existing = db.query(DailyAnalysis).filter(
        DailyAnalysis.analysis_date == analysis_date
    ).first()
    
    if existing:
        existing.total_value = total_value
        existing.total_cost = total_cost
        existing.daily_pnl = daily_pnl
        existing.daily_pnl_rate = daily_pnl_rate
        existing.position_changes = str(position_changes)
    else:
        analysis = DailyAnalysis(
            analysis_date=analysis_date,
            total_value=total_value,
            total_cost=total_cost,
            daily_pnl=daily_pnl,
            daily_pnl_rate=daily_pnl_rate,
            position_changes=str(position_changes)
        )
        db.add(analysis)
    
    db.commit()
    
    return {
        "message": "分析已保存",
        "analysis_date": analysis_date,
        "total_value": round(total_value, 2),
        "total_cost": round(total_cost, 2),
        "daily_pnl": round(daily_pnl, 2),
        "daily_pnl_rate": round(daily_pnl_rate, 2)
    }
