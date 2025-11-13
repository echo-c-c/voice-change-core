# RVC Index 文件功能 - 部署和使用指南

## 📋 功能概述

本次更新为 Voice Changer 系统添加了完整的 **RVC Index 文件支持**，允许管理员上传 `.index` 文件，并由客户端自动同步和使用。

### 🎯 Index 文件的作用

在 RVC（Retrieval-based Voice Conversion）模型中，index 文件用于：
- **特征检索**：使用 FAISS 向量索引快速查找相似音色特征
- **提升质量**：显著改善音色相似度和转换自然度
- **音色增强**：通过 `indexRatio` 参数控制音色强度（0-1）

**简单来说**：有 index 文件的模型音质和相似度会更好！

---

## 🚀 部署步骤

### 1️⃣ 数据库迁移

在服务器上执行 SQL 脚本，为 `models` 表添加 `index_filename` 字段：

```bash
# 连接到 MySQL 服务器
ssh root@42.194.185.115

# 执行迁移脚本
cd /path/to/voice-changer
mysql -u root -p voice_changer_license < database_migration_add_index_field.sql
```

或直接在 MySQL 客户端执行：

```sql
USE voice_changer_license;

ALTER TABLE models
ADD COLUMN index_filename VARCHAR(255) DEFAULT NULL
COMMENT 'Index文件名（用于RVC特征检索，可选）'
AFTER model_filename;

-- 验证
DESCRIBE models;
```

**预期结果**：
```
+-------------------+--------------+------+-----+---------+
| Field             | Type         | Null | Key | Default |
+-------------------+--------------+------+-----+---------+
| ...
| model_filename    | varchar(255) | NO   |     | NULL    |
| index_filename    | varchar(255) | YES  |     | NULL    | <-- 新增
| ...
+-------------------+--------------+------+-----+---------+
```

---

### 2️⃣ 更新授权服务器 (licence_server)

在服务器上更新授权服务器代码：

```bash
# 上传修改后的文件
scp licence_server/core/model_api.py root@42.194.185.115:/path/to/licence_server/core/

# 重启授权服务器
ssh root@42.194.185.115
cd /path/to/licence_server
pkill -f "python app.py"  # 或使用 systemctl stop
python app.py &  # 或使用 systemctl start
```

**修改内容**：
- ✅ `/api/v1/models/list` 返回 `index_filename` 字段
- ✅ `/api/v1/models/download/{slot_index}` 支持 `file_type=index`
- ✅ `/api/v1/models/info/{slot_index}` 包含 `index_filename` 信息

---

### 3️⃣ 更新管理员后台 (admin_server111)

在服务器上更新管理员后台代码：

```bash
# 上传修改后的文件
scp admin_server111/app.py root@42.194.185.115:/path/to/admin_server111/

# 重启管理员后台
ssh root@42.194.185.115
cd /path/to/admin_server111
pkill -f "python app.py"  # 或使用 systemctl stop
python app.py &  # 或使用 systemctl start
```

**修改内容**：
- ✅ `/admin/api/models/upload` 接收并保存 `indexFile` 文件
- ✅ `/admin/api/models/index/{slot_index}` 下载 index 文件
- ✅ `/admin/api/models` 列表包含 `index_filename` 和 `index_url`

---

### 4️⃣ 客户端自动同步

客户端（本地核心服务器）无需手动部署！启动时会自动同步。

修改的文件：
- `server/model_sync.py` - 已添加 index 文件下载逻辑

---

## 📝 使用指南

### 管理员：上传带 Index 的模型

#### 方法1：通过 Web 后台上传（推荐）

1. 登录管理后台：http://42.194.185.115:8001
2. 进入 **模型管理** 页面
3. 点击 **上传模型**
4. 填写表单：
   - **槽位索引**：1-99（不要与现有模型冲突）
   - **模型名称**：例如 "Tsukuyomi-chan"
   - **版本**：v1 或 v2
   - **描述**：模型说明
   - **类型**：RVC
   - **模型文件**：`.pth` 或 `.onnx` 文件
   - **Index 文件**（可选）：`.index` 文件  ⬅️ **新增！**
   - **缩略图**（可选）：`.png` 或 `.jpg`

5. 点击 **上传** 并等待完成

#### 方法2：通过 API 上传

使用 `curl` 或 Postman：

