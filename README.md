# 新闻资讯应用

一个前后端分离的移动端新闻资讯网站，提供新闻浏览、分类筛选、用户登录注册、收藏、浏览历史、个人资料和 AI 对话功能。

## 技术栈

### 前端

- Vue 3
- Vite
- Vue Router
- Pinia
- Vant 4
- Axios
- Vue I18n
- marked + DOMPurify

### 后端

- Python 3.10+
- FastAPI
- Uvicorn
- SQLAlchemy 2（异步）
- aiomysql
- Pydantic 2
- Passlib + bcrypt
- Redis

### 数据服务

- MySQL 8.4
- Redis 7
- Docker Compose（可选）

## 项目结构

```text
toutiao/
├── toutiao-frontend/       # Vue 前端
│   ├── src/
│   │   ├── components/     # 通用组件
│   │   ├── views/          # 页面
│   │   ├── store/          # Pinia 状态
│   │   ├── router/         # 路由
│   │   ├── i18n/           # 国际化
│   │   └── config/api.js   # 前端 API 配置
│   └── package.json
└── toutiao_backend/        # FastAPI 后端
    ├── routers/            # API 路由
    ├── crud/               # 数据操作
    ├── models/             # SQLAlchemy 模型
    ├── schemas/            # Pydantic 模式
    ├── utils/              # 鉴权、异常与响应工具
    ├── cache/              # 新闻缓存逻辑
    ├── config/             # 数据库和 Redis 配置
    ├── database.sql        # 建表及初始化数据
    └── docker-compose.yml  # MySQL 与 Redis
```

## 功能模块

- 新闻分类、分页新闻列表和新闻详情
- 相关新闻推荐和浏览量统计
- 用户注册、登录、令牌登录和个人资料修改
- 密码修改
- 新闻收藏、取消收藏、收藏列表和清空收藏
- 浏览历史、删除记录和清空历史
- 中英文界面切换
- 明暗主题切换
- Markdown 格式的 AI 对话界面

## 环境要求

- Node.js 20+
- npm
- Python 3.10+
- Docker Desktop（推荐，用于启动 MySQL 和 Redis）
- 或者本机已安装的 MySQL 8+ 与 Redis 7+

## 快速启动

### 1. 启动 MySQL 和 Redis

在项目根目录执行：

```powershell
docker compose -f .\toutiao_backend\docker-compose.yml up -d
docker compose -f .\toutiao_backend\docker-compose.yml ps
```

默认配置：

| 服务 | 地址 | 数据库或实例 | 用户名 | 密码 |
|---|---|---|---|---|
| MySQL | `127.0.0.1:3308` | `news_app` | `root` | `123456` |
| Redis | `127.0.0.1:6379` | DB 0 | - | - |

导入建表与初始化数据：

```powershell
docker compose -f .\toutiao_backend\docker-compose.yml exec mysql mysql -uroot -p123456 < .\toutiao_backend\database.sql
```

若容器中的数据库为全新创建，上述导入命令会创建 `news_app` 数据库并写入分类和新闻数据。不要重复导入初始化脚本中的插入语句，以免触发唯一约束冲突。

停止容器：

```powershell
docker compose -f .\toutiao_backend\docker-compose.yml down
```

如需连同数据一并删除：

```powershell
docker compose -f .\toutiao_backend\docker-compose.yml down -v
```

### 2. 启动后端

```powershell
cd .\toutiao_backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

uvicorn main:app --host 0.0.0.0 --port 8100 --reload
```

后端地址：

- API 根地址：`http://127.0.0.1:8100`
- Swagger 文档：`http://127.0.0.1:8100/docs`
- ReDoc 文档：`http://127.0.0.1:8100/redoc`

如果修改了数据库端口、账号、密码或 Redis 地址，请同步更新：

- `toutiao_backend/config/db_conf.py`
- `toutiao_backend/config/redis_conf.py`

当前数据库连接串为：

```text
mysql+aiomysql://root:123456@127.0.0.1:3308/news_app
```

### 3. 启动前端

重新打开一个终端：

```powershell
cd .\toutiao-frontend
npm install
npm run dev
```

默认访问地址为终端中显示的 Vite 地址，通常是 `http://localhost:5173`。

前端后端地址配置位于 `src/config/api.js`：

```js
export const apiConfig = {
  baseURL: 'http://127.0.0.1:8100',
}
```

构建生产版本：

```powershell
npm run build
npm run preview
```

## 配置 AI 对话

AI 对话由前端直接调用兼容 OpenAI 的聊天接口。请在 `toutiao-frontend/src/config/api.js` 中配置：

- `apiEndpoint`
- `apiKey`
- `model`

不要将真实 API Key 提交到 Git。建议在部署时通过环境变量或受控的密钥注入方式替换；当前前端配置中，密钥为空时发送消息会提示填写密钥。

## API 概览

部分接口需要在请求头中携带令牌：

```http
Authorization: Bearer <token>
```

| 模块 | 方法 | 路径 | 鉴权 |
|---|---|---|---|
| 新闻分类 | GET | `/api/news/categories` | 否 |
| 新闻列表 | GET | `/api/news/list?page=1&pageSize=10&categoryId=1` | 否 |
| 新闻详情 | GET | `/api/news/detail?id=1` | 否 |
| 注册 | POST | `/api/user/register` | 否 |
| 登录 | POST | `/api/user/login` | 否 |
| 用户信息 | GET | `/api/user/info` | 是 |
| 修改资料 | PUT | `/api/user/update` | 是 |
| 修改密码 | PUT | `/api/user/password` | 是 |
| 收藏列表 | GET | `/api/favorite/list?page=1&pageSize=10` | 是 |
| 收藏状态 | GET | `/api/favorite/check?newsId=1` | 是 |
| 添加收藏 | POST | `/api/favorite/add` | 是 |
| 取消收藏 | DELETE | `/api/favorite/remove?newsId=1` | 是 |
| 清空收藏 | DELETE | `/api/favorite/clear` | 是 |
| 浏览历史 | GET | `/api/history/list?page=1&pageSize=10` | 是 |
| 添加历史 | POST | `/api/history/add` | 是 |
| 删除历史 | DELETE | `/api/history/delete/{news_id}` | 是 |
| 清空历史 | DELETE | `/api/history/clear` | 是 |

完整请求和响应结构可通过运行后端后访问 `/docs` 查看。

## 常见问题

### 后端无法连接 MySQL

确认容器已启动：

```powershell
docker compose -f .\toutiao_backend\docker-compose.yml ps
```

确认 `3308` 端口未被占用，并检查 [db_conf.py](toutiao_backend/config/db_conf.py) 中的地址、账号和密码。

### Redis 未启动

新闻分类和列表缓存读取失败时后端会打印缓存异常并继续工作，但启动 Redis 可避免重复查询数据库：

```powershell
docker compose -f .\toutiao_backend\docker-compose.yml up -d redis
```

### 前端请求后端失败

确认：

1. 后端正在 `8100` 端口运行。
2. `src/config/api.js` 中的 `baseURL` 与后端一致。
3. 浏览器访问了正确的 Vite 地址。
4. 登录相关接口请求中携带了有效的 `Bearer` 令牌。
