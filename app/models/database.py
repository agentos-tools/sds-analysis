"""
Database models and initialization
"""
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

BASE_DIR = "/home/mx/workspace/sds-analysis"
DB_PATH = os.path.join(BASE_DIR, "data", "sds_analysis.db")
SYNC_DATABASE_URL = f"sqlite:///{DB_PATH}"
DATABASE_URL = os.environ.get("DATABASE_URL", SYNC_DATABASE_URL)

engine = create_engine(SYNC_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Position(Base):
    """持仓记录"""
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    stock_code = Column(String(20), index=True, nullable=False)
    stock_name = Column(String(50), nullable=False)
    quantity = Column(Integer, nullable=False)  # 持有数量（股）
    available_quantity = Column(Integer, nullable=False)  # 可用数量
    avg_cost = Column(Float, nullable=False)  # 成本价（含买入费用）
    buy_price = Column(Float, nullable=False)  # 买入价
    buy_date = Column(DateTime, default=datetime.now)
    brokerage = Column(String(50), default="华西证券")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Watchlist(Base):
    """自选股"""
    __tablename__ = "watchlist"

    id = Column(Integer, primary_key=True, index=True)
    stock_code = Column(String(20), unique=True, index=True, nullable=False)
    stock_name = Column(String(50), nullable=False)
    added_at = Column(DateTime, default=datetime.now)
    notes = Column(Text, nullable=True)


class DailyAnalysis(Base):
    """每日分析结果"""
    __tablename__ = "daily_analysis"

    id = Column(Integer, primary_key=True, index=True)
    analysis_date = Column(DateTime, nullable=False, index=True)
    total_value = Column(Float, nullable=False)  # 总市值
    total_cost = Column(Float, nullable=False)  # 总成本
    daily_pnl = Column(Float, nullable=False)  # 当日盈亏
    daily_pnl_rate = Column(Float, nullable=False)  # 当日盈亏率
    position_changes = Column(Text, nullable=True)  # 持仓变化JSON
    operations = Column(Text, nullable=True)  # 操作总结JSON
    created_at = Column(DateTime, default=datetime.now)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
