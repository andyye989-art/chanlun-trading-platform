# GitHub仓库设置指南

本指南将帮助您将缠论A股智能交易平台项目上传到GitHub。

## 1. 准备工作

### 1.1 下载项目文件

从沙盒环境下载项目压缩包：

```bash
# 项目压缩包位置
/home/ubuntu/changlun-trading-platform.tar.gz
```

### 1.2 解压项目文件

在本地计算机上解压项目：

```bash
# 解压到本地目录
tar -xzf changlun-trading-platform.tar.gz
cd changlun-trading-platform
```

## 2. 创建GitHub仓库

### 2.1 在GitHub上创建新仓库

1. 登录 [GitHub](https://github.com)
2. 点击右上角的 "+" 按钮，选择 "New repository"
3. 填写仓库信息：
   - **Repository name**: `changlun-trading-platform`
   - **Description**: `基于缠论技术分析的中国A股智能交易平台`
   - **Visibility**: 选择 Public 或 Private
   - **Initialize**: 不要勾选任何初始化选项（因为我们已有代码）

### 2.2 获取仓库地址

创建完成后，GitHub会显示仓库地址，类似：
```
https://github.com/yourusername/changlun-trading-platform.git
```

## 3. 初始化本地Git仓库

### 3.1 初始化Git

```bash
# 进入项目根目录
cd changlun-trading-platform

# 初始化Git仓库
git init

# 添加远程仓库
git remote add origin https://github.com/yourusername/changlun-trading-platform.git
```

### 3.2 配置Git用户信息

```bash
# 配置用户名和邮箱
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

## 4. 提交代码到GitHub

### 4.1 添加文件到Git

```bash
# 添加所有文件
git add .

# 查看状态
git status
```

### 4.2 创建初始提交

```bash
# 创建初始提交
git commit -m "Initial commit: 缠论A股智能交易平台

- 完整的前后端分离架构
- React前端 + Flask后端
- 基于缠论技术分析的选股算法
- 多级别K线分析和买卖点识别
- 用户认证和会员体系
- 预警通知系统
- 历史回测功能
- Docker容器化部署支持"
```

### 4.3 推送到GitHub

```bash
# 推送到GitHub
git push -u origin main

# 如果遇到分支名称问题，可能需要：
git branch -M main
git push -u origin main
```

## 5. 设置仓库

### 5.1 添加仓库描述

在GitHub仓库页面：
1. 点击仓库名称下方的 "Edit" 按钮
2. 添加描述：`基于缠论技术分析的中国A股智能交易平台 - 智能选股、多级别技术分析、买卖点预警`
3. 添加标签：`trading`, `stock-analysis`, `changlun`, `react`, `flask`, `python`, `javascript`
4. 设置网站（如果有）

### 5.2 设置分支保护

1. 进入 Settings > Branches
2. 点击 "Add rule"
3. 设置分支名称模式：`main`
4. 启用以下选项：
   - Require pull request reviews before merging
   - Require status checks to pass before merging
   - Restrict pushes that create files larger than 100MB

### 5.3 配置Issues模板

创建 `.github/ISSUE_TEMPLATE/` 目录和模板文件：

```bash
mkdir -p .github/ISSUE_TEMPLATE
```

**Bug报告模板** (`.github/ISSUE_TEMPLATE/bug_report.md`):
```markdown
---
name: Bug报告
about: 创建一个bug报告来帮助我们改进
title: '[BUG] '
labels: bug
assignees: ''
---

**描述bug**
清晰简洁地描述这个bug是什么。

**重现步骤**
重现该行为的步骤：
1. 进入 '...'
2. 点击 '....'
3. 滚动到 '....'
4. 看到错误

**预期行为**
清晰简洁地描述您期望发生的事情。

**截图**
如果适用，添加截图来帮助解释您的问题。

**环境信息：**
 - 操作系统: [例如 Windows 10, macOS, Ubuntu]
 - 浏览器: [例如 Chrome, Safari]
 - 版本: [例如 22]

**附加信息**
在此处添加有关问题的任何其他信息。
```

**功能请求模板** (`.github/ISSUE_TEMPLATE/feature_request.md`):
```markdown
---
name: 功能请求
about: 为这个项目建议一个想法
title: '[FEATURE] '
labels: enhancement
assignees: ''
---

**您的功能请求是否与问题相关？请描述。**
清晰简洁地描述问题是什么。例如：我总是感到沮丧当[...]

**描述您想要的解决方案**
清晰简洁地描述您想要发生的事情。

**描述您考虑过的替代方案**
清晰简洁地描述您考虑过的任何替代解决方案或功能。

**附加信息**
在此处添加有关功能请求的任何其他信息或截图。
```

### 5.4 添加贡献指南

创建 `CONTRIBUTING.md` 文件：

```markdown
# 贡献指南

感谢您对缠论A股智能交易平台的关注！我们欢迎各种形式的贡献。

## 如何贡献

### 报告Bug
1. 确保bug尚未被报告
2. 使用bug报告模板创建issue
3. 提供详细的重现步骤

### 建议功能
1. 使用功能请求模板创建issue
2. 详细描述功能需求和使用场景

### 提交代码
1. Fork项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

## 开发规范

### 代码风格
- Python代码遵循PEP 8规范
- JavaScript代码使用ESLint + Prettier
- 提交信息使用中文，格式清晰

### 测试
- 新功能需要包含相应的测试
- 确保所有测试通过

## 许可证
通过贡献，您同意您的贡献将在MIT许可证下获得许可。
```

## 6. 设置GitHub Actions（可选）

创建 `.github/workflows/ci.yml` 文件：

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd changlun-backend
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        cd changlun-backend
        python -m pytest tests/ -v
  
  test-frontend:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
        cache: 'npm'
    
    - name: Install dependencies
      run: |
        cd changlun-trading-platform
        npm install
    
    - name: Run tests
      run: |
        cd changlun-trading-platform
        npm run test
    
    - name: Build
      run: |
        cd changlun-trading-platform
        npm run build
```

## 7. 添加许可证

创建 `LICENSE` 文件（MIT许可证）：

```
MIT License

Copyright (c) 2025 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 8. 完善README

确保根目录的 `README.md` 包含以下内容：

- 项目简介和特性
- 快速开始指南
- 详细安装说明
- API文档链接
- 贡献指南
- 许可证信息
- 联系方式

## 9. 发布版本

### 9.1 创建第一个Release

1. 在GitHub仓库页面点击 "Releases"
2. 点击 "Create a new release"
3. 填写版本信息：
   - **Tag version**: `v1.0.0`
   - **Release title**: `缠论A股智能交易平台 v1.0.0`
   - **Description**: 详细的版本说明

### 9.2 版本说明示例

```markdown
## 🎉 缠论A股智能交易平台 v1.0.0

### ✨ 新功能
- 完整的前后端分离架构
- 基于缠论技术分析的智能选股
- 多级别K线分析（1分钟到月线）
- 精准的买卖点识别和预警
- 四级会员体系
- 实时通知系统
- 历史回测功能
- Docker容器化部署

### 🛠️ 技术栈
- 前端：React + Vite + Tailwind CSS
- 后端：Flask + SQLAlchemy
- 数据库：SQLite/PostgreSQL
- 部署：Docker + Nginx

### 📦 安装使用
请参考 [部署指南](DEPLOYMENT.md) 进行安装配置。

### 🐛 已知问题
- 数据源需要配置Tushare token
- 邮件通知需要SMTP配置

### 🤝 贡献
欢迎提交Issue和Pull Request！
```

## 10. 维护和更新

### 10.1 定期更新

```bash
# 拉取最新代码
git pull origin main

# 创建新功能分支
git checkout -b feature/new-feature

# 开发完成后提交
git add .
git commit -m "feat: 添加新功能"
git push origin feature/new-feature

# 在GitHub上创建Pull Request
```

### 10.2 版本管理

使用语义化版本控制：
- `MAJOR.MINOR.PATCH`
- 主要版本：不兼容的API修改
- 次要版本：向后兼容的功能性新增
- 修订版本：向后兼容的问题修正

## 11. 推广和社区

### 11.1 添加徽章

在README.md中添加状态徽章：

```markdown
![GitHub stars](https://img.shields.io/github/stars/yourusername/changlun-trading-platform)
![GitHub forks](https://img.shields.io/github/forks/yourusername/changlun-trading-platform)
![GitHub issues](https://img.shields.io/github/issues/yourusername/changlun-trading-platform)
![GitHub license](https://img.shields.io/github/license/yourusername/changlun-trading-platform)
```

### 11.2 社区建设

- 及时回复Issues和Pull Requests
- 定期发布更新和改进
- 编写详细的文档和教程
- 参与相关技术社区讨论

---

**注意**：请确保不要将敏感信息（如API密钥、密码等）提交到公开仓库。使用环境变量和配置文件来管理敏感信息。

