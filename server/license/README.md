# Voice Changer 授权系统

完整的授权验证系统，包括云端API服务器、Web管理后台和客户端集成。

## 系统架构

```
┌─────────────────┐      ┌──────────────────┐      ┌──────────────┐
│  Voice Changer  │ ───> │  授权API服务器   │ <──> │ MySQL数据库  │
│   客户端应用    │      │  (FastAPI)       │      │              │
└─────────────────┘      └──────────────────┘      └──────────────┘
                                  ^
                                  │
                         ┌────────┴─────────┐
                         │  Web管理后台     │
                         │  (Flask)         │
                         └──────────────────┘
```

## 功能特性

### 授权API服务器
- ✅ 授权码激活与机器绑定
- ✅ 在线验证授权
- ✅ 设备解绑
- ✅ 离线验证token（7-30天）
- ✅ 授权状态查询
- ✅ 机器指纹生成（CPU+主板+MAC）
- ✅ RSA签名验证
- ✅ AES-256加密存储

### Web管理后台
- ✅ 管理员登录认证
- ✅ 授权码管理（生成/禁用/删除）
- ✅ 设备管理（查看/强制解绑）
- ✅ 验证日志查询
- ✅ 统计仪表盘
- ✅ 响应式界面设计

### 客户端集成
- ✅ 本地授权信息加密存储
- ✅ 自动心跳验证（可配置间隔）
- ✅ 离线模式支持
- ✅ 网络断线容错

## 快速开始

### 1. 环境要求

```bash
Python 3.10+
MySQL 8.0+
```

### 2. 安装依赖

```bash
pip install fastapi uvicorn flask flask-cors pymysql cryptography pyjwt requests
```

### 3. 配置数据库

编辑 `config.json` 文件：

```json
{
  "database": {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "123456",
    "database": "voice_changer_license"
  }
}
```

### 4. 初始化数据库

```bash
# 方式1：自动初始化（启动服务器时自动执行）
python start_license_server.py

# 方式2：手动导入SQL
mysql -u root -p < database.sql
```

### 5. 启动服务

#### 启动授权API服务器（端口8000）
```bash
cd server/license
python start_license_server.py
```

访问 API 文档：http://localhost:8000/docs

#### 启动管理后台（端口8001）
```bash
cd server/admin
python start_admin_server.py
```

访问管理后台：http://localhost:8001
- 默认账号：admin
- 默认密码：admin123

## 使用指南

### 生成测试授权码

```bash
cd server/license

# 生成5个标准版授权码（永久）
python generate_test_license.py -n 5 -t standard -d 1

# 生成专业版授权码（3设备，365天有效）
python generate_test_license.py -n 1 -t professional -d 3 -e 365
```

### 测试授权系统

```bash
cd server/license

# 运行完整测试
python test_license.py
```

### 客户端集成示例

```python
from license.client_license import get_license_manager

# 获取授权管理器
manager = get_license_manager()

# 检查是否已授权
if not manager.is_licensed():
    # 激活授权码
    success, message = manager.activate("TEST-AAAA-BBBB-CCCC-DDDD")
    if success:
        print("激活成功")
    else:
        print(f"激活失败: {message}")

# 获取授权信息
license_info = manager.get_license_info()
print(f"授权码: {license_info['license_key']}")
print(f"设备名: {license_info['device_name']}")
```

## API文档

### 授权API端点

#### 1. 激活授权
```http
POST /api/v1/license/activate
Content-Type: application/json

{
  "license_key": "授权码",
  "machine_id": "机器唯一标识",
  "device_name": "设备名称"
}
```

#### 2. 验证授权
```http
POST /api/v1/license/validate
Content-Type: application/json

{
  "license_key": "授权码",
  "machine_id": "机器唯一标识"
}
```

#### 3. 解绑设备
```http
POST /api/v1/license/deactivate
Content-Type: application/json

{
  "license_key": "授权码",
  "machine_id": "机器唯一标识"
}
```

#### 4. 获取离线token
```http
POST /api/v1/license/offline-token
Content-Type: application/json

{
  "license_key": "授权码",
  "machine_id": "机器唯一标识",
  "days": 30
}
```

