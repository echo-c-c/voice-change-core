-- ============================================================
-- Voice Changer 数据库迁移脚本
-- 功能：为 models 表添加 index_filename 字段
-- 创建时间：2025-11-07
-- 说明：支持 RVC 模型的 index 文件上传和下载
-- ============================================================

USE voice_changer_license;

-- 1. 添加 index_filename 字段
ALTER TABLE models
ADD COLUMN index_filename VARCHAR(255) DEFAULT NULL
COMMENT 'Index文件名（用于RVC特征检索，可选）'
AFTER model_filename;

-- 2. 为新字段添加索引（可选，便于查询）
CREATE INDEX idx_index_filename ON models(index_filename);

-- 3. 验证修改
SELECT
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE,
    COLUMN_DEFAULT,
    COLUMN_COMMENT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'voice_changer_license'
  AND TABLE_NAME = 'models'
  AND COLUMN_NAME = 'index_filename';

-- 4. 显示更新后的表结构
DESCRIBE models;

-- ============================================================
-- 执行说明：
-- 1. 连接到 MySQL 服务器
-- 2. 执行此脚本：mysql -u root -p < database_migration_add_index_field.sql
-- 3. 或在 MySQL 客户端中：source database_migration_add_index_field.sql
--
-- 回滚脚本（如需撤销修改）：
-- ALTER TABLE models DROP COLUMN index_filename;
-- DROP INDEX idx_index_filename ON models;
-- ============================================================
