# E-commerce AI Agent

一个可直接运行的电商 AI Agent Demo，用于演示商品问答、智能推荐、营销文案生成、订单查询、客服问答、本地 Web、Admin 页面和本地 API 服务等能力。

## 当前已完成

当前项目已创建在 `D:/ecommerce-ai-agent`，并包含：

- `README.md`：项目说明
- `data/products.json`：示例商品数据
- `data/orders.json`：示例订单数据
- `logs/interactions.jsonl`：交互日志输出
- `sessions/`：会话记录目录
- `src/agent.py`：共享业务逻辑
- `src/llm.py`：大模型调用适配层
- `src/session_store.py`：会话存储
- `src/logger.py`：交互日志
- `src/main.py`：命令行 Demo
- `src/web.py`：本地 Web Demo + Admin 页面
- `src/api.py`：本地 JSON API 服务
- `run.bat`：CLI 启动脚本
- `run-web.bat`：Web 启动脚本
- `run-api.bat`：API 启动脚本

## 项目目标

本项目用于构建一个电商 AI Agent，核心目标包括：

- 商品咨询：回答商品参数、库存、价格、适用场景等问题
- 智能导购：根据用户需求推荐合适商品
- 订单辅助：处理订单状态查询、售后流程说明、物流问答
- 营销运营：生成商品标题、卖点、详情页文案、活动话术
- 数据洞察：辅助分析销售、转化、复购等业务指标

## 当前 Demo 能力

### 1. 商品问答 / 搜索
输入商品关键词或自然语言问题，程序会从示例商品库中匹配相关商品并输出结果。

### 2. 智能推荐
根据用户需求返回推荐商品，支持简单预算识别，例如 `3000元以内 学生 办公`。

### 3. 营销文案生成
根据匹配到的商品自动生成标题、卖点和详情文案。

- 未配置模型时：走本地规则生成
- 配置模型后：优先走外部大模型生成

### 4. 订单查询
支持按订单号查询订单状态、商品、金额、物流公司和运单号。

示例订单号：
- `ORD20260428001`
- `ORD20260428002`
- `ORD20260428003`

### 5. 客服问答
支持基础客服场景：
- 退款
- 退货
- 发票
- 物流
- 支付

### 6. 本地 Web 页面
支持浏览器交互，提供商品、推荐、营销、订单、客服等操作。

### 7. Admin 页面
支持本地查看：
- 商品总数
- 订单总数
- 总销售额
- 已发货 / 待发货 / 已签收统计
- 最近会话记录

访问地址：

```text
http://127.0.0.1:8000/admin
```

### 8. 本地 JSON API 服务
支持通过 HTTP 接口调用商品、推荐、营销、客服和订单能力。

### 9. 会话记录与日志
当前已经支持：
- 自动生成会话 ID
- 保存交互上下文到 `sessions/`
- 保存调用日志到 `logs/interactions.jsonl`

## 当前目录结构

```text
D:/ecommerce-ai-agent
├─ README.md
├─ run.bat
├─ run-web.bat
├─ run-api.bat
├─ data/
│  ├─ products.json
│  └─ orders.json
├─ logs/
│  └─ interactions.jsonl
├─ sessions/
└─ src/
   ├─ agent.py
   ├─ api.py
   ├─ llm.py
   ├─ logger.py
   ├─ main.py
   ├─ session_store.py
   └─ web.py
```

## 运行方式

### 方式 1：运行命令行版本

```bash
python src/main.py
```

### 方式 2：运行 Web 版本

```bash
python src/web.py
```

访问：

```text
http://127.0.0.1:8000
```

Admin：

```text
http://127.0.0.1:8000/admin
```

### 方式 3：运行 API 版本

```bash
python src/api.py
```

访问：

```text
http://127.0.0.1:8001
```

## API 示例

### 获取商品列表

```bash
curl http://127.0.0.1:8001/api/products
```

### 商品搜索

```bash
curl -X POST http://127.0.0.1:8001/api/search -H "Content-Type: application/json" -d '{"query":"耳机 运动"}'
```

### 商品推荐

```bash
curl -X POST http://127.0.0.1:8001/api/recommend -H "Content-Type: application/json" -d '{"query":"3000元以内 学生 办公"}'
```

### 营销文案

```bash
curl -X POST http://127.0.0.1:8001/api/marketing -H "Content-Type: application/json" -d '{"query":"咖啡机"}'
```

### 客服问答

```bash
curl -X POST http://127.0.0.1:8001/api/service -H "Content-Type: application/json" -d '{"query":"退款"}'
```

### 订单查询

```bash
curl "http://127.0.0.1:8001/api/orders?order_id=ORD20260428001"
```

## 大模型配置

如果你要接入真实大模型接口，可设置环境变量：

```bash
export ECOM_AI_API_URL="你的接口地址"
export ECOM_AI_API_KEY="你的API Key"
export ECOM_AI_MODEL="你的模型名"
```

Windows 环境也可以在终端里临时设置后再启动。

如果未配置，系统会自动退回本地规则逻辑，不影响运行。

## 已完成的改进

当前已经完成：

1. 抽离共享逻辑到 `src/agent.py`
2. 增加预算识别能力
3. 增加本地浏览器版 Web 界面
4. 增加订单查询模块
5. 增加客服问答模块
6. 增加本地 JSON API 服务
7. 增加大模型调用适配层
8. 增加会话记录能力
9. 增加交互日志记录
10. 增加 Admin 管理页面
11. 增加 API / Web / CLI 启动脚本
12. 更新 README 运行说明

## 后续可继续完善方向

接下来还可以继续补：

1. 改造成 FastAPI 服务
2. 接入真实数据库
3. 增加用户登录与权限
4. 增加商品管理后台
5. 增加运营分析图表
6. 增加 RAG 知识库检索