#### 5. 查询授权状态
```http
GET /api/v1/license/status?license_key=xxx&machine_id=xxx
```

## 数据库结构

### licenses（授权码表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| license_key | VARCHAR(64) | 授权码 |
| product_type | VARCHAR(32) | 产品类型 |
| created_at | TIMESTAMP | 创建时间 |
| expires_at | TIMESTAMP | 过期时间 |
| max_devices | INT | 最大设备数 |
| is_active | BOOLEAN | 是否激活 |
| notes | TEXT | 备注 |

### device_bindings（设备绑定表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| license_id | INT | 关联授权码ID |
| machine_id | VARCHAR(128) | 机器唯一标识 |
| device_name | VARCHAR(255) | 设备名称 |
| first_activated_at | TIMESTAMP | 首次激活时间 |
| last_validated_at | TIMESTAMP | 最后验证时间 |
| is_online | BOOLEAN | 是否在线 |
| offline_token | TEXT | 离线验证令牌 |
| offline_expires_at | TIMESTAMP | 离线令牌过期时间 |

### validation_logs（验证日志表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | BIGINT | 主键 |
| license_id | INT | 授权码ID |
| machine_id | VARCHAR(128) | 机器标识 |
| action | VARCHAR(32) | 操作类型 |
| ip_address | VARCHAR(45) | IP地址 |
| created_at | TIMESTAMP | 创建时间 |
| result | VARCHAR(32) | 结果 |
| error_msg | TEXT | 错误信息 |

## 安全特性

1. **机器指纹绑定**: 基于CPU、主板、MAC地址生成唯一标识
2. **RSA签名**: 使用2048位RSA密钥签名验证
3. **AES-256加密**: 本地授权信息加密存储
4. **JWT Token**: 离线验证使用JWT防伪造
5. **防篡改**: 时间戳验证，防止系统时间篡改
6. **顶号限制**: 限制同一授权码的同时在线设备数

## 配置说明

### config.json 配置项

```json
{
  "database": {
    "host": "localhost",          // MySQL主机
    "port": 3306,                 // MySQL端口
    "user": "root",               // 数据库用户
    "password": "123456",         // 数据库密码
    "database": "voice_changer_license",  // 数据库名
    "charset": "utf8mb4",         // 字符集
    "pool_size": 10               // 连接池大小
  },
  "license_server": {
    "host": "0.0.0.0",            // 监听地址
    "port": 8000,                 // 监听端口
    "api_prefix": "/api/v1",      // API前缀
    "cors_origins": ["*"]         // CORS允许来源
  },
  "admin_server": {
    "host": "0.0.0.0",            // 监听地址
    "port": 8001,                 // 监听端口
    "secret_key": "your-secret-key"  // Session密钥
  },
  "security": {
    "offline_token_days": 30,     // 离线token有效天数
    "heartbeat_interval_minutes": 30,  // 心跳间隔（分钟）
    "rsa_key_size": 2048,         // RSA密钥长度
    "aes_key_size": 256           // AES密钥长度
  }
}
```

## 部署建议

### 开发环境
- 授权服务器：http://localhost:8000
- 管理后台：http://localhost:8001

### 生产环境
1. 使用HTTPS加密通信
2. 修改默认管理员密码
3. 配置防火墙规则
4. 启用日志轮转
5. 定期备份数据库
6. 使用Nginx反向代理
7. 使用Supervisor/Systemd管理进程

### Nginx配置示例

```nginx
server {
    listen 443 ssl;
    server_name license.yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /admin/ {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查MySQL服务是否运行
   - 确认config.json中的数据库配置正确
   - 检查防火墙设置

2. **授权验证失败**
   - 确保授权服务器正在运行
   - 检查网络连接
   - 查看validation_logs表中的错误信息

3. **离线token无效**
   - 检查系统时间是否正确
   - 确认token未过期
   - 验证机器ID是否匹配

## 技术支持

如有问题，请查看：
1. API文档：http://localhost:8000/docs
2. 验证日志：管理后台 -> 验证日志
3. 系统日志：查看控制台输出

## 许可证

本授权系统为Voice Changer项目的商业化组件，遵循项目主许可证。

---

**版本**: 1.0.0  
**最后更新**: 2025-10-17

