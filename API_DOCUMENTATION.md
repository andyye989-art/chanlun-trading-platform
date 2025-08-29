# 缠论A股智能交易平台 - API文档

本文档详细描述了缠论A股智能交易平台的所有API接口。

## 基础信息

- **Base URL**: `http://localhost:5000/api`
- **认证方式**: Bearer Token
- **数据格式**: JSON
- **字符编码**: UTF-8

## 认证说明

大部分API需要用户认证，请在请求头中包含认证令牌：

```
Authorization: Bearer <your-token>
```

## 响应格式

所有API响应都遵循统一格式：

```json
{
  "success": true,
  "data": {},
  "message": "操作成功",
  "timestamp": "2025-08-17T08:00:00Z"
}
```

错误响应格式：

```json
{
  "success": false,
  "error": "错误信息",
  "code": "ERROR_CODE",
  "timestamp": "2025-08-17T08:00:00Z"
}
```

## API接口列表

### 1. 用户认证

#### 1.1 用户登录

**POST** `/auth/login`

用户登录获取访问令牌。

**请求参数**：
```json
{
  "username": "testuser",
  "password": "123456"
}
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
      "id": 1,
      "username": "testuser",
      "email": "test@example.com",
      "membership_level": "pro",
      "membership_end_date": "2026-08-17"
    }
  },
  "message": "登录成功"
}
```

#### 1.2 用户注册

**POST** `/auth/register`

注册新用户账号。

**请求参数**：
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123",
  "phone": "13800138000"
}
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "user_id": 2,
    "username": "newuser",
    "membership_level": "free"
  },
  "message": "注册成功"
}
```

#### 1.3 验证会话

**GET** `/auth/verify-session`

验证当前会话是否有效。

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "valid": true,
    "user": {
      "id": 1,
      "username": "testuser",
      "membership_level": "pro"
    }
  }
}
```

#### 1.4 初始化演示数据

**POST** `/auth/init-demo-data`

初始化演示数据（开发环境使用）。

**响应示例**：
```json
{
  "success": true,
  "message": "演示数据初始化成功"
}
```

### 2. 仪表板

#### 2.1 获取概览数据

**GET** `/dashboard/overview`

获取仪表板概览数据，包括市场数据和用户统计。

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "market_data": {
      "shanghai_index": 3245.67,
      "shanghai_change": 1.23,
      "shenzhen_index": 12456.78,
      "shenzhen_change": -0.89,
      "rising_stocks": 2341,
      "falling_stocks": 2156,
      "total_volume": 8234.5
    },
    "user_stats": {
      "selected_stocks": 12,
      "tracked_stocks": 8,
      "active_alerts": 5,
      "signals_today": 3
    }
  }
}
```

#### 2.2 获取预警信息

**GET** `/dashboard/alerts`

获取用户的实时预警信息。

**请求头**：
```
Authorization: Bearer <token>
```

**查询参数**：
- `limit` (可选): 返回数量限制，默认10
- `type` (可选): 预警类型筛选 (buy/sell/warning)

**响应示例**：
```json
{
  "success": true,
  "data": {
    "alerts": [
      {
        "id": 1,
        "type": "buy",
        "stock_code": "sh.600000",
        "stock_name": "浦发银行",
        "message": "一类买点信号",
        "probability": 0.78,
        "time": "14:30",
        "created_at": "2025-08-17T14:30:00Z"
      }
    ],
    "total": 5
  }
}
```

#### 2.3 获取绩效数据

**GET** `/dashboard/performance`

获取用户交易绩效统计。

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "total_return": 15.67,
    "win_rate": 62.8,
    "max_drawdown": -8.45,
    "sharpe_ratio": 1.23,
    "total_trades": 156,
    "successful_trades": 98
  }
}
```

#### 2.4 获取快速统计

**GET** `/dashboard/quick-stats`

