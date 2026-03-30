"""
SDS API service - interacting with SDS stock data API
"""
import httpx
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)

SDS_BASE_URL = "http://localhost:8000"


class SDSService:
    """SDS API 服务"""
    
    @staticmethod
    async def health_check() -> bool:
        """健康检查"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{SDS_BASE_URL}/health")
                return resp.status_code == 200
        except Exception as e:
            logger.error(f"SDS health check failed: {e}")
            return False
    
    @staticmethod
    async def get_stock_list(limit: int = 5000) -> List[Dict]:
        """获取股票列表"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{SDS_BASE_URL}/api/v1/stocks", params={"limit": limit})
                if resp.status_code == 200:
                    return resp.json().get("stocks", [])
                return []
        except Exception as e:
            logger.error(f"Failed to get stock list: {e}")
            return []
    
    @staticmethod
    async def search_stocks(keyword: str) -> List[Dict]:
        """搜索股票"""
        try:
            stocks = await SDSService.get_stock_list(limit=5000)
            keyword = keyword.upper()
            return [
                s for s in stocks
                if keyword in s.get("stock_code", "").upper() 
                or keyword in s.get("stock_name", "").upper()
            ][:50]  # 限制返回50条
        except Exception as e:
            logger.error(f"Failed to search stocks: {e}")
            return []
    
    @staticmethod
    async def get_bars(stock_code: str, start_date: str, end_date: str, 
                       limit: int = 1000) -> List[Dict]:
        """获取K线数据"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{SDS_BASE_URL}/api/v1/bars/query",
                    params={
                        "stock_code": stock_code,
                        "start_date": start_date,
                        "end_date": end_date,
                        "limit": limit
                    }
                )
                if resp.status_code == 200:
                    return resp.json().get("bars", [])
                return []
        except Exception as e:
            logger.error(f"Failed to get bars: {e}")
            return []
    
    @staticmethod
    async def get_5min_bars(stock_code: str, start_date: str, 
                            end_date: str) -> List[Dict]:
        """获取5分钟K线数据"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{SDS_BASE_URL}/api/v1/bars/5min",
                    params={
                        "stock_code": stock_code,
                        "start_date": start_date,
                        "end_date": end_date
                    }
                )
                if resp.status_code == 200:
                    return resp.json().get("bars", [])
                return []
        except Exception as e:
            logger.error(f"Failed to get 5min bars: {e}")
            return []
    
    @staticmethod
    async def get_quote(stock_code: str) -> Optional[Dict]:
        """获取实时行情（通过SDS或其他渠道）"""
        # 尝试从SDS获取最新价格
        try:
            # 获取今日K线数据
            from datetime import datetime, timedelta
            today = datetime.now().strftime("%Y-%m-%d")
            bars = await SDSService.get_bars(stock_code, today, today, limit=1)
            if bars:
                bar = bars[-1]
                return {
                    "stock_code": stock_code,
                    "current_price": bar.get("close", 0),
                    "open": bar.get("open", 0),
                    "high": bar.get("high", 0),
                    "low": bar.get("low", 0),
                    "volume": bar.get("volume", 0),
                    "change_rate": 0,
                    "change_amount": 0,
                }
        except Exception as e:
            logger.error(f"Failed to get quote from SDS: {e}")
        
        return None


# 东方财富实时行情（备用方案）
class EastMoneyQuote:
    """东方财富实时行情服务"""
    
    @staticmethod
    def get_realtime_quote(stock_codes: List[str]) -> List[Dict]:
        """
        获取实时行情
        stock_codes: 如 ["000001.SZ", "600000.SH"]
        """
        if not stock_codes:
            return []
        
        # 转换代码格式
        symbols = []
        for code in stock_codes:
            if code.endswith(".SH"):
                symbols.append(f"sh{code[:-3]}")
            elif code.endswith(".SZ"):
                symbols.append(f"sz{code[:-3]}")
            else:
                symbols.append(code)
        
        try:
            import requests
            url = "http://push2.eastmoney.com/api/qt/ulist.np/get"
            params = {
                "fltt": 2,
                "invt": 2,
                "fields": "f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,f25,f22,f11,f62,f128,f136,f115,f152",
                "secids": ",".join(symbols)
            }
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            resp = requests.get(url, params=params, headers=headers, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                stocks = []
                for item in data.get("data", {}).get("diff", []):
                    stocks.append({
                        "stock_code": f"{item.get('f12')}.{'SH' if str(item.get('f13')) == '1' else 'SZ'}",
                        "stock_name": item.get('f14', ''),
                        "current_price": item.get('f2', 0),
                        "change_rate": item.get('f3', 0),
                        "change_amount": item.get('f4', 0),
                        "open": item.get('f17', 0),
                        "high": item.get('f15', 0),
                        "low": item.get('f16', 0),
                        "volume": item.get('f5', 0),
                        "amount": item.get('f6', 0),
                    })
                return stocks
        except Exception as e:
            logger.error(f"Failed to get quote from EastMoney: {e}")
        
        return []
