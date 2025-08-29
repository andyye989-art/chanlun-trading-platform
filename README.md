# 缠论A股智能交易平台

基于缠论技术分析的中国A股智能选股和交易提醒平台，提供动态选股、多级别技术分析、买卖点预警、用户分级服务等完整功能。

## 项目概述

### 核心功能

- **智能选股**：基于缠论技术分析的动态选股算法
- **多级别分析**：支持1分钟到月线的多时间周期技术分析
- **买卖点预警**：精准的缠论买卖点信号提醒
- **用户分级**：四级会员体系，差异化服务
- **实时监控**：股票价格、成交量、技术指标实时跟踪
- **风险管理**：基于成功率的动态仓位管理

### 技术架构

- **前端**：React + Vite + Tailwind CSS + shadcn/ui
- **后端**：Flask + SQLAlchemy + SQLite
- **数据源**：支持Tushare、Baostock等数据接口
- **通知系统**：邮件、短信、推送多渠道通知
- **任务调度**：基于schedule的定时任务系统

## 项目结构

```
changlun-trading-platform/
├── changlun-trading-platform/          # React前端应用
│   ├── src/
│   │   ├── components/                  # React组件
│   │   ├── services/                    # API服务
│   │   └── App.jsx                      # 主应用组件
│   ├── dist/                           # 构建输出目录
│   └── package.json                    # 前端依赖配置
├── changlun-backend/                   # Flask后端应用
│   ├── src/
│   │   ├── models/                     # 数据模型
│   │   ├── routes/                     # API路由
│   │   ├── services/                   # 业务服务
│   │   ├── tasks/                      # 定时任务
│   │   └── main.py                     # 主应用入口
│   ├── database/                       # 数据库文件
│   └── requirements.txt                # 后端依赖配置
├── changlun_algorithm.py               # 缠论算法实现
├── stock_selection.py                  # 选股算法实现
├── data_fetcher.py                     # 数据获取模块
└── 需求分析和系统架构设计.md            # 详细设计文档
```

## 快速开始

### 环境要求

- Node.js 18+ 
- Python 3.11+
- Git

### 1. 克隆项目

```bash
git clone <repository-url>
cd changlun-trading-platform
```

### 2. 后端设置

```bash
# 进入后端目录
cd changlun-backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python src/main.py
```

### 3. 前端设置

```bash
# 进入前端目录
cd changlun-trading-platform

# 安装依赖
npm install
# 或使用 pnpm
pnpm install

# 启动开发服务器
npm run dev
# 或使用 pnpm
pnpm run dev
```

### 4. 访问应用

- 前端地址：http://localhost:5173
- 后端API：http://localhost:5000
- 演示账号：testuser / 123456

## 详细部署指南

### 开发环境部署

#### 后端部署

1. **环境准备**
```bash
# 确保Python 3.11+已安装
python --version

# 创建项目目录
mkdir changlun-trading-platform
cd changlun-trading-platform
```

2. **后端安装**
```bash
# 解压后端代码
cd changlun-backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

3. **数据库初始化**
```bash
# 启动Flask应用（会自动创建数据库）
python src/main.py
```

4. **配置文件设置**
```python
# 在 src/main.py 中可以修改配置
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/app.db'
```

#### 前端部署

1. **Node.js环境**
```bash
# 确保Node.js 18+已安装
node --version
npm --version
```

2. **前端安装**
```bash
# 进入前端目录
cd changlun-trading-platform

# 安装依赖
npm install
# 推荐使用pnpm（更快）
npm install -g pnpm
pnpm install
```

3. **开发服务器**
```bash
# 启动开发服务器
npm run dev
# 或
pnpm run dev
```

4. **生产构建**
```bash
# 构建生产版本
npm run build
# 或
pnpm run build
```

### 生产环境部署

#### 后端生产部署

1. **使用Gunicorn**
```bash
# 安装Gunicorn
pip install gunicorn

# 启动生产服务器
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

2. **使用Nginx反向代理**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /api/ {
        proxy_pass http://127.0.0.1:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

#### 前端生产部署

1. **静态文件部署**
```bash
# 构建生产版本
npm run build

# 部署到Web服务器
cp -r dist/* /var/www/html/
```

2. **使用PM2管理进程**
```bash
# 安装PM2
npm install -g pm2

# 启动后端服务
pm2 start ecosystem.config.js

# 查看状态
pm2 status
```

### Docker部署

#### Dockerfile示例

**后端Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "src.main:app"]
```

**前端Dockerfile**
```dockerfile
FROM node:18-alpine as builder

WORKDIR /app
COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
```

#### Docker Compose

```yaml
version: '3.8'

