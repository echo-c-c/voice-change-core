-- ============================================================
-- 数据库补丁：添加缺失字段到 device_bindings 表
-- 用途：修复仪表盘统计和设备管理页面数据显示
-- 兼容性：MySQL 5.7.44+ 和 MySQL 8.0+
-- 日期：2025-11-06
-- ============================================================

USE voice_changer_license;

-- 添加 is_online 字段（设备是否在线，默认 FALSE）
ALTER TABLE device_bindings 
ADD COLUMN `is_online` TINYINT(1) DEFAULT 0 COMMENT '设备是否在线';

-- 添加 offline_expires_at 字段（离线授权过期时间）
ALTER TABLE device_bindings 
ADD COLUMN `offline_expires_at` TIMESTAMP NULL DEFAULT NULL COMMENT '离线授权过期时间';

-- 添加索引提升查询性能
ALTER TABLE device_bindings 
ADD INDEX `idx_is_online` (`is_online`);

-- 将最近验证过的设备（10分钟内）标记为在线
UPDATE device_bindings 
SET is_online = 1 
WHERE last_validated_at >= DATE_SUB(NOW(), INTERVAL 10 MINUTE);

-- 验证字段是否添加成功
SELECT '✅ 补丁执行完成！正在验证...' as Status;
DESC device_bindings;

-- 显示当前设备状态统计
SELECT 
    COUNT(*) as total_devices,
    SUM(is_online) as online_devices,
    COUNT(*) - SUM(is_online) as offline_devices
FROM device_bindings;

SELECT '✅ 字段添加成功！请刷新管理后台页面查看数据。' as Message;

