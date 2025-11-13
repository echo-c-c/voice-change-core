# 管理后台部署指南

## 📋 概述

本文档说明如何将修复后的管理后台代码部署到远程服务器，实现**双重保障机制**。

---

## 🔧 双重保障机制

### 第一重保障：本地客户端自动修复
- **文件**: `server/voice_changer/RVC/RVCModelSlotGenerator.py`
- **作用**: 从服务器下载模型时，本地自动解析并修复配置
- **状态**: ✅ 已完成

### 第二重保障：服务器端生成完整配置
- **文件**: `admin_server111/app.py`
- **作用**: 上传模型时，服务器直接生成完整的 params.json
- **状态**: ✅ 已完成（需部署到服务器）

---

## 📦 需要上传的文件

### 单个文件
```
admin_server111/app.py
```

**修改内容**：
1. **Line 14**: 添加 `import torch` 导入
2. **Line 514-597**: 新增 `parse_rvc_model_config()` 函数
3. **Line 724-760**: 修改 `upload_model()` 函数，调用解析函数

---

## 🚀 部署步骤

### 方法 1: 直接替换文件（推荐）

```bash
# 1. 连接到服务器
ssh user@42.194.185.115

# 2. 备份原文件
cd /path/to/admin_server111
cp app.py app.py.backup_$(date +%Y%m%d)

# 3. 上传新文件
# 在本地执行：
scp admin_server111/app.py user@42.194.185.115:/path/to/admin_server111/

# 4. 重启管理后台
sudo systemctl restart admin-server
# 或
pkill -f "python.*admin_server111"
cd /path/to/admin_server111 && nohup python app.py &
```

### 方法 2: 手动修改（不推荐）

如果无法直接上传文件，可以手动编辑：

1. 在 `import` 部分添加：
```python
import torch  # 用于解析 RVC 模型配置
```

2. 在 `upload_model()` 函数之前添加 `parse_rvc_model_config()` 函数（见下方代码）

3. 修改 `upload_model()` 函数中的 `params_data` 创建逻辑（见下方代码）

---

## 📝 关键代码片段

### 1. 新增函数：parse_rvc_model_config()

```python
def parse_rvc_model_config(model_path):
    """
    解析 RVC PyTorch 模型文件，提取完整配置

    Args:
        model_path: 模型文件路径 (.pth)

    Returns:
        dict: 包含 embChannels, embOutputLayer, useFinalProj, embedder, f0, samplingRate 等配置
              如果解析失败或不是 PyTorch 模型，返回 None
    """
    # 只处理 .pth 文件
    if not model_path.endswith('.pth'):
        return None

    try:
        print(f"[Admin] Parsing RVC model: {os.path.basename(model_path)}")

        # 加载模型
        cpt = torch.load(model_path, map_location='cpu')

        config = {}

        # 基本信息
        config['f0'] = True if cpt.get("f0", 1) == 1 else False
        config['samplingRate'] = cpt.get("config", [40000])[-1] if "config" in cpt else 40000
        config['version'] = cpt.get("version", "v1")

        # 方法1: 从权重形状读取 embChannels（最准确）
        emb_channels = 256  # 默认值
        try:
            if "weight" in cpt:
                weights = cpt["weight"]
                # 优先从权重形状读取
                if "enc_p.emb_phone.weight" in weights:
                    emb_channels = weights["enc_p.emb_phone.weight"].shape[1]
                    print(f"[Admin] Detected embChannels: {emb_channels} (from enc_p.emb_phone.weight)")
                elif "emb_phone.weight" in weights:
                    emb_channels = weights["emb_phone.weight"].shape[1]
                    print(f"[Admin] Detected embChannels: {emb_channels} (from emb_phone.weight)")
                else:
                    # 方法2: 从 config[4] 读取（备选）
                    if "config" in cpt and len(cpt["config"]) > 4:
                        emb_channels = cpt["config"][4]
                        print(f"[Admin] Detected embChannels: {emb_channels} (from config[4])")
            else:
                # 方法2: 从 config[4] 读取
                if "config" in cpt and len(cpt["config"]) > 4:
                    emb_channels = cpt["config"][4]
                    print(f"[Admin] Detected embChannels: {emb_channels} (from config[4])")
        except Exception as e:
            print(f"[Admin] Warning: Failed to read embChannels: {e}")

        config['embChannels'] = emb_channels

        # 根据维度配置其他参数
        if emb_channels == 256:
            config['embOutputLayer'] = 9
            config['useFinalProj'] = True
            config['embedder'] = 'contentvec'
            print(f"[Admin] Model type: 256-dim (ContentVec)")
        elif emb_channels == 768:
            config['embOutputLayer'] = 12
            config['useFinalProj'] = False
            config['embedder'] = 'hubert_base'
            print(f"[Admin] Model type: 768-dim (HuBERT-base)")
        else:
            # 未知维度，使用保守配置
            config['embOutputLayer'] = 12
            config['useFinalProj'] = False
            config['embedder'] = 'hubert_base'
            print(f"[Admin] Model type: {emb_channels}-dim (unknown, using default config)")

        # 清理内存
        del cpt

        print(f"[Admin] Model config parsed successfully: {config}")
        return config

    except Exception as e:
        print(f"[Admin] Error parsing model: {e}")
        import traceback
        traceback.print_exc()
        return None
```

