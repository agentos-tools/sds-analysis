"""
Positions API -持仓管理
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.models.database import Position, get_db
from app.schemas.schemas import PositionCreate, PositionResponse, PositionListResponse, PnLResponse
from app.services.trading import TradingFees
from app.services.sds import SDSService, EastMoneyQuote

router = APIRouter()


@router.post("/positions", response_model=PositionResponse)
async def create_position(position: PositionCreate, db: Session = Depends(get_db)):
    """买入股票（创建持仓）"""
    # 验证数量必须是100的整数倍
    if position.quantity % 100 != 0:
        raise HTTPException(status_code=400, detail="买入数量必须是100股的整数倍")
    
    # 计算成本价
    cost_price = TradingFees.calculate_cost_price(
        position.stock_code, position.price, position.quantity, position.brokerage
    )
    
    # 创建持仓
    db_position = Position(
        stock_code=position.stock_code,
        stock_name=position.stock_name,
        quantity=position.quantity,
        available_quantity=position.quantity,
        avg_cost=cost_price,
        buy_price=position.price,
        brokerage=position.brokerage,
        buy_date=datetime.now()
    )
    
    db.add(db_position)
    db.commit()
    db.refresh(db_position)
    
    return db_position


@router.get("/positions", response_model=PositionListResponse)
async def get_positions(db: Session = Depends(get_db)):
    """获取持仓列表"""
    positions = db.query(Position).filter(Position.quantity > 0).all()
    
    # 获取实时行情
    stock_codes = [p.stock_code for p in positions]
    quotes = {}
    if stock_codes:
        quotes_list = EastMoneyQuote.get_realtime_quote(stock_codes)
        quotes = {q["stock_code"]: q for q in quotes_list}
    
    # 构建响应
    position_responses = []
    total_value = 0
    total_cost = 0
    
    for p in positions:
        current_price = quotes.get(p.stock_code, {}).get("current_price", p.buy_price)
        market_value = current_price * p.quantity
        cost = p.avg_cost * p.quantity
        floating_pnl = (current_price - p.avg_cost) * p.quantity
        pnl_rate = (current_price - p.avg_cost) / p.avg_cost * 100 if p.avg_cost > 0 else 0
        
        position_responses.append(PositionResponse(
            id=p.id,
            stock_code=p.stock_code,
            stock_name=p.stock_name,
            quantity=p.quantity,
            available_quantity=p.available_quantity,
            avg_cost=round(p.avg_cost, 3),
            buy_price=p.buy_price,
            buy_date=p.buy_date,
            brokerage=p.brokerage,
            current_price=round(current_price, 2),
            market_value=round(market_value, 2),
            floating_pnl=round(floating_pnl, 2),
            pnl_rate=round(pnl_rate, 2),
            created_at=p.created_at
        ))
        
        total_value += market_value
        total_cost += cost
    
    total_pnl = total_value - total_cost
    total_pnl_rate = total_pnl / total_cost * 100 if total_cost > 0 else 0
    
    return PositionListResponse(
        positions=position_responses,
        total_value=round(total_value, 2),
        total_cost=round(total_cost, 2),
        total_pnl=round(total_pnl, 2),
        total_pnl_rate=round(total_pnl_rate, 2)
    )


@router.get("/positions/pnl", response_model=PnLResponse)
async def get_positions_pnl(db: Session = Depends(get_db)):
    """获取实时盈亏"""
    positions = db.query(Position).filter(Position.quantity > 0).all()
    
    # 获取实时行情
    stock_codes = [p.stock_code for p in positions]
    quotes = {}
    if stock_codes:
        quotes_list = EastMoneyQuote.get_realtime_quote(stock_codes)
        quotes = {q["stock_code"]: q for q in quotes_list}
    
    position_responses = []
    total_value = 0
    total_cost = 0
    
    for p in positions:
        current_price = quotes.get(p.stock_code, {}).get("current_price", p.buy_price)
        market_value = current_price * p.quantity
        cost = p.avg_cost * p.quantity
        floating_pnl = (current_price - p.avg_cost) * p.quantity
        pnl_rate = (current_price - p.avg_cost) / p.avg_cost * 100 if p.avg_cost > 0 else 0
        
        position_responses.append(PositionResponse(
            id=p.id,
            stock_code=p.stock_code,
            stock_name=p.stock_name,
            quantity=p.quantity,
            available_quantity=p.available_quantity,
            avg_cost=round(p.avg_cost, 3),
            buy_price=p.buy_price,
            buy_date=p.buy_date,
            brokerage=p.brokerage,
            current_price=round(current_price, 2),
            market_value=round(market_value, 2),
            floating_pnl=round(floating_pnl, 2),
            pnl_rate=round(pnl_rate, 2),
            created_at=p.created_at
        ))
        
        total_value += market_value
        total_cost += cost
    
    total_pnl = total_value - total_cost
    total_pnl_rate = total_pnl / total_cost * 100 if total_cost > 0 else 0
    
    return PnLResponse(
        total_value=round(total_value, 2),
        total_cost=round(total_cost, 2),
        total_pnl=round(total_pnl, 2),
        total_pnl_rate=round(total_pnl_rate, 2),
        positions=position_responses
    )


@router.delete("/positions/{position_id}")
async def delete_position(position_id: int, sell_price: float = 0, db: Session = Depends(get_db)):
    """卖出/删除持仓"""
    position = db.query(Position).filter(Position.id == position_id).first()
    if not position:
        raise HTTPException(status_code=404, detail="持仓不存在")
    
    if sell_price > 0:
        # 计算实际盈亏
        pnl = TradingFees.calculate_profit_loss(
            position.avg_cost, sell_price, position.quantity,
            position.stock_code, position.brokerage
        )
        result = {
            "message": "卖出成功",
            "stock_code": position.stock_code,
            "stock_name": position.stock_name,
            "quantity": position.quantity,
            "sell_price": sell_price,
            "sell_amount": round(pnl["sell_amount"], 2),
            "sell_fees": round(pnl["sell_fees"], 2),
            "profit_loss": round(pnl["profit_loss"], 2),
            "profit_loss_rate": round(pnl["profit_loss_rate"], 2)
        }
    else:
        result = {
            "message": "持仓已清空",
            "stock_code": position.stock_code,
            "quantity": position.quantity
        }
    
    # 删除持仓记录
    db.delete(position)
    db.commit()
    
    return result
