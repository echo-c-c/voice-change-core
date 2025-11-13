# 数据库导入说明

## 📋 修改内容

已在 `voice_changer_license_2025-11-06_21-18-09_mysql_data_LEbgt.sql` 中添加：

1. **models 表新增字段**：
   - `index_filename` varchar(255) DEFAULT NULL COMMENT 'Index文件名（用于RVC特征检索，可选）'
   - 位置：在 `model_filename` 字段之后

2. **现有数据兼容**：
   - 3条现有模型记录的 `index_filename` 值设置为 `NULL`
   - 向后兼容，不影响现有功能

## 🚀 导入步骤

### 方法 1：完整导入（推荐）

适用于**全新安装**或**完全重建数据库**：

```bash
# 1. 连接到服务器
ssh root@42.194.185.115

# 2. 上传 SQL 文件
# 使用 scp 或其他工具上传文件到服务器

# 3. 删除旧数据库并重新导入
mysql -u root -p -e "DROP DATABASE IF EXISTS voice_changer_license;"
mysql -u root -p -e "CREATE DATABASE voice_changer_license DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;"
mysql -u root -p voice_changer_license < voice_changer_license_2025-11-06_21-18-09_mysql_data_LEbgt.sql

# 4. 验证
mysql -u root -p voice_changer_license -e "DESCRIBE models;"
```

### 方法 2：只添加字段（推荐，适用于现有数据库）

如果**不想删除现有数据库**，只需添加 `index_filename` 字段：

```bash
# 连接到服务器
ssh root@42.194.185.115

# 执行 ALTER TABLE
mysql -u root -p voice_changer_license << 'EOF'
ALTER TABLE models
ADD COLUMN index_filename VARCHAR(255) DEFAULT NULL
COMMENT 'Index文件名（用于RVC特征检索，可选）'
AFTER model_filename;
EOF

# 验证
mysql -u root -p voice_changer_license -e "DESCRIBE models;"
```

**预期输出**：
```
+-------------------+--------------+------+-----+
| Field             | Type         | Null | Key |
+-------------------+--------------+------+-----+
| ...
| model_filename    | varchar(255) | NO   |     |
| index_filename    | varchar(255) | YES  |     | ← 新增
| params_json       | text         | NO   |     |
| ...
+-------------------+--------------+------+-----+
```

## ✅ 验证测试

### 1. 检查字段是否添加成功

```sql
USE voice_changer_license;
SHOW COLUMNS FROM models LIKE 'index_filename';
```

**预期输出**：
```
+----------------+--------------+------+-----+---------+-------+
| Field          | Type         | Null | Key | Default | Extra |
+----------------+--------------+------+-----+---------+-------+
| index_filename | varchar(255) | YES  |     | NULL    |       |
+----------------+--------------+------+-----+---------+-------+
```

### 2. 查询现有模型数据

```sql
SELECT id, slot_index, name, model_filename, index_filename FROM models;
```

**预期输出**：
```
+----+------------+----------------+----------------------------------+----------------+
| id | slot_index | name           | model_filename                   | index_filename |
+----+------------+----------------+----------------------------------+----------------+
|  5 |          1 | Tsukuyomi-chan | tsukuyomi_v2_40k_e100_simple... | NULL           |
|  6 |          2 | Amitaro        | amitaro_v2_40k_e100_simple...   | NULL           |
|  7 |          3 | Kikoto Mahiro  | kikoto_mahiro_v2_40k_simple...  | NULL           |
+----+------------+----------------+----------------------------------+----------------+
```

### 3. 测试插入带 index 的新模型

```sql
INSERT INTO models
(slot_index, name, version, voice_changer_type, model_filename, index_filename, params_json, is_active)
VALUES
(99, 'Test Model', 'v2', 'RVC', 'test_model.onnx', 'test_index.index', '{}', 1);

-- 查询验证
SELECT id, slot_index, name, index_filename FROM models WHERE slot_index = 99;
```

**预期输出**：
```
+----+------------+------------+------------------+
| id | slot_index | name       | index_filename   |
+----+------------+------------+------------------+
| XX |         99 | Test Model | test_index.index |
+----+------------+------------+------------------+
```

## ⚠️ 重要提示

### MySQL 5.7 兼容性
- ✅ 使用的语法完全兼容 MySQL 5.7
- ✅ `VARCHAR(255) DEFAULT NULL` 标准语法
- ✅ `AFTER column_name` 支持字段位置
- ✅ 不使用任何 MySQL 8.0+ 特性

### 数据安全
1. **导入前备份**：
   ```bash
   mysqldump -u root -p voice_changer_license > backup_$(date +%Y%m%d).sql
   ```

2. **推荐方法 2**：
   - 只添加字段，不影响现有数据
   - 风险最小
   - 适合生产环境

3. **如果出错**：
   ```bash
   # 回滚（删除新增字段）
   mysql -u root -p voice_changer_license << 'EOF'
   ALTER TABLE models DROP COLUMN index_filename;
   EOF
   ```

## 🔄 后续步骤

数据库导入完成后：

1. ✅ 更新授权服务器代码（`licence_server/core/model_api.py`）
2. ✅ 更新管理员后台代码（`admin_server111/app.py`）
3. ✅ 重启两个服务
4. ✅ 测试上传带 index 的模型

## 📞 故障排除

### 问题 1：字段已存在
```
ERROR 1060: Duplicate column name 'index_filename'
```
**解决**：字段已添加成功，无需重复执行。直接跳过此步骤。

### 问题 2：权限不足
```
ERROR 1142: ALTER command denied to user
```
**解决**：使用 root 用户或具有 ALTER 权限的用户执行。

### 问题 3：表不存在
```
ERROR 1146: Table 'voice_changer_license.models' doesn't exist
```
**解决**：先创建数据库和表结构，使用方法 1 完整导入。

---

**文档版本**: v1.0
**MySQL 版本**: 5.7
**兼容性**: 已验证
**最后更新**: 2025-11-07
