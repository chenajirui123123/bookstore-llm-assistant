# 书城管理系统 · 接入大模型的智能推荐与检索

基于 Flask 的图书商城课程项目，在传统商城功能（登录注册、图书管理、购物车、订单/评价、库存流水）之上，接入 OpenAI Chat Completions API 实现**智能推荐**、**自然语言检索**和**对话式导购助手**。

## 功能概览

**基础商城**
- 用户注册 / 登录 / 资料修改，管理员与普通用户分权（Flask-Login）
- 图书增删改查、分类标签、关键词搜索
- 购物车、用户评价
- 库存管理：入库、扣减、历史流水

**大模型应用**
| 模块 | 说明 |
|---|---|
| 智能推荐 `/recommend` `/api/recommend` | 按参考书籍 / 类别构造 Prompt，要求模型返回 JSON 推荐列表，再模糊匹配回数据库真实书目；数量不足时补齐 |
| 智能检索 `/search` `/api/search` | 用 Prompt 让模型把自然语言查询抽成 `titles / authors / categories / keywords` 四类实体，代码据此动态拼装 SQLAlchemy 多条件查询（字段内 OR、字段间 AND） |
| 对话助手 `/ai_assistant/` | 关键词意图路由（推荐 / 搜索 / 价格 / 库存 / 问候 / 帮助），保留最近 10 条上下文，前端为对话气泡界面 |
| 异常降级 | 模型返回非法 JSON 或 API 调用异常时，分别回退到数据库查询，保证页面和接口可用 |

## 技术栈

- **后端**：Python、Flask、Flask-SQLAlchemy、Flask-Login、SQLite
- **大模型**：OpenAI API（`openai>=1.0` SDK），`response_format={"type":"json_object"}` 结构化输出，推荐 `temperature=0.7`、检索 `temperature=0.3`
- **前端**：Jinja2 模板、原生 HTML / CSS（`static/style.css`）

## 快速开始

```bash
# 1. 安装依赖（建议使用虚拟环境）
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
#    编辑 .env，填入 OPENAI_API_KEY

# 3. 启动
python app.py
```

访问 http://127.0.0.1:5000 。首次启动会用 `db.create_all()` 自动建表；数据库文件为空，请先注册账号，并在「添加图书」中录入几本书，推荐/检索功能即可生效。未配置 API Key 时，商城基础功能仍可使用，推荐与检索会走数据库回退逻辑。

## 项目结构

```
bookstore-llm-assistant/
├── app.py                     # 应用入口：蓝图注册、登录管理、LLM 服务初始化
├── config/config.py           # 从环境变量读取配置
├── models/                    # Book / User / CartItem / Comment / Inventory
├── services/llm_service.py    # 大模型封装：推荐、智能检索、JSON 解析与降级
├── views/                     # 各功能蓝图（含 llm_views / ai_assistant_views）
├── templates/                 # Jinja2 页面
├── static/style.css
├── test_inventory.py          # 库存模块自测脚本
├── quick_add_inventory.py     # 快速入库辅助脚本
└── screenshots/               # 运行截图
```

## 截图

| 首页 | AI 助手 |
|---|---|
| ![首页](screenshots/书城%20.png) | ![AI 助手](screenshots/AI小助手.png) |

| 智能搜索 | 库存管理 |
|---|---|
| ![搜索](screenshots/搜索.png) | ![库存](screenshots/库存功能.png) |

更多界面见 `screenshots/`（登录、注册、购物车、评价、添加/编辑图书、用户管理）。

## 已知局限

- 对话助手目前是关键词路由的规则实现，尚未把推荐/搜索/价格/库存封装为工具交给模型调用（Function Calling / Tool Use）。
- 推荐接口期望模型返回 `{"books": [...]}` 结构，若模型直接返回数组会触发回退逻辑。
- 对话历史保存在进程内全局列表，多用户并发时会串话，生产化需改为按会话存储。
