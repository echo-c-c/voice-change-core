# RVC v2 模型维度不匹配问题修复进度

**创建时间**: 2025-11-11
**问题**: Expected [1, 256] but got [1, 768] - 模型维度识别错误
**状态**: 🔄 进行中

---

## 📋 任务列表

| ID | 任务 | 状态 | 开始时间 | 完成时间 | 备注 |
|----|------|------|----------|----------|------|
| T1 | 创建进度跟踪文档 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 本文档 |
| T2 | 读取 model 6 诊断真实结构 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 诊断出 768 维 |
| T3 | 分析正确的维度读取方法 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 从权重或 config[4] |
| T4 | 修复 RVCModelSlotGenerator.py | ✅ 完成 | 2025-11-11 | 2025-11-11 | Line 109-129 |
| T5 | 重写 fix_existing_models.py | ✅ 完成 | 2025-11-11 | 2025-11-11 | 完全重写 |
| T6 | 运行修复脚本 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 6 个模型已修复 |
| T7 | 验证 params.json | ✅ 完成 | 2025-11-11 | 2025-11-11 | Model 5/6 验证通过 |
| T8 | 测试服务器运行 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 用户测试通过 |
| T9 | Git 提交 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 3 commits |
| T10 | 增强日志输出 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 详细模型信息 |
| T11 | 服务器端配置解析 | ✅ 完成 | 2025-11-11 | 2025-11-11 | 双重保障机制 |

---

## 🔍 问题诊断

### 错误现象
```
[RVC Inferencer] Detected emb_phone weight shape: torch.Size([192, 768])
[RVC Inferencer] Using SynthesizerTrnMs768NSFsid (768-dim)
gin_channels: 256 self.spk_embed_dim: 109

RuntimeError: Expected size for first two dimensions of batch2 tensor to be: [1, 256] but got: [1, 768].
```

### 问题分析
- **矛盾点**: 模型实际是 768 维，但 params.json 中 `embChannels` 被设为 256
- **根源**: 之前的修复脚本误判了所有模型的维度
- **影响模型**: Model 5, 6, 7, 8, 9, 10（所有 RVC v2 PyTorch 模型）

---

## 📝 修复日志

### 2025-11-11 - 任务启动

#### T1: 创建进度跟踪文档 ✅
- 创建 FIX_PROGRESS.md
- 初始化任务列表
- 记录问题诊断

#### T2: 读取 model 6 诊断真实结构 ✅
- 开始时间: 2025-11-11
- 操作: 读取 model_dir/6/ 下的文件
- 发现:
  - `enc_p.emb_phone.weight`: torch.Size([192, 768]) → **768 维**
  - `config[4] = 768` → 真正的 embChannels
  - `config[16] = 256` → gin_channels（说话人嵌入），不是 embChannels
- 完成时间: 2025-11-11

#### T3: 分析正确的维度读取方法 ✅
- 开始时间: 2025-11-11
- 正确方法:
  1. **优先**: `weights['enc_p.emb_phone.weight'].shape[1]` (最准确)
  2. **备选**: `weights['emb_phone.weight'].shape[1]`
  3. **兜底**: `config[4]` (hidden_channels)
- **错误方法**: ❌ `config[16]` (这是 gin_channels，不是 embChannels)
- 完成时间: 2025-11-11

#### T4: 修复 RVCModelSlotGenerator.py ✅
- 开始时间: 2025-11-11
- 修改文件: server/voice_changer/RVC/RVCModelSlotGenerator.py
- 修改位置: Line 109-129
- 修改内容:
  ```python
  # 从权重形状读取实际的 embChannels（最准确）
  if "enc_p.emb_phone.weight" in weights:
      actual_emb_channels = weights["enc_p.emb_phone.weight"].shape[1]
  elif "emb_phone.weight" in weights:
      actual_emb_channels = weights["emb_phone.weight"].shape[1]
  else:
      # 备选：从 config[4] 读取
      actual_emb_channels = cpt["config"][4]
  ```
- 完成时间: 2025-11-11

#### T5: 重写 fix_existing_models.py ✅
- 开始时间: 2025-11-11
- 修改内容:
  - 从权重形状读取维度（最准确）
  - 支持从 config[4] 读取（备选）
  - 自动检测索引文件
  - Windows 编码修复
- 完成时间: 2025-11-11

#### T6: 运行修复脚本 ✅
- 开始时间: 2025-11-11
- 修复结果:
  - Model 1, 2, 3: ONNX 模型，跳过（配置正确）
  - Model 5: 256 → 768-dim ✅
  - Model 6: 256 → 768-dim ✅
  - Model 7: 256 → 768-dim ✅
  - Model 8: 256 → 768-dim ✅
  - Model 9: 256 → 768-dim ✅
  - Model 10: 256 → 768-dim ✅
- 统计: Fixed: 6, Skipped: 3, Errors: 0
- 完成时间: 2025-11-11

#### T7: 验证 params.json ✅
- 开始时间: 2025-11-11
- 验证模型:
  - Model 6: embChannels: 768, embOutputLayer: 12, useFinalProj: false ✅
  - Model 5: embChannels: 768, indexFile: "...v2.index", defaultIndexRatio: 0.3 ✅
- 完成时间: 2025-11-11

