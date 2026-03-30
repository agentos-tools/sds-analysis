"""
Trading service - fee calculation and trading logic
"""
from typing import Dict, Optional

# 证券公司费率配置
BROKERAGES: Dict[str, Dict] = {
    "华西证券": {"commission": 0.00025, "min_commission": 5},  # 万2.5，最低5元
    "中信证券": {"commission": 0.0003, "min_commission": 5},   # 万3，最低5元
    "国泰君安": {"commission": 0.00025, "min_commission": 5},  # 万2.5，最低5元
    "招商证券": {"commission": 0.0002, "min_commission": 5},   # 万2，最低5元
}

# 交易费用规则
class TradingFees:
    """交易费用计算器"""
    
    # 过户费（双向）
    TRANSFER_FEE_RATE = 0.0001  # 沪市万0.1，深市不收
    
    # 印花税（仅卖出）
    STAMP_TAX_RATE = 0.001  # 千1
    
    # 证管费（双向）
    REGULATORY_FEE = 0.00002  # 万分之0.2
    
    # 经手费（双向）
    HANDLING_FEE = 0.0000487  # 万分之0.487
    
    @classmethod
    def is_shanghai(cls, stock_code: str) -> bool:
        """判断是否为沪市股票"""
        return stock_code.startswith(("6", "9", "5"))
    
    @classmethod
    def calculate_buy_fees(cls, stock_code: str, price: float, quantity: int, 
                           brokerage: str = "华西证券") -> Dict[str, float]:
        """
        计算买入费用
        返回各项费用明细和总费用
        """
        amount = price * quantity
        
        # 获取券商佣金率
        broker_config = BROKERAGES.get(brokerage, BROKERAGES["华西证券"])
        commission_rate = broker_config["commission"]
        min_commission = broker_config["min_commission"]
        
        # 券商佣金（双向收取，实际买入和卖出各算一次）
        commission = max(amount * commission_rate, min_commission)
        
        # 过户费（仅沪市）
        transfer_fee = amount * cls.TRANSFER_FEE_RATE if cls.is_shanghai(stock_code) else 0
        
        # 证管费（双向收取，这里计算买入部分）
        regulatory_fee = amount * cls.REGULATORY_FEE
        
        # 经手费（双向收取，这里计算买入部分）
        handling_fee = amount * cls.HANDLING_FEE
        
        # 买入总费用
        total_fees = commission + transfer_fee + regulatory_fee + handling_fee
        
        return {
            "amount": amount,  # 成交金额
            "commission": commission,  # 券商佣金
            "transfer_fee": transfer_fee,  # 过户费
            "regulatory_fee": regulatory_fee,  # 证管费
            "handling_fee": handling_fee,  # 经手费
            "total_fees": total_fees,  # 总费用
        }
    
    @classmethod
    def calculate_sell_fees(cls, stock_code: str, price: float, quantity: int,
                            brokerage: str = "华西证券") -> Dict[str, float]:
        """
        计算卖出费用
        返回各项费用明细和总费用（包含印花税）
        """
        amount = price * quantity
        
        # 获取券商佣金率
        broker_config = BROKERAGES.get(brokerage, BROKERAGES["华西证券"])
        commission_rate = broker_config["commission"]
        min_commission = broker_config["min_commission"]
        
        # 券商佣金
        commission = max(amount * commission_rate, min_commission)
        
        # 过户费（仅沪市）
        transfer_fee = amount * cls.TRANSFER_FEE_RATE if cls.is_shanghai(stock_code) else 0
        
        # 印花税（仅卖出）
        stamp_tax = amount * cls.STAMP_TAX_RATE
        
        # 证管费
        regulatory_fee = amount * cls.REGULATORY_FEE
        
        # 经手费
        handling_fee = amount * cls.HANDLING_FEE
        
        # 卖出总费用
        total_fees = commission + transfer_fee + stamp_tax + regulatory_fee + handling_fee
        
        return {
            "amount": amount,  # 成交金额
            "commission": commission,  # 券商佣金
            "transfer_fee": transfer_fee,  # 过户费
            "stamp_tax": stamp_tax,  # 印花税
            "regulatory_fee": regulatory_fee,  # 证管费
            "handling_fee": handling_fee,  # 经手费
            "total_fees": total_fees,  # 总费用
        }
    
    @classmethod
    def calculate_cost_price(cls, stock_code: str, buy_price: float, quantity: int,
                             brokerage: str = "华西证券") -> float:
        """
        计算包含买入费用的成本价
        """
        fees = cls.calculate_buy_fees(stock_code, buy_price, quantity, brokerage)
        total_cost = fees["amount"] + fees["total_fees"]
        return total_cost / quantity
    
    @classmethod
    def calculate_profit_loss(cls, position_avg_cost: float, current_price: float,
                               quantity: int, stock_code: str, brokerage: str = "华西证券") -> Dict[str, float]:
        """
        计算卖出时的实际盈亏（含所有费用）
        """
        # 卖出金额
        sell_amount = current_price * quantity
        
        # 卖出费用
        sell_fees = cls.calculate_sell_fees(stock_code, current_price, quantity, brokerage)
        
        # 买入成本（含费用）
        buy_cost = position_avg_cost * quantity
        
        # 实际盈亏 = 卖出金额 - 卖出费用 - 买入成本
        profit_loss = sell_amount - sell_fees["total_fees"] - buy_cost
        
        return {
            "sell_amount": sell_amount,
            "sell_fees": sell_fees["total_fees"],
            "buy_cost": buy_cost,
            "profit_loss": profit_loss,
            "profit_loss_rate": profit_loss / buy_cost * 100 if buy_cost > 0 else 0,
        }


def get_brokerages() -> Dict[str, Dict]:
    """获取所有证券公司费率"""
    return BROKERAGES
