# 缠论量化交易系统

基于缠论（Chan Theory）的全栈量化交易平台，支持K线处理、分型/笔/段/中枢识别、买卖点信号生成、策略回测及可视化管理。

## How to Run

### Docker 一键启动（推荐）

```bash
docker-compose up --build -d
```

启动后访问：
- 前端管理后台：http://localhost:8081
- 后端 API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/api/health

### 本地开发

**后端：**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**前端：**
```bash
cd frontend-admin
npm install
npm run dev
```

## Services

| 服务 | 端口 | 说明 |
|------|------|------|
| frontend-admin | 8081 | Vue 3 管理后台 |
| backend | 8000 | FastAPI 后端 API |

## 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |

## 题目内容

基于缠论（Chan Theory）构建一个用于波段交易的量化交易软件。核心模块包括：

1. **数据获取模块** — 获取历史及实时行情数据（日线、60分钟、30分钟等周期），数据源支持 AKShare、Yahoo Finance
2. **K线处理与分型识别模块** — K线清洗、包含关系处理、顶底分型识别
3. **笔、线段、中枢识别模块** — 笔识别（至少5根K线）、段识别（至少3笔）、中枢识别（3笔重叠区间）
4. **买卖点识别模块** — 第一、二、三类买卖点识别，基于MACD背驰判定
5. **策略回测与实盘交易模块** — 多周期数据对齐回测，输出收益率、最大回撤、胜率等指标
6. **用户界面/自选股管理模块** — Web管理后台，K线图表可视化缠论标注，自选股管理

技术栈：Python FastAPI 后端 + Vue 3 前端 + SQLite 数据库 + Docker 部署
