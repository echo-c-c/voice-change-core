# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个**实时语音变声器**项目,采用代理模式架构。核心服务器不连接数据库,所有认证/授权请求通过HTTP代理到远程授权服务器。

### 架构说明

```
本地核心服务器 (localhost:18888)
        ↓ HTTP代理
授权服务器 (42.194.185.115:8000)
        ↓ MySQL
数据库 (42.194.185.115:3306)
```

**关键特性**:
- 核心服务器不连接数据库
- 所有认证/授权请求通过HTTP代理
- 支持多种语音转换模型 (RVC-v1/v2, SoVITS, DDSP-SVC等)
- 实时音频处理和变声
- Web界面 + Socket.IO实时通信

## 技术栈

### 后端 (Python)
- **框架**: FastAPI + Uvicorn + Socket.IO
- **深度学习**: PyTorch 2.0.1, ONNX Runtime GPU
- **音频处理**: librosa, sounddevice, resampy
- **HTTP客户端**: httpx (用于代理请求)
- **Python版本**: 3.10+

### 前端 (TypeScript + React)
- **框架**: React 18 + TypeScript 5
- **构建工具**: Webpack 5
- **UI库**: FontAwesome图标
- **音频处理**: @dannadori/voice-changer-client-js, onnxruntime-web
- **实时通信**: socket.io-client

## 常用命令

### 服务器开发

```bash
# 安装Python依赖
pip install -r server\requirements.txt

# 启动服务器 (默认端口18888)
python server\MMVCServerSIO.py

# 指定端口启动
python server\MMVCServerSIO.py -p 8888

# HTTPS模式启动
python server\MMVCServerSIO.py --https True

# 调试模式 (显示详细日志)
python server\MMVCServerSIO.py --logLevel info

# 指定监听地址 (允许局域网访问)
python server\MMVCServerSIO.py --host 0.0.0.0
```

### Windows 快速启动

项目根目录没有 `.bat` 启动脚本，请直接使用 Python 命令：

```bash
# 在项目根目录执行
# 默认配置启动 (端口18888，监听127.0.0.1)
python server\MMVCServerSIO.py

# 允许局域网访问
python server\MMVCServerSIO.py --host 0.0.0.0

# 自定义端口
python server\MMVCServerSIO.py -p 8888
```

### 前端开发

```bash
# 进入前端目录
cd client\demo

# 安装依赖
npm install

# 开发模式 (带热重载，推荐用于开发)
npm run start

# 构建生产版本 (输出到 dist/)
npm run build:prod

# 构建开发版本 (输出到 dist/)
npm run build:dev

# 完整开发和部署流程
# 1. 修改前端代码 (client/demo/src/)
# 2. 构建前端
npm run build:dev
# 3. 重启服务器
# 服务器会自动从 client/demo/dist/ 读取前端文件
# (通过 server/const.py 的 getFrontendPath() 函数定位)

# 注意：还有 Web 特定版本的构建命令
npm run build:web:dev    # 输出到 client/demo/dist_web/
npm run build:web:prod   # 输出到 client/demo/dist_web/
```

### 前端库开发 (voice-changer-client-js)

```bash
cd client\lib

# 构建开发版本
npm run build:dev

# 构建生产版本
npm run build:prod

# 构建AudioWorklet
npm run build:worklet:dev
```

## 项目结构

### 服务器端 (server/)

```
server/
├── MMVCServerSIO.py           # 主入口文件,启动FastAPI+SocketIO服务器
├── requirements.txt           # Python依赖清单
├── license_checker.py         # 授权检查器,连接授权服务器验证
├── const.py                   # 常量定义
├── voice_changer/             # 语音变换核心模块
│   ├── VoiceChangerManager.py     # 语音变换管理器
│   ├── VoiceChanger.py            # 语音变换主类
│   ├── ModelSlotManager.py        # 模型插槽管理
│   └── RVC/                       # RVC模型实现
│       ├── RVC.py                 # RVC v1/v2实现
│       ├── PitchExtractor.py      # 音高提取器 (RMVPE, Crepe等)
│       └── pipeline.py            # RVC推理管线
├── restapi/                   # REST API端点
│   ├── MMVC_Rest.py               # 主REST路由
│   ├── MMVC_Rest_Auth.py          # 认证API代理
│   ├── MMVC_Rest_VoiceChanger.py  # 语音变换API
│   └── MMVC_Rest_Fileuploader.py  # 文件上传API
├── sio/                       # Socket.IO模块
│   └── MMVC_SocketIOApp.py        # SocketIO应用
├── downloader/                # 模型下载器
├── mods/                      # 模块化功能
│   ├── ssl/                       # SSL证书生成
│   ├── web/dist/                  # 前端静态文件部署目录
│   └── log_control.py             # 日志控制
└── license/                   # 授权相关
    └── machine_fingerprint.py     # 机器指纹生成
```

