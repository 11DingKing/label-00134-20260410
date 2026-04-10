# 缠论量化交易系统 - 开发轨迹

## 项目概述

基于缠论（Chan Theory）的全栈量化交易平台，采用 Python FastAPI 后端 + Vue 3 前端架构，支持 Docker 一键部署。

## 开发进度

### 已完成任务

| 任务编号 | 任务名称 | 状态 |
|---------|---------|------|
| 1.1 | 创建后端项目结构和基础配置 | ✅ 完成 |
| 1.2 | 创建前端项目结构 | ✅ 完成 |
| 1.3 | 创建Docker和部署配置文件 | ✅ 完成 |
| 2.1-2.3 | 缠论核心数据模型与序列化 | ✅ 完成 |
| 3.1-3.3 | K线处理与包含合并 | ✅ 完成 |
| 4.1-4.3 | 分型识别 | ✅ 完成 |
| 5.1-5.3 | 笔识别 | ✅ 完成 |
| 6 | Checkpoint - Phase 1 核心验证 | ✅ 完成 |
| 7.1-7.2 | 段识别 | ✅ 完成 |
| 8.1-8.3 | 中枢识别 | ✅ 完成 |
| 9.1-9.2 | MACD计算与背驰判定 | ✅ 完成 |
| 10.1-10.4 | 买卖点识别 | ✅ 完成 |
| 11.1-11.3 | 多级别联立 | ✅ 完成 |
| 12 | Checkpoint - 缠论引擎完整验证 | ✅ 完成 |
| 13.1-13.2 | 数据库实体与映射层 | ✅ 完成 |
| 14.1-14.3 | 数据采集模块 | ✅ 完成 |
| 15.1-15.4 | 后端服务层与中间件 | ✅ 完成 |
| 16.1-16.3 | 后端API控制器层 | ✅ 完成 |
| 17.1-17.3 | 回测引擎 | ✅ 完成 |
| 18 | Checkpoint - 后端完整验证 | ✅ 完成 |
| 19.1-19.8 | 前端管理后台 | ✅ 完成 |
| 20.1-20.2 | 最终集成与部署验证 | ✅ 完成 |
| 21 | Final Checkpoint - 全系统验证 | ✅ 完成 |

### 测试统计

- 总测试数：384
- 通过率：100%

## 项目结构

```
chan-theory-quant-trading/
├── backend/                    # Python FastAPI 后端
│   ├── app/
│   │   ├── chan/              # 缠论核心引擎
│   │   │   ├── models.py      # 数据模型
│   │   │   ├── serializer.py  # 序列化
│   │   │   ├── kline_processor.py  # K线处理
│   │   │   ├── fractal_detector.py # 分型识别
│   │   │   ├── bi_detector.py      # 笔识别
│   │   │   ├── duan_detector.py    # 段识别
│   │   │   ├── zhongshu_detector.py # 中枢识别
│   │   │   ├── macd.py             # MACD计算
│   │   │   ├── signal_detector.py  # 买卖点识别
│   │   │   └── multi_level.py      # 多级别联立
│   │   ├── controllers/       # API控制器
│   │   ├── services/          # 业务逻辑层
│   │   ├── mappers/           # 数据映射层
│   │   ├── entities/          # 数据库实体
│   │   ├── data/              # 数据采集
│   │   ├── backtest/          # 回测引擎
│   │   ├── middleware/        # 中间件
│   │   └── utils/             # 工具类
│   ├── tests/                 # 测试文件
│   ├── requirements.txt
│   └── Dockerfile
├── frontend-admin/            # Vue 3 管理后台
│   ├── src/
│   │   ├── api/              # API层
│   │   ├── stores/           # Pinia Store
│   │   ├── views/            # 页面
│   │   ├── components/       # 组件
│   │   └── router/           # 路由
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 核心模块说明

### 1. 缠论数据模型 (models.py)

定义了缠论分析的核心数据结构：
- `Direction` - 方向枚举（UP/DOWN）
- `FractalType` - 分型类型（TOP/BOTTOM）
- `SignalType` - 信号类型（BUY_1/2/3, SELL_1/2/3）
- `RawCandle` - 原始K线
- `MergedCandle` - 合并K线
- `Fractal` - 分型
- `Bi` - 笔
- `Duan` - 段
- `Zhongshu` - 中枢
- `Signal` - 交易信号

### 2. K线处理器 (kline_processor.py)

- `clean()` - 清洗K线数据（过滤停牌、标记涨跌停、移除异常值）
- `merge()` - 包含处理（上升趋势取高高，下降趋势取低低）

### 3. 分型识别器 (fractal_detector.py)

- `detect()` - 滑动窗口识别顶底分型
- `detect_incremental()` - 增量识别新分型

### 4. 笔识别器 (bi_detector.py)

- `detect()` - 连接相邻异类型分型形成笔
- `update()` - 动态更新笔列表
- 处理连续同类型分型（顶取最高，底取最低）

### 5. 段识别器 (duan_detector.py)

- `detect()` - 识别至少3笔组成的段
- 使用特征序列分型方法确认段的成立

### 6. 中枢识别器 (zhongshu_detector.py)

- `detect()` - 滑动窗口取连续3笔计算重叠区间
- `classify_trend()` - 识别趋势中枢序列

### 7. MACD计算 (macd.py)

- `calculate_ema()` - 指数移动平均
- `calculate_macd()` - DIF/DEA/MACD柱状图
- `calculate_macd_area()` - MACD面积（用于背驰判定）

### 8. 买卖点识别器 (signal_detector.py)

- `detect_buy_1()` - 第一类买点（底背驰）
- `detect_buy_2()` - 第二类买点（回调不创新低）
- `detect_buy_3()` - 第三类买点（突破中枢后回调不进入）
- 对应的卖点识别方法

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端框架 | FastAPI |
| 数据处理 | Pandas / NumPy |
| 数据库 | SQLite / MySQL (SQLAlchemy ORM) |
| 前端框架 | Vue 3 + Vite + TypeScript |
| 状态管理 | Pinia |
| 图表库 | ECharts |
| UI框架 | Element Plus |
| 容器化 | Docker + Docker Compose |
| 测试 | pytest + Hypothesis |

## 运行方式

### Docker 一键启动
```bash
docker-compose up --build -d
```

### 本地开发
```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend-admin
npm install
npm run dev
```

## 访问地址

- 前端管理后台：http://localhost:8081
- 后端 API 文档：http://localhost:8000/docs