```bash
curl -X POST "http://42.194.185.115:8001/admin/api/models/upload" \
  -H "Cookie: session=<your_session_cookie>" \
  -F "slotIndex=4" \
  -F "name=My Voice Model" \
  -F "version=v2" \
  -F "description=Test model with index" \
  -F "voiceChangerType=RVC" \
  -F "modelFilename=model.onnx" \
  -F "uploadId=test123" \
  -F "chunkIndex=0" \
  -F "totalChunks=1" \
  -F "chunk=@model.onnx" \
  -F "thumbnail=@thumbnail.png" \
  -F "indexFile=@added_IVF512_Flat_nprobe_1_v2.index"
```

---

### 客户：自动同步和使用

#### 自动同步流程

客户端启动时会自动执行以下步骤：

1. **连接授权服务器**，获取远程模型列表（包含 index_filename）
2. **对比本地模型**，检查是否有新模型或更新
3. **下载新模型**：
   - ✅ 模型文件 (`.onnx` 或 `.pth`)
   - ✅ 缩略图 (`thumbnail.png`)
   - ✅ **Index 文件** (`.index`) ⬅️ **新功能！**
   - ✅ 参数配置 (`params.json`)
4. **保存到本地** `model_dir/{slot_index}/` 目录
5. **自动加载**：RVC Pipeline 会自动检测并使用 index 文件

#### 查看同步日志

客户端启动时会显示类似日志：

```
==================================================
Model Synchronization Started
模型同步开始
==================================================

[1/5] Fetching remote model list...
Found 3 models on server

[4/5] Downloading new models...
  [1/3] Downloading slot 1: Tsukuyomi-chan
    Progress: 100.0% (55782488/55782488 bytes)
    Downloading index file: added_IVF512_Flat_nprobe_1_v2.index
    Index progress: 100.0% (181223/181223 bytes)
    ✓ Index file downloaded: added_IVF512_Flat_nprobe_1_v2.index  <-- 成功！
  ✓ Downloaded successfully

==================================================
Model Synchronization Completed
模型同步完成
==================================================
  - Downloaded: 1
  - Verified: 2
```

#### 验证 Index 文件

检查本地模型目录：

```bash
cd model_dir/1/  # 槽位1的模型目录
ls -lh

# 应该看到：
# tsukuyomi_v2_40k_e100_simple.onnx        (模型文件)
# added_IVF512_Flat_nprobe_1_v2.index      (index文件) <-- 新增！
# thumbnail.png                             (缩略图)
# params.json                               (参数配置)
```

检查 `params.json` 内容：

```json
{
    "slotIndex": 1,
    "voiceChangerType": "RVC",
    "name": "Tsukuyomi-chan",
    "modelFile": "tsukuyomi_v2_40k_e100_simple.onnx",
    "indexFile": "added_IVF512_Flat_nprobe_1_v2.index",  <-- 新增！
    "iconFile": "thumbnail.png"
}
```

---

## 🔧 技术细节

### 文件存储结构

```
服务器 (admin_server111/models/)：
├── 1/
│   ├── tsukuyomi_v2_40k_e100_simple.onnx        (54 MB)
│   ├── added_IVF512_Flat_nprobe_1_v2.index      (177 KB) <-- Index文件
│   ├── thumbnail.png                             (50 KB)
│   └── params.json

客户端 (server/model_dir/)：
├── 1/
│   ├── tsukuyomi_v2_40k_e100_simple.onnx
│   ├── added_IVF512_Flat_nprobe_1_v2.index      <-- 自动同步
│   ├── thumbnail.png
│   └── params.json
```

### 数据库结构