### 前端 (client/)

```
client/
├── lib/                       # 核心客户端库 (@dannadori/voice-changer-client-js)
│   ├── src/                      # TypeScript源码
│   │   ├── VoiceChangerClient.ts     # 主客户端类
│   │   ├── const.ts                  # 前端常量
│   │   └── hooks/                    # React Hooks
│   └── worklet/                  # AudioWorklet处理器
│
└── demo/                      # Web界面
    ├── src/
    │   ├── 000_index.tsx             # 应用入口
    │   ├── 001_provider/             # React Context Providers
    │   │   ├── 001_AppRootProvider.tsx    # 应用根Provider
    │   │   ├── 001_AppStateProvider.tsx   # 全局状态管理
    │   │   ├── 002_AuthProvider.tsx       # 认证状态管理
    │   │   └── 900_ErrorBoundary.tsx      # 错误边界
    │   ├── components/
    │   │   ├── auth/                     # 认证相关组件
    │   │   │   ├── LoginPage.tsx            # 登录页
    │   │   │   ├── RegisterPage.tsx         # 注册页
    │   │   │   └── AuthFlow.tsx             # 认证流程
    │   │   └── demo/                     # 主应用组件
    │   │       ├── 010_Demo.tsx             # 主演示组件
    │   │       ├── 001_GuiStateProvider.tsx # GUI状态管理
    │   │       └── components2/             # 子组件
    │   │           ├── 001_HeaderArea.tsx       # 顶部区域
    │   │           ├── 100_ModelSlotArea.tsx    # 模型槽位区
    │   │           ├── 101-1_TuningArea.tsx     # 调音区
    │   │           ├── 101-2_IndexArea.tsx      # 索引区
    │   │           ├── 102-3_DeviceArea.tsx     # 设备选择区
    │   │           └── ...                      # 其他配置组件
    │   ├── pages/                    # 页面组件
    │   │   ├── SettingsPage.tsx         # 设置页面
    │   │   └── MyVoicesPage.tsx         # 我的声音页面
    │   ├── hooks/                    # 自定义Hooks
    │   │   └── useMessageBuilder.ts     # 消息构建器
    │   ├── styles/                   # 样式文件
    │   │   └── layoutStyles.css         # 布局样式
    │   └── css/                      # CSS文件
    │       └── App.css                  # 主应用样式
    ├── dist/                      # 标准版构建输出 (服务器从这里读取!)
    ├── dist_web/                  # Web版构建输出
    ├── webpack.dev.js             # 标准版开发配置
    ├── webpack.prod.js            # 标准版生产配置
    ├── webpack_web.dev.js         # Web版开发配置
    └── webpack_web.prod.js        # Web版生产配置
```

### 其他目录

```
pretrain/                      # 预训练模型
├── hubert_base.pt                # Hubert模型
├── content_vec_500.onnx          # ContentVec模型 (ONNX)
├── rmvpe.pt / rmvpe.onnx         # RMVPE音高提取模型
├── crepe_onnx_full.onnx          # Crepe音高提取 (Full)
└── nsf_hifigan/                  # NSF-HiFiGAN声码器

model_dir/                     # 用户上传的模型
logs/                          # 日志文件
upload_dir/                    # 上传文件临时存储
tmp_dir/                       # 临时文件

licence_server/                # 授权服务器源码（Django项目）
admin_server111/               # 管理后台源码
layout/                        # 布局相关文件

# 项目文档
UI优化建议文档.md               # UI优化建议
DATABASE_IMPORT_GUIDE.md       # 数据库导入指南
INDEX_FILE_FEATURE_README.md   # 索引文件功能说明
```

## 关键概念

### 1. 授权系统

**授权检查流程**:
1. 服务器启动时,`license_checker.py` 连接授权服务器
2. 使用机器指纹 (`machine_fingerprint.py`) 生成唯一设备ID
3. 检查当前机器的授权状态
4. 如未授权,自动打开授权页面
5. 授权后,每小时自动验证一次

