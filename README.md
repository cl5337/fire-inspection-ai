# 消防查验大模型

基于RAG技术的消防规范智能检索与查验辅助系统

## 项目概述

消防查验大模型是一个面向消防工程领域的智能化辅助系统，通过大语言模型与RAG（检索增强生成）技术，为消防规范条文检索、场景化查验清单生成、审验报告辅助生成等核心业务提供智能化支持。

## 核心功能

### 1. 条文语义检索
- 基于自然语言的消防规范条文检索
- 多路召回（语义向量 + 关键词 + 知识图谱）
- 智能重排序与答案生成
- 支持流式输出

### 2. 场景化查验清单生成
- 根据建筑类型和参数生成查验清单
- 覆盖五个维度：火灾危险性确认、总平面与防火间距、消防设施功能性查验、电气防爆与防雷、施工验收资料
- 提供查验内容、常见问题提示和关联条文依据

### 3. 审验报告辅助生成
- 根据查验记录生成审验意见书初稿
- 包含项目概况、查验依据、查验结论、存在问题及整改建议
- 明确标注"辅助参考，需人工复核"

### 4. 条文冲突检测
- 自动识别相关条文间的潜在冲突
- 提供优先级建议
- 基于"行业标准优于通用标准"等原则

## 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                        用户层 (User Layer)                   │
│                    Vue3 + Element Plus (Web)                │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      应用层 (Application Layer)              │
│              FastAPI + Pydantic + SQLAlchemy                │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                         AI层 (AI Layer)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ LLM Service  │  │ RAG Engine   │  │ Prompt Mgmt  │      │
│  │ (通义/KIMI)  │  │ (Qdrant)     │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                       数据层 (Data Layer)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   MySQL      │  │   Qdrant     │  │    Redis     │      │
│  │ (条文元数据) │  │ (向量检索)   │  │   (缓存)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose
- MySQL 8.0
- Qdrant

### 1. 克隆项目

```bash
git clone <repository-url>
cd fire-inspection-ai
```

### 2. 配置环境变量

```bash
cp backend/.env.example backend/.env
# 编辑 backend/.env，配置数据库和API密钥
```

### 3. Docker Compose 启动

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

服务启动后：
- 前端：http://localhost:3000
- 后端API：http://localhost:8000
- API文档：http://localhost:8000/docs

### 4. 本地开发

#### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload
```

#### 前端

```bash
cd frontend
npm install
npm run dev
```

## 项目结构

```
fire-inspection-ai/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据库模型
│   │   ├── services/       # 业务服务
│   │   ├── utils/          # 工具函数
│   │   └── main.py         # 应用入口
│   ├── requirements.txt    # Python依赖
│   └── Dockerfile          # 后端Dockerfile
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── api/           # API接口
│   │   ├── components/    # 组件
│   │   ├── router/        # 路由配置
│   │   ├── views/         # 页面视图
│   │   └── App.vue        # 根组件
│   ├── package.json       # Node依赖
│   └── Dockerfile         # 前端Dockerfile
├── database/              # 数据库脚本
│   └── init.sql          # 初始化脚本
├── docker-compose.yml     # Docker编排
└── README.md             # 项目说明
```

## API接口

### 条文检索

```http
POST /api/v1/clauses/search
Content-Type: application/json

{
  "query": "石油化工企业防火间距要求",
  "code_id": "GB50160",
  "top_k": 5
}
```

### 查验清单生成

```http
POST /api/v1/inspection/list
Content-Type: application/json

{
  "building_type": "石油化工工厂",
  "fire_risk_category": "甲类",
  "equipment_type": "常减压装置",
  "tank_volume": "1000m³",
  "fire_facilities": "消火栓系统、泡沫灭火系统"
}
```

### 审验报告生成

```http
POST /api/v1/inspection/report
Content-Type: application/json

{
  "project_name": "某石化项目",
  "building_type": "石油化工工厂",
  "fire_risk_category": "甲类",
  "inspection_records": [...]
}
```

## 性能指标

| 指标 | 目标值 |
|------|--------|
| 条文检索召回率 | > 85% |
| 条文检索准确率 | > 90% |
| 平均响应延迟(P95) | < 3秒 |
| 查验清单生成时间 | < 10秒 |
| 系统可用性 | > 99.5% |

## 技术选型

| 层级 | 技术 | 选型理由 |
|------|------|----------|
| 前端 | Vue3 + Element Plus | 快速开发、组件丰富 |
| 后端 | Python FastAPI | 高性能、异步支持、LLM集成友好 |
| 大模型 | 通义千问 / KIMI | 合规性好、成本适中 |
| 向量数据库 | Qdrant | 开源、可私有化部署 |
| 关系数据库 | MySQL 8.0 | 成熟稳定、生态丰富 |
| 缓存 | Redis | 高性能缓存 |

## 迭代规划

### V1.0 (MVP) - 0-9个月
- [x] 条文语义检索
- [x] 场景化查验清单生成
- [x] 审验报告辅助生成
- [x] 条文冲突检测

### V2.0 - 10-12个月
- [ ] 模型微调（LoRA）
- [ ] 增强条文冲突检测准确性
- [ ] 扩展支持更多建筑类型
- [ ] 历史案例库集成

### V3.0 - 次年规划
- [ ] 移动端应用
- [ ] 多人协同查验
- [ ] 数据分析与可视化
- [ ] 智能推荐系统

## 安全与合规

- **数据安全**：HTTPS全链路加密，用户数据隔离存储
- **模型输出**：页面强制标注"辅助参考，不替代专业判断"
- **规范版权**：确保数据来源合规，禁止存储未授权PDF
- **审计日志**：完整记录关键操作以备审计

## 免责声明

本系统输出结果仅供技术参考，不替代专业审验人员的最终判断，不提供法律层面的责任判定。

## 许可证

[MIT License](LICENSE)

## 联系方式

如有问题或建议，欢迎提交 Issue 或 Pull Request。
