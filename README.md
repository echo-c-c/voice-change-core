# Voice Changer - 实时语音变声器（精简版）

## 📋 项目说明

这是Voice Changer的**干净精简版本**，包含运行核心服务器所需的全部文件。

### 🏗️ 架构说明

```
本地核心服务器 (localhost:18888)
        ↓ HTTP代理
授权服务器 (42.194.185.115:8000)
        ↓ MySQL
数据库 (42.194.185.115:3306)
```

**关键特性**：
- ✅ 核心服务器**不连接数据库**
- ✅ 所有认证/授权请求通过HTTP代理到授权服务器
- ✅ 数据库操作由授权服务器完成
- ✅ 简化部署，开箱即用

---

## 🚀 快速启动

### 方法1：双击启动（推荐）

直接双击 `启动.bat` 文件即可。

### 方法2：自定义端口

双击 `启动_自定义端口.bat`，然后输入端口号。

### 方法3：命令行启动

```bash
# 基本启动
python server\MMVCServerSIO.py

# 指定端口
python server\MMVCServerSIO.py -p 8888

# HTTPS模式
python server\MMVCServerSIO.py --https True
```

---

## 📂 目录结构

```
voice-changer-clean/
├── server/              # 核心服务器代码
│   ├── MMVCServerSIO.py       # 主启动文件
│   ├── requirements.txt       # Python依赖
│   ├── license_checker.py     # 授权检查器
│   ├── restapi/               # REST API模块
│   │   └── MMVC_Rest_Auth.py  # 认证API代理
│   ├── voice_changer/         # 语音变换核心
│   └── ...
│
├── client/demo/dist/    # 前端编译后的文件
│   ├── index.html             # 主页面
│   ├── index.js               # 前端脚本
│   └── assets/                # 静态资源
│
├── pretrain/            # 预训练模型
│   ├── hubert_base.pt         # Hubert模型
│   ├── content_vec_500.onnx   # ContentVec模型
│   ├── rmvpe.onnx             # RMVPE音高提取
│   └── ...
│
├── model_dir/           # 用户模型存储目录
├── logs/                # 日志目录
├── upload_dir/          # 上传文件目录
├── tmp_dir/             # 临时文件目录
│
├── 启动.bat             # 快速启动脚本
├── 启动_自定义端口.bat  # 自定义端口启动
└── README.md            # 说明文档（本文件）
```

---

## 🔧 环境要求

### Python环境

- **Python版本**: 3.10 或更高
- **推荐**: 使用 Anaconda/Miniconda

### 依赖安装

```bash
# 创建虚拟环境（可选）
conda create -n voice-changer python=3.10
conda activate voice-changer

# 安装依赖
pip install -r server\requirements.txt
```

### 主要依赖

- `uvicorn` - ASGI服务器
- `fastapi` - Web框架
- `python-socketio` - WebSocket支持
- `torch` - PyTorch深度学习框架
- `onnxruntime-gpu` - ONNX推理引擎
- `httpx` - HTTP客户端（用于代理请求）
- 更多见 `server\requirements.txt`

---

## 🔐 授权系统

### 授权检查流程

1. **启动时检查**：核心服务器启动时自动连接授权服务器
2. **授权验证**：检查当前机器是否已激活授权码
3. **自动激活**：如未授权，自动打开授权页面
4. **定期检查**：每小时自动验证授权状态

### 授权激活

如果是首次使用：
1. 启动服务器后，会自动打开授权页面
2. 输入授权码并激活
3. 授权码永久绑定到当前机器
4. 服务器继续启动

### 获取授权码

联系管理员或访问管理后台：
- **管理后台**: http://42.194.185.115:8001/
- **默认账号**: admin / admin123

---

## 🌐 访问应用

服务器启动后，访问：
- **本地访问**: http://localhost:18888/
- **局域网访问**: http://<你的IP>:18888/

---

## 📱 功能说明

### 用户功能

1. **用户注册/登录**：创建账号并登录
2. **授权码绑定**：将授权码绑定到账号
3. **语音变换**：实时变换语音
4. **模型管理**：上传、切换AI模型
5. **参数调节**：音高、音色、混响等

### API端点

所有API通过核心服务器代理到授权服务器：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/v1/auth/register` | POST | 用户注册 |
| `/api/v1/auth/login` | POST | 用户登录 |
| `/api/v1/auth/user-info` | GET | 获取用户信息 |
| `/api/v1/machine/info` | GET | 获取机器信息 |
| `/api/v1/license/activate` | POST | 激活授权码 |
| `/api/v1/license/machine-status` | GET | 查询授权状态 |
| `/api/v1/system/config` | GET | 系统配置 |

---

## ⚙️ 配置说明

### 环境变量

可以通过环境变量配置：

```bash
# Windows PowerShell
$env:LICENSE_SERVER_URL = "http://42.194.185.115:8000"

# Linux/macOS
export LICENSE_SERVER_URL=http://42.194.185.115:8000
```

### 配置文件

- `server/license/config.json` - 授权配置（已预配置，无需修改）

---

## 🐛 故障排除

### 问题1：无法连接到授权服务器

**症状**：
```
WARNING: Cannot connect to license server!
```

**解决**：
1. 检查网络连接
2. 确认授权服务器在线：访问 http://42.194.185.115:8000/
3. 检查防火墙是否阻止连接

### 问题2：授权失败

**症状**：
```
Authorization failed or timeout
```

**解决**：
1. 确保输入了正确的授权码
2. 检查授权码是否已过期
3. 确认授权码未被其他设备绑定

### 问题3：前端加载错误

**症状**：浏览器Console显示资源加载失败

**解决**：
1. 确认 `client/demo/dist` 目录存在
2. 清除浏览器缓存（Ctrl+Shift+Delete）
3. 强制刷新页面（Ctrl+Shift+R）

### 问题4：Python依赖错误

**症状**：
```
ModuleNotFoundError: No module named 'xxx'
```

**解决**：
```bash
pip install -r server\requirements.txt
```

---

## 📊 系统要求

### 最低配置

- **CPU**: Intel i5 或同等处理器
- **内存**: 8GB RAM
- **存储**: 5GB 可用空间
- **系统**: Windows 10/11, Linux, macOS

### 推荐配置

- **CPU**: Intel i7 或更高
- **内存**: 16GB RAM
- **GPU**: NVIDIA RTX 2060 或更高（支持CUDA加速）
- **存储**: 10GB 可用空间

---

## 📝 更新日志

### v2.0.0 - 2025-10-30
- ✅ 重构为代理模式架构
- ✅ 核心服务器不再连接数据库
- ✅ 所有认证请求代理到授权服务器
- ✅ 修复前端API连接问题
- ✅ 优化授权检查逻辑
- ✅ 创建精简版项目结构

---

## 📞 技术支持

### 远程服务

- **授权服务器**: http://42.194.185.115:8000/
- **管理后台**: http://42.194.185.115:8001/

### 相关文档

- **部署文档**: `server/license/README.md`
- **API文档**: 启动后访问 http://localhost:18888/docs

---

## ⚠️ 注意事项

1. **授权绑定**：授权码一旦激活，将永久绑定到当前机器
2. **网络连接**：需要能够访问授权服务器（42.194.185.115:8000）
3. **Python环境**：确保安装了所有依赖包
4. **模型文件**：首次启动会自动下载部分模型
5. **防火墙**：如需局域网访问，需开放对应端口

---

## 📄 许可证

本软件基于原项目的许可证。详见原项目文档。

---

**最后更新**: 2025-10-30
**版本**: v2.0.0
**状态**: 生产就绪