**授权激活步骤**:
1. 首次启动服务器时,会自动打开授权页面
2. 输入授权码并激活
3. 授权码将永久绑定到当前机器
4. 服务器继续启动

**管理后台访问**:
- **地址**: http://42.194.185.115:8001/
- **默认账号**: admin
- **默认密码**: admin123
- **用途**: 生成和管理授权码

**重要文件**:
- `server/license_checker.py`: 授权检查逻辑
- `server/restapi/MMVC_Rest_Auth.py`: 认证API代理,转发所有认证请求到授权服务器
- `server/license/machine_fingerprint.py`: 机器指纹生成

### 2. 语音变换流程

```
音频输入 → 音高提取 (F0 Detector) → 特征提取 (Hubert/ContentVec)
  → 模型推理 (RVC/SoVITS) → 声码器 (NSF-HiFiGAN) → 音频输出
```

**关键参数**:
- `f0Detector`: 音高检测算法 (rmvpe_onnx推荐, crepe备选)
- `pitchShift`: 音高偏移 (半音)
- `indexRatio`: 索引混合比例 (音色强度)
- `extraConvertSize`: 额外转换大小 (提升音质)
- `gpu`: GPU设备编号 (CPU=-1)

### 3. 前端状态管理

**主要Context**:
- `AppStateProvider`: 全局应用状态 (服务器配置、模型槽位等)
- `AuthProvider`: 用户认证状态 (登录状态、用户信息)
- `GuiStateProvider`: GUI交互状态 (对话框、加载状态等)

**状态同步**:
- Socket.IO实时通信同步服务器状态变化
- REST API用于初始加载和配置修改

## 环境变量配置

项目支持通过环境变量进行配置：

### Windows (PowerShell)
```powershell
$env:LICENSE_SERVER_URL = "http://42.194.185.115:8000"
```

### Windows (CMD)
```cmd
set LICENSE_SERVER_URL=http://42.194.185.115:8000
```

### Linux/macOS
```bash
export LICENSE_SERVER_URL=http://42.194.185.115:8000
```