### 2. 修改：upload_model() 函数中的 params_data 创建

**找到原来的代码**（大约在 line 638）：
```python
# 创建params.json
params_data = {
    'slotIndex': slot_index,
    'voiceChangerType': voice_changer_type,
    'name': name,
    'description': description,
    'version': version,
    'iconFile': thumbnail_filename,
    'modelFile': model_filename,
    'indexFile': index_filename if index_filename else ''
}
```

**替换为**：
```python
# 🔧 解析模型配置（双重保障机制）
print(f"[Admin] Parsing model configuration for slot {slot_index}...")
model_config = parse_rvc_model_config(target_model_path)

# 创建params.json（包含完整配置）
params_data = {
    'slotIndex': slot_index,
    'voiceChangerType': voice_changer_type,
    'name': name,
    'description': description,
    'iconFile': thumbnail_filename,
    'modelFile': model_filename,
    'indexFile': index_filename if index_filename else '',
}

# 如果成功解析模型配置，添加详细参数
if model_config:
    params_data.update({
        'version': model_config['version'],
        'f0': model_config['f0'],
        'samplingRate': model_config['samplingRate'],
        'embChannels': model_config['embChannels'],
        'embOutputLayer': model_config['embOutputLayer'],
        'useFinalProj': model_config['useFinalProj'],
        'embedder': model_config['embedder'],
        'defaultIndexRatio': 0.3 if index_filename else 0,
        'defaultTune': 0,
        'defaultProtect': 0.5
    })
    print(f"[Admin] ✓ Complete model config: embChannels={model_config['embChannels']}, "
          f"embOutputLayer={model_config['embOutputLayer']}, "
          f"useFinalProj={model_config['useFinalProj']}")
else:
    # 解析失败，使用用户输入的版本（不完整配置，本地会自动修复）
    params_data['version'] = version
    print(f"[Admin] ⚠ Warning: Could not parse model config, using basic params only")
    print(f"[Admin] Local client will auto-repair missing fields on download")
```

---

## ✅ 验证部署

### 1. 检查日志输出

上传新模型时，应该看到类似日志：

```
[Admin] Parsing RVC model: 好用女.pth
[Admin] Detected embChannels: 768 (from enc_p.emb_phone.weight)
[Admin] Model type: 768-dim (HuBERT-base)
[Admin] Model config parsed successfully: {...}
[Admin] ✓ Complete model config: embChannels=768, embOutputLayer=12, useFinalProj=False
```