```sql
-- models 表新增字段
CREATE TABLE models (
    id INT AUTO_INCREMENT PRIMARY KEY,
    slot_index INT NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    version VARCHAR(50) DEFAULT 'v1',
    voice_changer_type VARCHAR(32) NOT NULL,
    model_filename VARCHAR(255) NOT NULL,
    index_filename VARCHAR(255) DEFAULT NULL,  -- 新增！
    thumbnail_filename VARCHAR(255) DEFAULT NULL,
    params_json TEXT NOT NULL,
    file_size BIGINT DEFAULT NULL,
    md5_hash VARCHAR(32) DEFAULT NULL,
    is_active TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### API 端点变更

#### 授权服务器 (licence_server)

**1. 获取模型列表**
```
GET /api/v1/models/list?machine_id=xxx
Response:
{
    "success": true,
    "models": [
        {
            "slot_index": 1,
            "name": "Tsukuyomi-chan",
            "model_filename": "tsukuyomi.onnx",
            "index_filename": "added_IVF512.index",  <-- 新增！
            ...
        }
    ]
}
```

**2. 下载模型文件**
```
GET /api/v1/models/download/1?machine_id=xxx&file_type=index  <-- 新增 file_type
支持的 file_type：
- model (模型文件)
- thumbnail (缩略图)
- params (params.json)
- index (index文件) <-- 新增！
```

#### 管理员后台 (admin_server111)

**1. 上传模型**
```
POST /admin/api/models/upload
Form Data:
- chunk: 模型文件分块
- thumbnail: 缩略图（可选）
- indexFile: Index文件（可选）  <-- 新增！
- ...
```

**2. 下载 Index 文件**
```
GET /admin/api/models/index/{slot_index}  <-- 新增！
需要登录认证
```

---

## ⚙️ RVC Pipeline 自动加载

客户端的 RVC Pipeline 会自动检测和加载 index 文件：

### 代码位置

`server/voice_changer/RVC/pipeline/PipelineGenerator.py`（第107-108行）：

```python
# Index 文件路径
indexPath = os.path.join(params.model_dir, str(modelSlot.slotIndex), os.path.basename(modelSlot.indexFile))
index = _loadIndex(indexPath)  # 使用 faiss 加载
```

### 加载逻辑

```python
def _loadIndex(indexPath: str):
    # 检查文件是否存在
    if not os.path.exists(indexPath):
        print("[Voice Changer] Index file is not found")
        return None  # 没有 index 也能正常工作

    # 使用 faiss 加载 index
    try:
        index = faiss.read_index(indexPath)
        print("[Voice Changer] Index loaded successfully")
        return index
    except:
        print("[Voice Changer] Load index failed. Use no index.")
        return None
```

### 推理时使用 Index

`server/voice_changer/RVC/pipeline/Pipeline.py`（第188-200行）：

```python
# 如果有 index 且 indexRatio > 0，则使用特征检索
if self.index is not None and self.big_npy is not None and index_rate != 0:
    npy = feats[0].cpu().numpy()
    _, ix = self.index.search(npy, k=1)  # FAISS 向量检索
    # 混合原始特征和检索到的特征
    feats_mix = npy * (1 - index_rate) + self.big_npy[ix] * index_rate
```

---

## ✅ 测试验证

### 1. 测试上传（管理员）

```bash
# 准备测试文件
cd /path/to/test/
ls -lh
# model.onnx                      (54 MB)
# added_IVF512.index              (177 KB)
# thumbnail.png                   (50 KB)

# 上传测试
curl -X POST "http://42.194.185.115:8001/admin/api/models/upload" \
  -H "Cookie: session=..." \
  -F "slotIndex=99" \
  -F "name=Test Model" \
  -F "voiceChangerType=RVC" \
  -F "uploadId=test99" \
  -F "chunkIndex=0" \
  -F "totalChunks=1" \
  -F "chunk=@model.onnx" \
  -F "indexFile=@added_IVF512.index"

# 验证上传
curl "http://42.194.185.115:8001/admin/api/models" \
  -H "Cookie: session=..."

# 预期响应：
{
    "success": true,
    "models": [
        {
            "slot_index": 99,
            "name": "Test Model",
            "index_filename": "added_IVF512.index",  <-- 成功！
            "index_url": "/admin/api/models/index/99",
            ...
        }
    ]
}
```

### 2. 测试下载（客户端）

```bash
# 在客户端测试同步
cd /path/to/voice-changer/server
python model_sync.py http://42.194.185.115:8000 <your_machine_id>

# 观察日志：
# Downloading index file: added_IVF512.index
# Index progress: 100.0%
# ✓ Index file downloaded

# 验证文件
ls -lh model_dir/99/
# added_IVF512.index  <-- 成功下载！
```

### 3. 测试运行（使用模型）

```bash
# 启动核心服务器
cd server
python MMVCServerSIO.py