获取快速统计数据。

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "today_signals": 3,
    "active_stocks": 12,
    "pending_alerts": 5,
    "market_sentiment": "neutral"
  }
}
```

### 3. 股票相关

#### 3.1 获取自选股票

**GET** `/selected-stocks`

获取用户自选股票列表。

**请求头**：
```
Authorization: Bearer <token>
```

**查询参数**：
- `page` (可选): 页码，默认1
- `limit` (可选): 每页数量，默认20
- `search` (可选): 搜索关键词
- `industry` (可选): 行业筛选

**响应示例**：
```json
{
  "success": true,
  "data": {
    "stocks": [
      {
        "id": 1,
        "code": "sh.600000",
        "name": "浦发银行",
        "industry": "银行",
        "current_price": 12.25,
        "change_percent": 2.34,
        "volume": 2340000,
        "turnover_rate": 1.23,
        "market_cap": 3567.8,
        "pe_ratio": 5.67,
        "signals": [
          {
            "type": "buy",
            "level": "一类买点",
            "probability": 0.78
          }
        ],
        "risk_level": "中风险",
        "priority_score": 85
      }
    ],
    "total": 50,
    "page": 1,
    "pages": 3
  }
}
```

#### 3.2 获取交易信号

**GET** `/trading-signals`

获取交易信号列表。

**请求头**：
```
Authorization: Bearer <token>
```

**查询参数**：
- `stock_code` (可选): 股票代码筛选
- `signal_type` (可选): 信号类型筛选
- `date` (可选): 日期筛选

**响应示例**：
```json
{
  "success": true,
  "data": {
    "signals": [
      {
        "id": 1,
        "stock_code": "sh.600000",
        "stock_name": "浦发银行",
        "signal_type": "一类买点",
        "signal_level": "1m",
        "probability": 0.78,
        "position_advice": 0.3,
        "price": 12.25,
        "created_at": "2025-08-17T14:30:00Z",
        "status": "active"
      }
    ],
    "total": 15
  }
}
```

#### 3.3 执行每日选股

**POST** `/daily-stock-selection`

执行每日选股任务。

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "selected_count": 8,
    "removed_count": 2,
    "total_pool_size": 50
  },
  "message": "每日选股完成"
}
```

#### 3.4 获取股票详情

**GET** `/stocks/{stock_code}`

获取指定股票的详细信息。

**路径参数**：
- `stock_code`: 股票代码，如 "sh.600000"

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "code": "sh.600000",
    "name": "浦发银行",
    "industry": "银行",
    "market": "上海",
    "current_price": 12.25,
    "change_percent": 2.34,
    "volume": 2340000,
    "turnover": 28650000,
    "market_cap": 3567.8,
    "pe_ratio": 5.67,
    "pb_ratio": 0.89,
    "dividend_yield": 4.2,
    "description": "中国浦发银行股份有限公司"
  }
}
```

#### 3.5 获取K线数据

**GET** `/stocks/{stock_code}/kline`

获取指定股票的K线数据。

**路径参数**：
- `stock_code`: 股票代码

**查询参数**：
- `frequency`: K线周期 (1m/5m/30m/1d/1w/1M)
- `limit`: 数据条数，默认100
- `start_date` (可选): 开始日期
- `end_date` (可选): 结束日期

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "stock_code": "sh.600000",
    "frequency": "1d",
    "klines": [
      {
        "date": "2025-08-17",
        "open": 12.10,
        "high": 12.45,
        "low": 12.05,
        "close": 12.25,
        "volume": 2340000,
        "turnover": 28650000,
        "ma5": 12.15,
        "ma20": 11.98,
        "macd": {
          "dif": 0.15,
          "dea": 0.12,
          "histogram": 0.03
        }
      }
    ],
    "total": 100
  }
}
```

#### 3.6 获取缠论分析

**GET** `/stocks/{stock_code}/changlun-analysis`

获取指定股票的缠论技术分析结果。

**路径参数**：
- `stock_code`: 股票代码

