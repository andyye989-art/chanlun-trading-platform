# 缠论A股智能交易平台 - 详细部署指南

本文档提供了完整的部署方案，包括开发环境、生产环境和Docker容器化部署。

## 目录

- [环境要求](#环境要求)
- [开发环境部署](#开发环境部署)
- [生产环境部署](#生产环境部署)
- [Docker容器化部署](#docker容器化部署)
- [数据库配置](#数据库配置)
- [外部服务配置](#外部服务配置)
- [监控和日志](#监控和日志)
- [故障排除](#故障排除)

## 环境要求

### 基础环境

- **操作系统**：Ubuntu 20.04+ / CentOS 7+ / macOS 10.15+ / Windows 10+
- **Python**：3.11+
- **Node.js**：18+
- **Git**：2.0+

### 可选组件

- **Redis**：7.0+（用于缓存和任务队列）
- **PostgreSQL**：13+（生产环境推荐）
- **Nginx**：1.18+（反向代理）
- **Docker**：20.10+（容器化部署）

## 开发环境部署

### 1. 项目克隆

```bash
# 克隆项目
git clone <your-repository-url>
cd changlun-trading-platform

# 查看项目结构
tree -L 2
```

### 2. 后端环境设置

```bash
# 进入后端目录
cd changlun-backend

# 创建Python虚拟环境
python3.11 -m venv venv

# 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 升级pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt

# 验证安装
python -c "import flask; print('Flask version:', flask.__version__)"
```

### 3. 环境变量配置

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑环境变量
nano .env
```

**重要配置项**：

```bash
# 基础配置
FLASK_ENV=development
SECRET_KEY=your-very-secret-key-here
DATABASE_URL=sqlite:///database/app.db

# 数据源（可选，用于真实数据）
TUSHARE_TOKEN=your-tushare-token

# 邮件通知（可选）
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
SMTP_USERNAME=your-email@qq.com
SMTP_PASSWORD=your-app-password
```

### 4. 数据库初始化

```bash
# 创建数据库目录
mkdir -p database logs

# 启动Flask应用（会自动创建数据库）
python src/main.py
```

**验证数据库**：
```bash
# 检查数据库文件
ls -la database/
# 应该看到 app.db 文件

# 测试API
curl http://localhost:5000/api/auth/init-demo-data
```

### 5. 前端环境设置

```bash
# 新开终端，进入前端目录
cd changlun-trading-platform

# 安装Node.js依赖
npm install
# 或使用pnpm（推荐，更快）
npm install -g pnpm
pnpm install

# 启动开发服务器
npm run dev
# 或
pnpm run dev
```

### 6. 验证部署

访问以下地址验证部署：

- **前端应用**：http://localhost:5173
- **后端API**：http://localhost:5000/api/dashboard/overview
- **演示登录**：用户名 `testuser`，密码 `123456`

## 生产环境部署

### 1. 服务器准备

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装基础软件
sudo apt install -y python3.11 python3.11-venv python3-pip nodejs npm nginx git curl

# 安装pnpm
sudo npm install -g pnpm

# 创建应用用户
sudo useradd -m -s /bin/bash changlun
sudo usermod -aG sudo changlun
```

### 2. 应用部署

```bash
# 切换到应用用户
sudo su - changlun

# 克隆项目
git clone <your-repository-url> /home/changlun/app
cd /home/changlun/app

# 后端部署
cd changlun-backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置生产环境变量
cp .env.example .env
nano .env
```

**生产环境配置**：
```bash
FLASK_ENV=production
SECRET_KEY=your-production-secret-key
DATABASE_URL=sqlite:///database/app.db
# 或使用PostgreSQL
# DATABASE_URL=postgresql://user:pass@localhost/changlun_db
```

```bash
# 初始化数据库
python src/main.py &
sleep 5
curl http://localhost:5000/api/auth/init-demo-data
pkill -f "python src/main.py"

# 前端构建
cd ../changlun-trading-platform
pnpm install
pnpm run build
```

### 3. 使用Gunicorn部署后端

```bash
# 安装Gunicorn
cd /home/changlun/app/changlun-backend
source venv/bin/activate
pip install gunicorn

# 创建Gunicorn配置
cat > gunicorn.conf.py << EOF
bind = "127.0.0.1:5000"
workers = 4
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
preload_app = True
daemon = False
user = "changlun"
group = "changlun"
pidfile = "/home/changlun/app/changlun-backend/gunicorn.pid"
accesslog = "/home/changlun/app/logs/gunicorn_access.log"
errorlog = "/home/changlun/app/logs/gunicorn_error.log"
loglevel = "info"
EOF

# 创建systemd服务
sudo tee /etc/systemd/system/changlun-backend.service << EOF
[Unit]
Description=Changlun Trading Platform Backend
After=network.target

[Service]
Type=notify
User=changlun
Group=changlun
WorkingDirectory=/home/changlun/app/changlun-backend
Environment=PATH=/home/changlun/app/changlun-backend/venv/bin
ExecStart=/home/changlun/app/changlun-backend/venv/bin/gunicorn -c gunicorn.conf.py src.main:app
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable changlun-backend
sudo systemctl start changlun-backend
sudo systemctl status changlun-backend
```

### 4. 配置Nginx

```bash
# 创建Nginx配置
sudo tee /etc/nginx/sites-available/changlun << EOF
server {
    listen 80;
    server_name your-domain.com;  # 替换为你的域名
    
    # 静态文件
    location / {
        root /home/changlun/app/changlun-trading-platform/dist;
        try_files \$uri \$uri/ /index.html;
        
        # 缓存静态资源
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # API代理
    location /api/ {
        proxy_pass http://127.0.0.1:5000/api/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # 超时设置
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    
    # 日志
    access_log /var/log/nginx/changlun_access.log;
    error_log /var/log/nginx/changlun_error.log;
}
EOF

# 启用站点
sudo ln -s /etc/nginx/sites-available/changlun /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 5. SSL证书配置（推荐）

```bash
# 安装Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取SSL证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo crontab -e
# 添加以下行：
# 0 12 * * * /usr/bin/certbot renew --quiet
```

### 6. 定时任务设置

```bash
# 创建定时任务服务
sudo tee /etc/systemd/system/changlun-scheduler.service << EOF
[Unit]
Description=Changlun Trading Platform Scheduler
After=network.target

[Service]
Type=simple
User=changlun
Group=changlun
WorkingDirectory=/home/changlun/app/changlun-backend
Environment=PATH=/home/changlun/app/changlun-backend/venv/bin
ExecStart=/home/changlun/app/changlun-backend/venv/bin/python src/tasks/scheduler.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 启动定时任务
sudo systemctl daemon-reload
sudo systemctl enable changlun-scheduler
sudo systemctl start changlun-scheduler
```

## Docker容器化部署

### 1. 安装Docker

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. 使用Docker Compose部署

```bash
# 克隆项目
git clone <your-repository-url>
cd changlun-trading-platform

# 配置环境变量
cp changlun-backend/.env.example changlun-backend/.env
nano changlun-backend/.env

# 构建并启动服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f backend
```

### 3. Docker部署验证

```bash
# 检查容器状态
docker ps

# 测试API
curl http://localhost:5000/api/dashboard/overview

# 访问前端
curl http://localhost/
```

### 4. Docker生产环境优化

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  backend:
    build: ./changlun-backend
    restart: unless-stopped
    environment:
      - FLASK_ENV=production
    volumes:
      - ./data:/app/database
      - ./logs:/app/logs
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 512M

  frontend:
    build: ./changlun-trading-platform
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./ssl:/etc/nginx/ssl
    deploy:
      resources:
        limits:
          memory: 256M
        reservations:
          memory: 128M
```

## 数据库配置

### SQLite（默认）

```python
# 适用于小型部署
DATABASE_URL = 'sqlite:///database/app.db'
```

### PostgreSQL（推荐生产环境）

```bash
# 安装PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# 创建数据库和用户
sudo -u postgres psql
CREATE DATABASE changlun_db;
CREATE USER changlun_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE changlun_db TO changlun_user;
\q

# 更新环境变量
DATABASE_URL=postgresql://changlun_user:your_password@localhost/changlun_db
```

### MySQL

```bash
# 安装MySQL
sudo apt install -y mysql-server

# 创建数据库
sudo mysql
CREATE DATABASE changlun_db;
CREATE USER 'changlun_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON changlun_db.* TO 'changlun_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;

# 更新环境变量
DATABASE_URL=mysql://changlun_user:your_password@localhost/changlun_db
```

## 外部服务配置

### 1. Tushare数据源

```bash
# 注册Tushare账号：https://tushare.pro/register
# 获取token后配置：
TUSHARE_TOKEN=your-tushare-token
```

### 2. 邮件服务

**QQ邮箱配置**：
```bash
SMTP_SERVER=smtp.qq.com
SMTP_PORT=587
SMTP_USERNAME=your-email@qq.com
SMTP_PASSWORD=your-app-password  # 需要开启SMTP服务获取授权码
```

**Gmail配置**：
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # 需要开启两步验证并生成应用密码
```

### 3. 短信服务

**阿里云短信**：
```bash
SMS_API_URL=https://dysmsapi.aliyuncs.com
SMS_API_KEY=your-access-key-id
SMS_API_SECRET=your-access-key-secret
SMS_SIGNATURE=【缠论交易】
```

## 监控和日志

### 1. 日志配置

```bash
# 创建日志目录
mkdir -p /home/changlun/app/logs

# 配置日志轮转
sudo tee /etc/logrotate.d/changlun << EOF
/home/changlun/app/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 changlun changlun
    postrotate
        systemctl reload changlun-backend
    endscript
}
EOF
```

### 2. 系统监控

```bash
# 安装htop
sudo apt install -y htop

# 监控系统资源
htop

# 监控服务状态
sudo systemctl status changlun-backend
sudo systemctl status changlun-scheduler
sudo systemctl status nginx
```

### 3. 应用监控

```bash
# 查看应用日志
tail -f /home/changlun/app/logs/gunicorn_error.log
tail -f /var/log/nginx/changlun_error.log

# 监控API响应
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:5000/api/dashboard/overview
```

**curl-format.txt**：
```
     time_namelookup:  %{time_namelookup}\n
        time_connect:  %{time_connect}\n
     time_appconnect:  %{time_appconnect}\n
    time_pretransfer:  %{time_pretransfer}\n
       time_redirect:  %{time_redirect}\n
  time_starttransfer:  %{time_starttransfer}\n
                     ----------\n
          time_total:  %{time_total}\n
```

## 故障排除

### 常见问题

#### 1. 后端启动失败

```bash
# 检查Python环境
python --version
which python

# 检查依赖
pip list | grep Flask

# 查看详细错误
python src/main.py
```

#### 2. 前端构建失败

```bash
# 清理缓存
rm -rf node_modules package-lock.json
npm install

# 检查Node.js版本
node --version
npm --version
```

#### 3. 数据库连接问题

```bash
# 检查数据库文件权限
ls -la database/

# 测试数据库连接
python -c "
from src.models.stock import db
from src.main import app
with app.app_context():
    db.create_all()
    print('Database connection successful')
"
```

#### 4. Nginx配置问题

```bash
# 测试配置
sudo nginx -t

# 查看错误日志
sudo tail -f /var/log/nginx/error.log

# 重新加载配置
sudo systemctl reload nginx
```

#### 5. 权限问题

```bash
# 修复文件权限
sudo chown -R changlun:changlun /home/changlun/app
sudo chmod -R 755 /home/changlun/app

# 修复日志权限
sudo chown -R changlun:changlun /home/changlun/app/logs
sudo chmod -R 644 /home/changlun/app/logs
```

### 性能优化

#### 1. 数据库优化

```python
# 添加数据库索引
# 在模型中添加：
class Stock(db.Model):
    __tablename__ = 'stocks'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    # ...
```

#### 2. 缓存配置

```bash
# 安装Redis
sudo apt install -y redis-server

# 配置Redis
sudo nano /etc/redis/redis.conf
# 修改：
# maxmemory 256mb
# maxmemory-policy allkeys-lru

# 重启Redis
sudo systemctl restart redis-server
```

#### 3. 前端优化

```javascript
// vite.config.js
export default {
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          charts: ['recharts', 'plotly.js']
        }
      }
    }
  }
}
```

### 备份和恢复

#### 1. 数据备份

```bash
# 创建备份脚本
cat > /home/changlun/backup.sh << EOF
#!/bin/bash
DATE=\$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/changlun/backups"
mkdir -p \$BACKUP_DIR

# 备份数据库
cp /home/changlun/app/changlun-backend/database/app.db \$BACKUP_DIR/app_\$DATE.db

# 备份配置文件
cp /home/changlun/app/changlun-backend/.env \$BACKUP_DIR/env_\$DATE.backup

# 清理旧备份（保留30天）
find \$BACKUP_DIR -name "*.db" -mtime +30 -delete
find \$BACKUP_DIR -name "*.backup" -mtime +30 -delete

echo "Backup completed: \$DATE"
EOF

chmod +x /home/changlun/backup.sh

# 添加到crontab
crontab -e
# 添加：每天凌晨2点备份
# 0 2 * * * /home/changlun/backup.sh
```

#### 2. 数据恢复

```bash
# 停止服务
sudo systemctl stop changlun-backend

# 恢复数据库
cp /home/changlun/backups/app_20231201_020000.db /home/changlun/app/changlun-backend/database/app.db

# 重启服务
sudo systemctl start changlun-backend
```

## 安全建议

### 1. 系统安全

```bash
# 配置防火墙
sudo ufw enable
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443

# 禁用root登录
sudo nano /etc/ssh/sshd_config
# 设置：PermitRootLogin no

# 更新系统
sudo apt update && sudo apt upgrade -y
```

### 2. 应用安全

```python
# 使用强密钥
SECRET_KEY = 'your-very-long-and-random-secret-key'

# 配置CORS
CORS_ORIGINS = ['https://your-domain.com']

# 使用HTTPS
FORCE_HTTPS = True
```

### 3. 数据库安全

```bash
# PostgreSQL安全配置
sudo nano /etc/postgresql/13/main/postgresql.conf
# 设置：listen_addresses = 'localhost'

sudo nano /etc/postgresql/13/main/pg_hba.conf
# 确保只允许本地连接
```

---

**注意**：本部署指南提供了完整的部署方案，请根据实际环境选择合适的部署方式。生产环境建议使用PostgreSQL数据库和Redis缓存以获得更好的性能。