# 查看日志：
# [Voice Changer] Loading index...
# Try loading... model_dir/99/added_IVF512.index
# [Voice Changer] Index loaded successfully  <-- 成功加载！
# GENERATE PIPELINE with index
```

在 Web 界面中：
1. 选择槽位 99
2. 调整 **Index Ratio** 滑块（0-1）
3. 测试变声，应该听到更好的音质！

---

## 🐛 故障排除

### 问题 1：Index 文件上传失败

**症状**：
```json
{"success": false, "error": "Failed to save index file"}
```

**解决**：
1. 检查 `admin_server111/models/` 目录权限
2. 确认文件格式正确（通常是 `.index` 文件）
3. 查看服务器日志：`tail -f admin_server.log`

---

### 问题 2：客户端未下载 Index 文件

**症状**：
本地 `model_dir/{slot}/` 目录缺少 `.index` 文件

**解决**：
1. 检查授权服务器是否返回 `index_filename`：
   ```bash
   curl "http://42.194.185.115:8000/api/v1/models/list?machine_id=xxx"
   ```
2. 手动触发同步：
   ```bash
   python server/model_sync.py http://42.194.185.115:8000 <machine_id>
   ```
3. 检查网络连接和防火墙

---

### 问题 3：Index 加载失败

**症状**：
```
[Voice Changer] Load index failed. Use no index.
```

**原因**：
- Index 文件损坏或格式不正确
- 缺少 `faiss` 库

**解决**：
```bash
# 安装 faiss
pip install faiss-cpu

# 或 GPU 版本
pip install faiss-gpu

# 重新下载 index 文件
rm model_dir/1/*.index
python server/model_sync.py http://42.194.185.115:8000 <machine_id>
```

---

### 问题 4：数据库迁移失败

**症状**：
```sql
ERROR 1060: Duplicate column name 'index_filename'
```

**解决**：
字段已存在，无需重复执行迁移脚本。验证即可：
```sql
DESCRIBE models;
```

---

## 📊 性能优化建议

### Index 文件大小

典型大小：
- **RVC v1 模型**：100-300 KB
- **RVC v2 模型**：150-500 KB
- **高质量 Index**：1-2 MB

建议：
- ✅ 使用 IVF 索引（速度快）
- ✅ 保持文件在 1 MB 以内
- ❌ 避免过大的 Index 文件（影响加载速度）

### Index Ratio 调节

- **0.0**：不使用 index，速度最快，但音色可能不准
- **0.5**：平衡模式，推荐用于大多数场景
- **0.7-1.0**：强音色模式，音色最接近训练数据，但可能过拟合

建议：
- 先从 0.5 开始测试
- 根据实际效果调整（通过 Web 界面的 Index Ratio 滑块）

---

## 🔒 安全注意事项

1. **Index 文件校验**：
   - 管理员后台不验证 index 文件格式，请确保上传正确的 `.index` 文件
   - 建议在上传前先在本地测试加载

2. **文件大小限制**：
   - 建议在 Web 服务器中设置上传大小限制（例如 10 MB）
   - Nginx 配置：`client_max_body_size 10M;`

3. **存储空间管理**：
   - 定期清理无用的模型和 index 文件
   - 监控服务器磁盘空间

---

## 📚 相关文档

### 技术参考

- **FAISS 文档**：https://github.com/facebookresearch/faiss
- **RVC 项目**：https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI
- **Index 生成教程**：参考 RVC 官方文档

### 代码文件清单

| 文件路径 | 修改内容 | 说明 |
|---------|---------|------|
| `database_migration_add_index_field.sql` | ✅ 新增 | 数据库迁移脚本 |
| `admin_server111/app.py` | ✅ 修改 | 管理员后台上传接口 |
| `licence_server/core/model_api.py` | ✅ 修改 | 授权服务器下载接口 |
| `server/model_sync.py` | ✅ 修改 | 客户端模型同步逻辑 |
| `server/voice_changer/RVC/pipeline/PipelineGenerator.py` | ⚪ 无需修改 | 已有 index 加载逻辑 |

---

## ✨ 总结

### 新增功能

- ✅ 管理员可上传 `.index` 文件到服务器
- ✅ 客户端自动同步并下载 index 文件
- ✅ RVC Pipeline 自动检测并使用 index 进行特征检索
- ✅ 向后兼容：没有 index 的模型仍可正常工作

### 用户受益

- 🎵 **更好的音质**：使用 index 文件显著提升音色相似度
- 🚀 **自动同步**：无需手动配置，启动即可使用
- 🎛️ **灵活调节**：通过 Index Ratio 控制音色强度

### 部署清单

- ✅ 执行数据库迁移脚本
- ✅ 更新授权服务器代码并重启
- ✅ 更新管理员后台代码并重启
- ✅ 客户端更新代码（或自动拉取更新）
- ✅ 上传带 index 的模型测试

---

**文档版本**: v1.0
**最后更新**: 2025-11-07
**作者**: Claude Code
**支持**: 如有问题请联系技术支持或查看日志文件

---

🎉 **恭喜！您的 Voice Changer 系统现已支持 RVC Index 文件功能！**