**查询参数**：
- `frequency`: 分析周期 (1m/5m/30m/1d/1w/1M)

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "stock_code": "sh.600000",
    "frequency": "1d",
    "analysis": {
      "fenxing": [
        {
          "date": "2025-08-10",
          "type": "顶分型",
          "price": 12.45,
          "confirmed": true
        }
      ],
      "bi": [
        {
          "start_date": "2025-08-05",
          "end_date": "2025-08-10",
          "direction": "up",
          "start_price": 11.80,
          "end_price": 12.45
        }
      ],
      "signals": [
        {
          "date": "2025-08-17",
          "type": "一类买点",
          "probability": 0.78,
          "description": "底分型确认后的买点"
        }
      ]
    }
  }
}
```

### 4. 会员管理

#### 4.1 获取会员等级

**GET** `/membership/levels`

获取所有会员等级信息。

**响应示例**：
```json
{
  "success": true,
  "data": {
    "levels": [
      {
        "level": "free",
        "name": "免费用户",
        "price": 0,
        "duration": 30,
        "features": {
          "max_selected_stocks": 5,
          "max_tracked_stocks": 2,
          "analysis_levels": ["1d"],
          "alerts_enabled": false,
          "backtest_enabled": false,
          "export_enabled": false,
          "api_access": false
        }
      },
      {
        "level": "basic",
        "name": "基础会员",
        "price": 99,
        "duration": 30,
        "features": {
          "max_selected_stocks": 10,
          "max_tracked_stocks": 5,
          "analysis_levels": ["1d", "1w"],
          "alerts_enabled": true,
          "backtest_enabled": false,
          "export_enabled": true,
          "api_access": false
        }
      }
    ]
  }
}
```

#### 4.2 获取当前会员信息

**GET** `/membership/current`

获取当前用户的会员信息。

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "user_id": 1,
    "membership_level": "pro",
    "start_date": "2025-01-17",
    "end_date": "2026-08-17",
    "days_remaining": 365,
    "auto_renewal": true,
    "usage_stats": {
      "selected_stocks_used": 12,
      "tracked_stocks_used": 8,
      "alerts_used": 5,
      "api_calls_today": 150
    },
    "features": {
      "max_selected_stocks": 20,
      "max_tracked_stocks": 10,
      "analysis_levels": ["1m", "5m", "30m", "1d", "1w"],
      "alerts_enabled": true,
      "backtest_enabled": true,
      "export_enabled": true,
      "api_access": false
    }
  }
}
```

#### 4.3 更新用户偏好

**PUT** `/membership/preferences`

更新用户偏好设置。

**请求头**：
```
Authorization: Bearer <token>
```

**请求参数**：
```json
{
  "trading_preferences": {
    "preferred_timeframe": "1d",
    "risk_tolerance": "medium",
    "trading_style": "swing"
  },
  "notification_preferences": {
    "email_enabled": true,
    "sms_enabled": false,
    "push_enabled": true,
    "notification_times": ["09:00", "15:00"]
  },
  "ui_preferences": {
    "theme": "light",
    "language": "zh-CN",
    "timezone": "Asia/Shanghai"
  }
}
```

**响应示例**：
```json
{
  "success": true,
  "message": "偏好设置更新成功"
}
```

### 5. 通知管理

#### 5.1 获取预警模板

**GET** `/notification/alert-templates`

获取所有预警类型的模板定义。

**响应示例**：
```json
{
  "success": true,
  "data": {
    "templates": [
      {
        "type": "price_alert",
        "name": "价格预警",
        "description": "股票价格达到设定条件时触发",
        "parameters": [
          {
            "name": "stock_code",
            "type": "string",
            "required": true,
            "description": "股票代码"
          },
          {
            "name": "condition",
            "type": "select",
            "required": true,
            "options": ["above", "below"],
            "description": "触发条件"
          },
          {
            "name": "target_price",
            "type": "number",
            "required": true,
            "description": "目标价格"
          }
        ]
      }
    ]
  }
}
```