#### T8: 测试服务器运行 ✅
- 开始时间: 2025-11-11
- 测试结果: **修复成功！**
  - ✅ Model 6, 5, 10 成功加载
  - ✅ 正确检测到 768 维
  - ✅ 正确使用 HuBERT-base (768-dim)
  - ✅ 索引文件自动加载（Model 5, 10）
  - ✅ 没有出现维度错误
- 完成时间: 2025-11-11

#### T9: Git 提交 ✅
- 开始时间: 2025-11-11
- 提交记录:
  - `991e8d1e`: Fix: RVC v2 model dimension detection from config[16] to weights
  - `94214583`: Enhance: Add detailed logging for model loading process
- 完成时间: 2025-11-11

#### T10: 增强日志输出 ✅
- 开始时间: 2025-11-11
- 新增日志:
  - 模型槽位和文件信息
  - 索引文件状态（✓/✗）
  - 维度检测详情和来源
  - 模型配置参数（embOutputLayer, useFinalProj）
  - 采样率
- 完成时间: 2025-11-11

#### T11: 服务器端配置解析（双重保障） ✅
- 开始时间: 2025-11-11
- 修改文件: admin_server111/app.py
- 修改内容:
  - 添加 `parse_rvc_model_config()` 函数
  - 从权重形状读取 embChannels
  - 根据维度自动配置其他参数
  - 生成完整的 params.json
- 部署文档: ADMIN_SERVER_DEPLOYMENT.md
- 完成时间: 2025-11-11

---

## 🛠️ 修改记录

### 1. diagnose_model.py ✅
- **创建时间**: 2025-11-11
- **用途**: 诊断 RVC 模型的真实维度
- **功能**:
  - 从权重读取 embChannels
  - 从 config 读取配置
  - 自动判断 256/768 维模型

### 2. server/voice_changer/RVC/RVCModelSlotGenerator.py ✅
- **修改时间**: 2025-11-11
- **修改位置**: Line 109-129
- **修改前**: 从 `config[16]` 读取 embChannels（错误）
- **修改后**: 从权重形状 `enc_p.emb_phone.weight[1]` 读取（正确）
- **影响**: 新上传的模型将自动识别正确的维度

### 3. fix_existing_models.py ✅
- **状态**: ✅ 完成并运行
- **修改时间**: 2025-11-11
- **修改内容**: 完全重写
- **关键改进**:
  - 从权重形状读取维度：`weights['enc_p.emb_phone.weight'].shape[1]`
  - 备选方法：`config[4]` (hidden_channels)
  - 自动检测索引文件并设置 defaultIndexRatio: 0.3
  - Windows 编码修复
- **运行结果**: 6 个模型成功修复（256 → 768 维）

### 4. admin_server111/app.py ✅
- **状态**: ✅ 完成（待部署）
- **修改时间**: 2025-11-11
- **修改内容**:
  - 添加 `import torch`
  - 新增 `parse_rvc_model_config()` 函数（Line 514-597）
  - 修改 `upload_model()` 函数（Line 724-760）
- **关键改进**:
  - 上传模型时自动解析配置
  - 生成完整的 params.json（包含所有必要字段）
  - 双重保障机制的第二重
- **部署文档**: ADMIN_SERVER_DEPLOYMENT.md

---

## ✅ 验证清单

- [x] Model 5 (bangbangbang) - 768 维 ✅
- [x] Model 6 (好用女) - 768 维 ✅
- [x] Model 7 (雾雾40k) - 768 维 ✅
- [x] Model 8 (nikou48K) - 768 维 ✅
- [x] Model 9 - 768 维 ✅
- [x] Model 10 - 768 维 ✅
- [ ] 服务器启动无错误 - ⏳ 待用户测试
- [ ] 模型切换无错误 - ⏳ 待用户测试
- [ ] 实时变声功能正常 - ⏳ 待用户测试

---

## 📚 技术文档

### RVC 模型维度说明
- **256 维**: RVC v2 模型使用 ContentVec 特征提取器
- **768 维**: RVC v2 模型使用 HuBERT-base 特征提取器

### 正确的维度读取方法

#### 方法 1：从权重形状读取（最准确）
```python
weights = checkpoint['weight']
if 'enc_p.emb_phone.weight' in weights:
    emb_channels = weights['enc_p.emb_phone.weight'].shape[1]  # 768 或 256
elif 'emb_phone.weight' in weights:
    emb_channels = weights['emb_phone.weight'].shape[1]
```

#### 方法 2：从 config[4] 读取（备选）
```python
emb_channels = checkpoint['config'][4]  # hidden_channels
```

#### ❌ 错误方法
```python
emb_channels = checkpoint['config'][16]  # ❌ 这是 gin_channels，不是 embChannels
```

### Config 数组说明
```python
config[0]  = 1025         # filter_length
config[1]  = 32           # kernel_size
config[2]  = 192          # inter_channels
config[3]  = 192          # hidden_channels_p (encoder)
config[4]  = 768          # ✅ hidden_channels (emb 维度)
config[5]  = 2            # kernel_size_p
config[6]  = 6            # n_layers
...
config[15] = 109          # speaker 数量
config[16] = 256          # ❌ gin_channels（说话人嵌入维度）
config[17] = 40000        # 采样率
```

### 维度配置对照表

| embChannels | embOutputLayer | useFinalProj | embedder | 说明 |
|-------------|----------------|--------------|----------|------|
| 256 | 9 | true | contentvec | ContentVec 特征 |
| 768 | 12 | false | hubert_base | HuBERT-base 特征 |

---

**最后更新**: 2025-11-11
