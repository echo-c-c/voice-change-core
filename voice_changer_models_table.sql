-- Voice Changer 模型管理表
-- 创建日期：2025-11-06
-- 用途：存储语音模型的元数据和文件信息

USE voice_changer_license;

-- 创建models表
CREATE TABLE IF NOT EXISTS `models` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT '模型主键ID',
  `slot_index` INT NOT NULL COMMENT '模型槽位索引（0-99）',
  `name` VARCHAR(100) NOT NULL COMMENT '模型名称',
  `version` VARCHAR(50) DEFAULT 'v1' COMMENT '模型版本（如v1, v2等）',
  `description` TEXT COMMENT '模型描述',
  `voice_changer_type` VARCHAR(32) NOT NULL COMMENT '模型类型（RVC/MMVCv15/so-vits-svc-40等）',
  `thumbnail_filename` VARCHAR(255) COMMENT '缩略图文件名（存储在槽位目录）',
  `model_filename` VARCHAR(255) NOT NULL COMMENT '模型文件名（*.onnx/*.pth）',
  `params_json` TEXT NOT NULL COMMENT 'params.json内容（完整JSON字符串）',
  `file_size` BIGINT COMMENT '文件总大小（字节，包含model+thumbnail）',
  `md5_hash` VARCHAR(32) COMMENT '模型文件MD5哈希（用于完整性校验）',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用（0=禁用, 1=启用）',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
  UNIQUE KEY `unique_slot` (`slot_index`) COMMENT '每个槽位只能有一个模型',
  KEY `idx_name` (`name`) COMMENT '按名称索引',
  KEY `idx_type` (`voice_changer_type`) COMMENT '按类型索引',
  KEY `idx_is_active` (`is_active`) COMMENT '按状态索引'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='语音模型表';

-- 创建模型操作日志表（记录上传、下载、删除等操作）
CREATE TABLE IF NOT EXISTS `model_operation_logs` (
  `id` BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `model_id` INT COMMENT '关联的模型ID',
  `slot_index` INT COMMENT '槽位索引',
  `operation` VARCHAR(32) NOT NULL COMMENT '操作类型（upload/download/delete/sync）',
  `machine_id` VARCHAR(128) COMMENT '操作的机器ID',
  `admin_id` INT COMMENT '操作的管理员ID',
  `ip_address` VARCHAR(45) COMMENT 'IP地址',
  `status` VARCHAR(32) NOT NULL COMMENT '状态（success/failed/in_progress）',
  `error_msg` TEXT COMMENT '错误信息（如果失败）',
  `file_size` BIGINT COMMENT '文件大小',
  `duration_ms` INT COMMENT '操作耗时（毫秒）',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  KEY `idx_model_id` (`model_id`),
  KEY `idx_operation` (`operation`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型操作日志表';

-- 插入示例数据（可选）
-- 这些是当前model_dir中已有的4个模型
INSERT INTO `models` (`slot_index`, `name`, `version`, `description`, `voice_changer_type`, `thumbnail_filename`, `model_filename`, `params_json`, `md5_hash`, `is_active`) VALUES
(0, 'Tsukuyomi-chan', 'v2', '月读酱语音模型', 'RVC', 'tsukuyomi-chan.png', 'tsukuyomi_v2_40k_e100_simple.onnx', '{"slotIndex":0,"voiceChangerType":"RVC","name":"Tsukuyomi-chan","description":"","credit":"","termsOfUseUrl":"","iconFile":"tsukuyomi-chan.png"}', NULL, 1),
(1, 'Amitaro', 'v2', '海苔太郎语音模型', 'RVC', 'amitaro.png', 'amitaro_v2_40k_e100_simple.onnx', '{"slotIndex":1,"voiceChangerType":"RVC","name":"Amitaro","description":"","credit":"","termsOfUseUrl":"","iconFile":"amitaro.png"}', NULL, 1),
(2, 'Kikoto Mahiro', 'v2', '鬼子真寻语音模型', 'RVC', 'kikoto_mahiro.png', 'kikoto_mahiro_v2_40k_simple.onnx', '{"slotIndex":2,"voiceChangerType":"RVC","name":"Kikoto Mahiro","description":"","credit":"","termsOfUseUrl":"","iconFile":"kikoto_mahiro.png"}', NULL, 1),
(3, 'Tokina Shigure', 'v2', '时雨语音模型', 'RVC', 'tokina_shigure.png', 'tokina_shigure_v2_40k_e100_simple.onnx', '{"slotIndex":3,"voiceChangerType":"RVC","name":"Tokina Shigure","description":"","credit":"","termsOfUseUrl":"","iconFile":"tokina_shigure.png"}', NULL, 1);

-- 查看创建结果
SELECT * FROM models;
SELECT COUNT(*) as total_models FROM models;

-- 提示信息
SELECT '模型表创建完成！' as message;
SELECT '请在服务器上创建模型存储目录：/data/voice_changer_models/' as reminder;

