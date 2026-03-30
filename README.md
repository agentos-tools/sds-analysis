# SDS-Analysis - Stock Analysis Web Service

## 项目简介
股票模拟交易与分析系统，支持模拟买入、自选关注、K线展示、盈亏计算等功能。

## 技术栈
- **后端**: Python FastAPI
- **前端**: HTML + JavaScript + Chart.js
- **数据库**: SQLite
- **数据源**: SDS API (http://localhost:8000)

## 快速开始

### 本地开发
```bash
cd /home/mx/workspace/sds-analysis
uvicorn app.main:app --port 8080 --reload
```

### Docker 部署
```bash
docker-compose up -d
```

## 目录结构
```
sds-analysis/
├── app/
│   ├── api/           # API路由
│   ├── models/        # 数据库模型
│   ├── schemas/       # Pydantic模型
│   ├── services/      # 业务逻辑
│   └── main.py        # 应用入口
├── static/           # 前端静态文件
├── data/              # SQLite数据库
├── Dockerfile
└── docker-compose.yml
```

## API接口

### 持仓管理
- `POST /api/positions` - 买入股票
- `GET /api/positions` - 获取持仓列表
- `GET /api/positions/pnl` - 实时盈亏
- `DELETE /api/positions/{position_id}` - 卖出/删除持仓

### 自选股
- `POST /api/watchlist` - 添加自选
- `GET /api/watchlist` - 获取自选列表
- `DELETE /api/watchlist/{stock_code}` - 删除自选

### 股票查询
- `GET /api/stocks/search` - 搜索股票
- `GET /api/stocks/quote` - 实时行情

### K线数据
- `GET /api/charts/kline` - K线数据

### 每日分析
- `GET /api/analysis/daily` - 每日收盘分析

## 交易规则
- 交易单位：100股（1手）
- 费用计算：
  - 券商佣金：默认万2.5，最低5元
  - 过户费：沪市万0.1
  - 印花税：仅卖出时千1
  - 证管费：万分0.2
  - 经手费：万分0.487