services:
  backend:
    build: ./changlun-backend
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=production
    volumes:
      - ./data:/app/database

  frontend:
    build: ./changlun-trading-platform
    ports:
      - "80:80"
    depends_on:
      - backend

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

  scheduler:
    build: ./changlun-backend
    command: python src/tasks/scheduler.py
    depends_on:
      - backend
      - redis
```

## 配置说明

### 环境变量

创建 `.env` 文件：

```bash
# 后端配置
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///database/app.db

# 数据源配置
TUSHARE_TOKEN=your-tushare-token
BAOSTOCK_USER=your-username
BAOSTOCK_PASS=your-password

# 邮件配置
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
SMTP_USERNAME=your-email@qq.com
SMTP_PASSWORD=your-app-password

# 短信配置
SMS_API_URL=https://api.sms.com/send
SMS_API_KEY=your-sms-api-key
SMS_SIGNATURE=【缠论交易】

# Redis配置（可选）
REDIS_URL=redis://localhost:6379/0
```

### 数据库配置

```python
# 开发环境
SQLALCHEMY_DATABASE_URI = 'sqlite:///database/app.db'

# 生产环境（推荐PostgreSQL）
SQLALCHEMY_DATABASE_URI = 'postgresql://user:pass@localhost/dbname'

# MySQL
SQLALCHEMY_DATABASE_URI = 'mysql://user:pass@localhost/dbname'
```

### 前端API配置

修改 `src/services/api.js`：

```javascript
// 开发环境
const API_BASE_URL = 'http://localhost:5000/api';

// 生产环境
const API_BASE_URL = 'https://your-domain.com/api';
```

## 功能模块说明

### 1. 用户认证系统

- 用户注册、登录、注销
- 会话管理和权限控制
- 四级会员体系（免费、基础、高级、至尊）

### 2. 智能选股模块

- 基于缠论技术分析的选股算法
- 支持多种选股条件组合
- 实时更新选股结果

### 3. 技术分析模块

- 多时间周期K线图显示
- 缠论分型、笔、线段识别
- MACD、RSI、KDJ等技术指标
- 买卖点信号生成

### 4. 预警通知系统

- 价格预警、信号预警、成交量预警
- 邮件、短信、推送多渠道通知
- 个性化通知偏好设置

### 5. 数据管理系统

- 股票基础数据管理
- K线数据存储和更新
- 技术指标计算和缓存

## API文档

### 认证相关

```
POST /api/auth/login          # 用户登录
POST /api/auth/register       # 用户注册
POST /api/auth/logout         # 用户注销
GET  /api/auth/verify-session # 验证会话
```

### 股票相关

```
GET  /api/selected-stocks     # 获取自选股票
GET  /api/trading-signals     # 获取交易信号
GET  /api/stocks/{code}       # 获取股票详情
GET  /api/stocks/{code}/kline # 获取K线数据
```

### 用户相关

```
GET  /api/membership/current  # 获取当前会员信息
GET  /api/membership/levels   # 获取会员等级
PUT  /api/membership/preferences # 更新用户偏好
```

### 通知相关

```
GET  /api/notification/alerts # 获取用户预警
POST /api/notification/alerts # 创建预警
PUT  /api/notification/alerts/{id} # 更新预警
```

## 常见问题

### Q: 如何获取股票数据？

A: 项目支持多种数据源：
- Tushare（推荐）：需要注册获取token
- Baostock：免费开源数据接口
- 也可以接入其他数据源

### Q: 如何配置邮件通知？

A: 在环境变量中配置SMTP信息：
```bash
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
SMTP_USERNAME=your-email@qq.com
SMTP_PASSWORD=your-app-password
```

### Q: 如何扩展会员功能？

A: 修改 `src/models/membership.py` 中的会员等级定义，并更新相应的权限控制逻辑。

### Q: 如何添加新的技术指标？

A: 在 `changlun_algorithm.py` 中添加新的指标计算函数，并在前端图表组件中添加显示逻辑。

## 开发指南

### 代码规范

- Python代码遵循PEP 8规范
- JavaScript代码使用ESLint + Prettier
- 组件命名使用PascalCase
- API接口使用RESTful风格

### 测试

```bash
# 后端测试
cd changlun-backend
python -m pytest tests/

# 前端测试
cd changlun-trading-platform
npm run test
```

### 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交代码
4. 创建Pull Request

## 许可证

MIT License

## 联系方式

- 项目地址：[GitHub Repository]
- 问题反馈：[Issues]
- 技术交流：[Discussions]

---

**注意**：本项目仅供学习和研究使用，不构成投资建议。股市有风险，投资需谨慎。