#### 5.2 获取用户预警

**GET** `/notification/alerts`

获取用户设置的预警列表。

**请求头**：
```
Authorization: Bearer <token>
```

**查询参数**：
- `page` (可选): 页码，默认1
- `limit` (可选): 每页数量，默认20
- `status` (可选): 状态筛选 (active/triggered/disabled)

**响应示例**：
```json
{
  "success": true,
  "data": {
    "alerts": [
      {
        "id": 1,
        "type": "price_alert",
        "stock_code": "sh.600000",
        "stock_name": "浦发银行",
        "conditions": {
          "condition": "above",
          "target_price": 13.0
        },
        "status": "active",
        "created_at": "2025-08-17T10:00:00Z",
        "triggered_at": null,
        "notification_methods": ["email", "push"]
      }
    ],
    "total": 5
  }
}
```

#### 5.3 创建预警

**POST** `/notification/alerts`

创建新的预警设置。

**请求头**：
```
Authorization: Bearer <token>
```

**请求参数**：
```json
{
  "type": "price_alert",
  "stock_code": "sh.600000",
  "conditions": {
    "condition": "above",
    "target_price": 13.0
  },
  "notification_methods": ["email", "push"],
  "frequency": "once"
}
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "alert_id": 6,
    "status": "active"
  },
  "message": "预警创建成功"
}
```

#### 5.4 更新预警

**PUT** `/notification/alerts/{alert_id}`

更新指定预警的设置。

**路径参数**：
- `alert_id`: 预警ID

**请求头**：
```
Authorization: Bearer <token>
```

**请求参数**：
```json
{
  "conditions": {
    "condition": "below",
    "target_price": 11.5
  },
  "status": "active"
}
```

**响应示例**：
```json
{
  "success": true,
  "message": "预警更新成功"
}
```

#### 5.5 删除预警

**DELETE** `/notification/alerts/{alert_id}`

删除指定的预警设置。

**路径参数**：
- `alert_id`: 预警ID

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "message": "预警删除成功"
}
```

### 6. 历史回测

#### 6.1 创建回测任务

**POST** `/backtest/create`

创建历史回测任务。

**请求头**：
```
Authorization: Bearer <token>
```

**请求参数**：
```json
{
  "stock_code": "sh.600000",
  "start_date": "2024-01-01",
  "end_date": "2024-12-31",
  "strategy": {
    "signal_types": ["一类买点", "二类买点"],
    "timeframes": ["1d"],
    "position_size": 0.3,
    "stop_loss": 0.05,
    "take_profit": 0.15
  }
}
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "task_id": "bt_20250817_001",
    "status": "running",
    "estimated_time": 30
  },
  "message": "回测任务已创建"
}
```

#### 6.2 获取回测结果

**GET** `/backtest/{task_id}/result`

获取回测任务的结果。

**路径参数**：
- `task_id`: 回测任务ID

**请求头**：
```
Authorization: Bearer <token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "task_id": "bt_20250817_001",
    "status": "completed",
    "stock_code": "sh.600000",
    "period": {
      "start_date": "2024-01-01",
      "end_date": "2024-12-31"
    },
    "performance": {
      "total_return": 23.45,
      "annual_return": 23.45,
      "max_drawdown": -12.3,
      "sharpe_ratio": 1.67,
      "win_rate": 68.5,
      "total_trades": 27,
      "winning_trades": 18,
      "losing_trades": 9
    },
    "trades": [
      {
        "entry_date": "2024-03-15",
        "exit_date": "2024-03-25",
        "entry_price": 11.80,
        "exit_price": 12.45,
        "return": 5.51,
        "signal_type": "一类买点",
        "hold_days": 10
      }
    ]
  }
}
```

### 7. 系统管理

#### 7.1 健康检查

**GET** `/health`

系统健康检查接口。

**响应示例**：
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "timestamp": "2025-08-17T08:00:00Z",
    "version": "1.0.0",
    "database": "connected",
    "redis": "connected"
  }
}
```