### 2. 检查生成的 params.json

```bash
cat /path/to/admin_server111/models/6/params.json
```

应该包含完整字段：
```json
{
    "slotIndex": 6,
    "voiceChangerType": "RVC",
    "name": "测试模型",
    "description": "...",
    "iconFile": "...",
    "modelFile": "model.pth",
    "indexFile": "...",
    "version": "v2",
    "f0": true,
    "samplingRate": 40000,
    "embChannels": 768,
    "embOutputLayer": 12,
    "useFinalProj": false,
    "embedder": "hubert_base",
    "defaultIndexRatio": 0.3,
    "defaultTune": 0,
    "defaultProtect": 0.5
}
```

### 3. 测试上传新模型

1. 登录管理后台：http://42.194.185.115:8001/
2. 上传一个新的 RVC v2 模型（768 维）
3. 检查生成的 params.json 是否包含所有字段
4. 从本地客户端下载并加载该模型
5. 观察本地日志，确认无维度错误

---

## 🔄 回滚步骤

如果部署后出现问题，可以快速回滚：

```bash
# 恢复备份文件
cd /path/to/admin_server111
cp app.py.backup_YYYYMMDD app.py

# 重启服务
sudo systemctl restart admin-server
```

---

## 📊 技术对照表

### Config 数组说明
```python
config[4]  = 768   # ✅ hidden_channels (embChannels)
config[16] = 256   # ❌ gin_channels（说话人嵌入）
```

### 维度配置对照表

| embChannels | embOutputLayer | useFinalProj | embedder | 说明 |
|-------------|----------------|--------------|----------|------|
| 256 | 9 | true | contentvec | ContentVec 特征 |
| 768 | 12 | false | hubert_base | HuBERT-base 特征 |

---

## 📝 注意事项

1. **PyTorch 依赖**：
   - 服务器需要安装 PyTorch
   - 如果没有安装，运行：`pip install torch`

2. **内存占用**：
   - 解析模型会临时加载到内存
   - 解析完成后会自动释放（`del cpt`）

3. **向后兼容**：
   - 如果解析失败，会回退到旧逻辑
   - 不影响 ONNX 模型

4. **权限问题**：
   - 确保 admin_server111 进程有权限读取上传的模型文件
   - 确保有权限写入 params.json

---

## 🎯 效果对比

### 部署前（旧版本）
```json
{
    "slotIndex": 6,
    "voiceChangerType": "RVC",
    "name": "好用女",
    "version": "v2",
    "modelFile": "好用女.pth",
    "indexFile": ""
}
```
❌ **缺少关键字段**，本地需要修复

### 部署后（新版本）
```json
{
    "slotIndex": 6,
    "voiceChangerType": "RVC",
    "name": "好用女",
    "version": "v2",
    "modelFile": "好用女.pth",
    "indexFile": "",
    "f0": true,
    "samplingRate": 40000,
    "embChannels": 768,
    "embOutputLayer": 12,
    "useFinalProj": false,
    "embedder": "hubert_base",
    "defaultIndexRatio": 0,
    "defaultTune": 0,
    "defaultProtect": 0.5
}
```
✅ **完整配置**，本地直接使用

---

## 🆘 故障排查

### 问题 1: 上传模型时报错 "ModuleNotFoundError: No module named 'torch'"

**解决**：
```bash
pip install torch
```

### 问题 2: 日志显示 "Could not parse model config"

**原因**：
- 模型文件损坏
- 不是标准 RVC 模型格式

**解决**：
- 检查模型文件是否完整
- 这种情况下会使用基本配置，本地会自动修复

### 问题 3: params.json 仍然缺少字段

**检查**：
1. 确认 app.py 已正确修改
2. 确认服务器已重启
3. 检查服务器日志

---

**最后更新**: 2025-11-11
**部署状态**: ⏳ 待部署到远程服务器