### 主要环境变量
- `LICENSE_SERVER_URL`: 授权服务器地址 (默认: http://42.194.185.115:8000)
- 配置文件: `server/license/config.json` (已预配置,通常无需修改)

## 系统要求

### 最低配置
- **CPU**: Intel i5 或同等处理器
- **内存**: 8GB RAM
- **存储**: 5GB 可用空间
- **系统**: Windows 10/11, Linux, macOS
- **Python**: 3.10 或更高
- **网络**: 能够访问授权服务器 (42.194.185.115:8000)

### 推荐配置
- **CPU**: Intel i7 或更高
- **内存**: 16GB RAM
- **GPU**: NVIDIA RTX 2060 或更高 (支持CUDA加速)
- **存储**: 10GB 可用空间
- **Python**: 3.10+
- **CUDA**: 11.7 或更高 (可选,用于GPU加速)

### 依赖环境
- **Anaconda/Miniconda**: 推荐用于Python环境管理
- **Node.js**: 14.0+ (前端开发需要)
- **npm**: 6.0+ (前端开发需要)

## 开发注意事项

### 后端开发

1. **授权代理模式**:
   - 所有用户认证相关API都在 `restapi/MMVC_Rest_Auth.py` 中
   - 使用 `httpx` 异步客户端转发请求到授权服务器
   - 不要在核心服务器直接连接数据库
   - 授权中间件在 `MMVC_Rest.py:62-99` 中定义

2. **静态文件服务**:
   - 前端文件通过 `getFrontendPath()` 函数定位 (见 `const.py:55-62`)
   - 开发模式下从 `client/demo/dist/` 读取
   - 打包模式下从 `sys._MEIPASS/dist` 读取
   - 其他静态目录: `/tmp`, `/upload_dir`, `/model_dir_static`

3. **模型加载**:
   - 模型文件较大,注意异步加载和错误处理
   - 支持热切换模型,不需要重启服务器
   - 模型类型定义在 `const.py` 的 `VoiceChangerType`

4. **音频处理**:
   - 使用 PyTorch 处理音频张量
   - GPU加速需要正确配置CUDA
   - 注意音频采样率转换 (输入→模型→输出)
   - 音频处理核心在 `voice_changer/` 目录

5. **错误处理**:
   - Socket.IO通信需要捕获异常并发送错误消息
   - 授权服务器连接失败时提供友好提示
   - 日志系统使用 `VoiceChangaerLogger` (注意拼写!)

### 前端开发

1. **构建部署流程**:
   ```bash
   cd client/demo

   # 1. 修改前端代码 (client/demo/src/)
   # 2. 构建到 dist/ 目录
   npm run build:dev
   # 3. 重启服务器
   # 服务器会自动从 client/demo/dist/ 读取
   # (通过 server/const.py 的 getFrontendPath() 函数)
   ```

2. **开发模式**:
   ```bash
   # 推荐: 使用开发服务器 (带热重载)
   npm run start
   # 访问 webpack-dev-server 提供的地址
   ```

3. **TypeScript配置**:
   - 使用路径别名: `@/*` 指向 `src/*`
   - 严格模式开启,注意类型安全

4. **AudioWorklet** (在 `client/lib/` 中):
   ```bash
   cd client/lib
   npm run build:worklet:dev
   ```
   - 音频处理在独立线程执行
   - 与主线程通过 `postMessage` 通信

5. **组件规范**:
   - 使用功能式组件 + Hooks
   - 复杂状态用 Context 管理
   - 组件文件名格式: `序号_描述.tsx` (如 `101-1_TuningArea.tsx`)
   - Provider组件在 `001_provider/` 目录
   - 页面组件在 `pages/` 目录

### 样式和UI

1. **现有风格**:
   - 渐变粉色主题色 (#ff00ff系列)
   - 卡片式布局
   - 动画输入框组件 (AnimeInput, AnimeButton)

2. **优化建议** (参考`UI优化建议文档.md`):
   - 使用CSS变量系统统一颜色和间距
   - 添加加载状态和微交互动画
   - 改进响应式布局
   - 增强无障碍性 (ARIA标签)

## 测试和调试

### 后端调试

```bash
# 启用详细日志
python server\MMVCServerSIO.py --logLevel info

# 查看日志文件
type vcclient.log
```

### 前端调试

1. 使用浏览器DevTools
2. Socket.IO消息在Network面板查看
3. React DevTools查看组件状态

### 常见问题

1. **授权服务器连接失败**:
   - **症状**: `WARNING: Cannot connect to license server!`
   - **解决**:
     - 检查网络连接
     - 确认授权服务器在线: 访问 http://42.194.185.115:8000/
     - 检查防火墙是否阻止连接
     - 确认环境变量 `LICENSE_SERVER_URL` 配置正确

2. **授权失败或超时**:
   - **症状**: `Authorization failed or timeout`
   - **解决**:
     - 确保输入了正确的授权码
     - 检查授权码是否已过期
     - 确认授权码未被其他设备绑定
     - 访问管理后台 (http://42.194.185.115:8001/) 检查授权码状态

3. **模型加载失败**:
   - **症状**: 日志中显示模型加载错误
   - **解决**:
     - 确认`pretrain/`目录存在所需模型
     - 检查模型文件完整性 (文件大小是否正常)
     - 查看日志中的详细错误信息: `type vcclient.log`
     - 首次启动会自动下载部分模型,请耐心等待

4. **前端资源404**:
   - **症状**: 浏览器Console显示资源加载失败
   - **解决**:
     - 确认 `client/demo/dist/` 目录包含前端构建文件
     - 重新构建前端资源:
       ```bash
       cd client\demo
       npm run build:dev
       ```
     - 清除浏览器缓存 (Ctrl+Shift+Delete)
     - 强制刷新页面 (Ctrl+Shift+R)
     - 检查 `getFrontendPath()` 函数返回的路径 (在 `server/const.py`)

5. **音频延迟过高**:
   - **症状**: 实时变声延迟明显
   - **解决**:
     - 调整`extraConvertSize`参数 (降低可减少延迟,但可能影响音质)
     - 使用更快的F0检测器 (rmvpe_onnx推荐)
     - 启用GPU加速 (设置`gpu`参数)
     - 降低输入缓冲区大小

6. **Python依赖错误**:
   - **症状**: `ModuleNotFoundError: No module named 'xxx'`
   - **解决**:
     ```bash
     # 重新安装依赖
     pip install -r server\requirements.txt

     # 如果有CUDA GPU,安装GPU版本
     pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
     ```

7. **端口被占用**:
   - **症状**: `Address already in use`
   - **解决**:
     - 指定其他端口: `python server\MMVCServerSIO.py -p 8888`
     - 或关闭占用端口的程序:
       ```bash
       # Windows查找占用端口的进程
       netstat -ano | findstr :18888
       # 结束进程 (替换PID为实际进程ID)
       taskkill /PID <PID> /F
       ```

## API端点参考

### REST API (FastAPI)

- `GET /`: 主页面 (返回前端HTML)
- `POST /api/v1/auth/register`: 用户注册 (代理到授权服务器)
- `POST /api/v1/auth/login`: 用户登录 (代理到授权服务器)
- `GET /api/v1/auth/user-info`: 获取用户信息 (代理)
- `POST /api/v1/license/activate`: 激活授权码 (代理)
- `GET /api/v1/license/machine-status`: 查询机器授权状态 (代理)
- `GET /api/voice-changer/info`: 获取服务器信息
- `POST /api/voice-changer/update-settings`: 更新语音变换设置
- `POST /api/uploader`: 上传文件 (模型、音频等)

### Socket.IO事件

- `connect`: 客户端连接
- `request_message`: 客户端请求服务器信息
- `voice-changer-command`: 语音变换命令
- `response`: 服务器响应

## 部署说明

### 生产部署

1. **准备环境**:
   ```bash
   # Python 3.10+
   # CUDA (可选,用于GPU加速)
   ```

2. **安装依赖**:
   ```bash
   pip install -r server\requirements.txt
   ```

3. **构建前端**:
   ```bash
   cd client\demo
   npm run build:prod
   # 构建输出在 client/demo/dist/
   # 服务器会自动从这里读取 (通过 getFrontendPath())
   ```

4. **下载模型**:
   - 确保`pretrain/`目录包含所需模型
   - 首次启动会自动下载部分模型

5. **启动服务**:
   ```bash
   python server\MMVCServerSIO.py -p 18888 --host 0.0.0.0
   ```

6. **访问应用**:
   - 本地: `http://localhost:18888`
   - 局域网: `http://<服务器IP>:18888`

### Windows启动说明

项目根目录**没有批处理文件**，请使用 Python 命令启动：

```bash
# 在项目根目录执行
python server\MMVCServerSIO.py

# 或指定参数
python server\MMVCServerSIO.py -p 18888 --host 0.0.0.0
```

注意：某些子目录（如 `client/demo-html5/`）可能包含启动脚本，但主项目不使用。

### 首次使用授权流程

1. 启动服务器后,系统会自动检测授权状态
2. 如未授权,会自动打开授权页面
3. 在授权页面输入授权码并激活
4. 授权码将永久绑定到当前机器 (基于机器指纹)
5. 授权成功后,服务器继续启动并每小时自动验证
6. 访问管理后台 (http://42.194.185.115:8001/) 可以生成和管理授权码

## 贡献指南

1. **代码风格**:
   - Python: 遵循PEP 8
   - TypeScript: 使用ESLint和Prettier

2. **提交规范**:
   - 清晰描述改动内容和原因
   - 测试通过后再提交

3. **文档更新**:
   - 新增功能需更新相关文档
   - API变更需更新API文档

## 外部资源

- **授权服务器**: http://42.194.185.115:8000
- **管理后台**: http://42.194.185.115:8001 (admin/admin123)
- **API文档**: 启动服务后访问 `/docs` (FastAPI自动生成)

## 相关技术文档

- **PyTorch**: https://pytorch.org/docs/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Socket.IO**: https://socket.io/docs/
- **React**: https://react.dev/
- **Webpack**: https://webpack.js.org/

## 更新日志

### v2.0.0 - 2025-10-30
- ✅ 重构为代理模式架构
- ✅ 核心服务器不再连接数据库
- ✅ 所有认证/授权请求通过HTTP代理到授权服务器
- ✅ 修复前端API连接问题
- ✅ 优化授权检查逻辑
- ✅ 创建精简版项目结构

### 未来计划
- 🔄 支持更多语音转换模型
- 🔄 优化实时性能和延迟
- 🔄 改进Web界面用户体验
- 🔄 添加更多音频效果和滤镜

---

**最后更新**: 2025-11-07
**项目版本**: v2.0.0