#### 7.2 系统统计

**GET** `/system/stats`

获取系统统计信息（管理员权限）。

**请求头**：
```
Authorization: Bearer <admin-token>
```

**响应示例**：
```json
{
  "success": true,
  "data": {
    "users": {
      "total": 1250,
      "active": 890,
      "new_today": 15
    },
    "stocks": {
      "total": 4856,
      "selected": 2341,
      "signals_today": 156
    },
    "system": {
      "uptime": "15 days",
      "memory_usage": "68%",
      "cpu_usage": "23%"
    }
  }
}
```

## 错误代码

| 错误代码 | HTTP状态码 | 描述 |
|---------|-----------|------|
| AUTH_REQUIRED | 401 | 需要用户认证 |
| INVALID_TOKEN | 401 | 无效的认证令牌 |
| PERMISSION_DENIED | 403 | 权限不足 |
| USER_NOT_FOUND | 404 | 用户不存在 |
| STOCK_NOT_FOUND | 404 | 股票不存在 |
| INVALID_PARAMS | 400 | 请求参数无效 |
| QUOTA_EXCEEDED | 429 | 配额超限 |
| SERVER_ERROR | 500 | 服务器内部错误 |

## 限流说明

API接口实施了限流机制：

- **免费用户**: 100次/小时
- **基础会员**: 500次/小时  
- **高级会员**: 2000次/小时
- **至尊会员**: 10000次/小时

超出限制时返回HTTP 429状态码。

## SDK示例

### Python SDK

```python
import requests

class ChanglunAPI:
    def __init__(self, base_url, token):
        self.base_url = base_url
        self.token = token
        self.headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }
    
    def get_selected_stocks(self, page=1, limit=20):
        url = f"{self.base_url}/selected-stocks"
        params = {'page': page, 'limit': limit}
        response = requests.get(url, headers=self.headers, params=params)
        return response.json()
    
    def get_kline_data(self, stock_code, frequency='1d', limit=100):
        url = f"{self.base_url}/stocks/{stock_code}/kline"
        params = {'frequency': frequency, 'limit': limit}
        response = requests.get(url, headers=self.headers, params=params)
        return response.json()

# 使用示例
api = ChanglunAPI('http://localhost:5000/api', 'your-token')
stocks = api.get_selected_stocks()
kline = api.get_kline_data('sh.600000', '1d', 50)
```

### JavaScript SDK

```javascript
class ChanglunAPI {
    constructor(baseUrl, token) {
        this.baseUrl = baseUrl;
        this.token = token;
        this.headers = {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        };
    }
    
    async getSelectedStocks(page = 1, limit = 20) {
        const url = `${this.baseUrl}/selected-stocks`;
        const params = new URLSearchParams({ page, limit });
        const response = await fetch(`${url}?${params}`, {
            headers: this.headers
        });
        return response.json();
    }
    
    async getKlineData(stockCode, frequency = '1d', limit = 100) {
        const url = `${this.baseUrl}/stocks/${stockCode}/kline`;
        const params = new URLSearchParams({ frequency, limit });
        const response = await fetch(`${url}?${params}`, {
            headers: this.headers
        });
        return response.json();
    }
}

// 使用示例
const api = new ChanglunAPI('http://localhost:5000/api', 'your-token');
const stocks = await api.getSelectedStocks();
const kline = await api.getKlineData('sh.600000', '1d', 50);
```

## 更新日志

### v1.0.0 (2025-08-17)
- 初始版本发布
- 完整的用户认证系统
- 股票数据和技术分析API
- 预警通知功能
- 会员管理系统
- 历史回测功能

---

**注意**：本API文档会随着系统更新而持续更新，请关注版本变更。如有疑问，请联系技术支持。

