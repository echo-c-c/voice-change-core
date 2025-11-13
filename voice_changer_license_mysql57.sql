/*
 Voice Changer License Database
 MySQL 5.7.44 Compatible Version
 
 Source Database: voice_changer_license
 Date: 2025-11-06
 
 兼容性改动:
 - utf8mb4_0900_ai_ci → utf8mb4_general_ci (MySQL 5.7兼容)
 - 保留utf8mb4_unicode_ci (models和model_operation_logs表)
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for admins
-- ----------------------------
DROP TABLE IF EXISTS `admins`;
CREATE TABLE `admins` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '用户名',
  `password_hash` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '密码哈希',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `last_login_at` timestamp NULL DEFAULT NULL COMMENT '最后登录时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `idx_username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='管理员表';

-- ----------------------------
-- Records of admins
-- ----------------------------
INSERT INTO `admins` VALUES (1, 'admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', '2025-10-17 10:16:31', '2025-10-17 13:05:11');

-- ----------------------------
-- Table structure for device_bindings
-- ----------------------------
DROP TABLE IF EXISTS `device_bindings`;
CREATE TABLE `device_bindings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `license_id` int(11) NOT NULL COMMENT '关联的授权码ID',
  `machine_id` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '机器唯一标识',
  `device_name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '设备名称',
  `first_activated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '首次激活时间',
  `last_validated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后验证时间',
  `is_permanent` tinyint(1) DEFAULT '1' COMMENT 'Is permanent binding',
  `bound_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Binding time',
  `is_online` tinyint(1) DEFAULT '0' COMMENT '设备是否在线',
  `offline_expires_at` timestamp NULL DEFAULT NULL COMMENT '离线授权过期时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_license` (`license_id`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_license_id` (`license_id`),
  KEY `idx_is_online` (`is_online`),
  CONSTRAINT `device_bindings_ibfk_1` FOREIGN KEY (`license_id`) REFERENCES `licenses` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='设备绑定表';

-- ----------------------------
-- Records of device_bindings
-- ----------------------------
INSERT INTO `device_bindings` VALUES (6, 30, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'LAPTOP-KJV4QNBF', '2025-10-17 13:05:16', '2025-10-17 13:05:23', 1, '2025-10-17 13:05:16', 0, NULL);
INSERT INTO `device_bindings` VALUES (7, 19, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', '测试设备', '2025-10-17 15:09:16', '2025-10-17 15:09:17', 1, '2025-10-17 15:09:16', 0, NULL);

-- ----------------------------
-- Table structure for expiry_notifications
-- ----------------------------
DROP TABLE IF EXISTS `expiry_notifications`;
CREATE TABLE `expiry_notifications` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `machine_id` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '机器标识',
  `license_key` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '授权码',
  `expired_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '过期时间',
  `notified_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '通知时间',
  `status` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT 'pending' COMMENT '状态（pending/acknowledged）',
  PRIMARY KEY (`id`),
  KEY `idx_machine` (`machine_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='过期通知表';

-- ----------------------------
-- Records of expiry_notifications
-- ----------------------------

-- ----------------------------
-- Table structure for licenses
-- ----------------------------
DROP TABLE IF EXISTS `licenses`;
CREATE TABLE `licenses` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `license_key` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '授权码',
  `product_type` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT 'standard' COMMENT '产品类型',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `expires_at` timestamp NULL DEFAULT NULL COMMENT '过期时间（NULL表示永久）',
  `max_devices` int(11) DEFAULT '1' COMMENT '最大绑定设备数',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否激活',
  `notes` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci COMMENT '备注信息',
  `expire_notified` tinyint(1) DEFAULT '0' COMMENT 'Whether expiry notification has been sent',
  PRIMARY KEY (`id`),
  UNIQUE KEY `license_key` (`license_key`),
  KEY `idx_license_key` (`license_key`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='授权码表';

-- ----------------------------
-- Records of licenses
-- ----------------------------
INSERT INTO `licenses` VALUES (2, 'TEST-1111-2222-3333-4444', 'professional', '2025-10-17 10:16:31', NULL, 3, 1, '测试授权码 - 专业版（3设备）', 0);
INSERT INTO `licenses` VALUES (19, 'TEST-AAAA-BBBB-CCCC-DDDD', 'standard', '2025-10-17 11:21:33', NULL, 1, 1, '测试授权码 - 标准版', 0);
INSERT INTO `licenses` VALUES (20, 'URHX-RGIJ-M8B3-PYRY-Y0C3', 'standard', '2025-10-17 11:26:38', NULL, 11, 1, '', 0);
INSERT INTO `licenses` VALUES (27, 'E24E-LQJT-PSUC-ZAE5-D1KN', 'standard', '2025-10-17 12:59:54', NULL, 1, 1, 'Test permanent license', 0);
INSERT INTO `licenses` VALUES (28, 'IFWP-Y96Z-158P-M6AB-S2F2', 'professional', '2025-10-17 13:00:07', NULL, 1, 1, 'Test expiring license', 0);
INSERT INTO `licenses` VALUES (29, 'JA9K-DFBQ-7RRX-R76O-V81H', 'standard', '2025-10-17 13:03:05', NULL, 1, 1, 'Test license - permanent', 0);
INSERT INTO `licenses` VALUES (30, 'TF4I-5V20-KBHC-BVPE-DRKB', 'standard', '2025-10-17 13:05:13', NULL, 1, 1, 'Test license - permanent', 0);

-- ----------------------------
-- Table structure for model_operation_logs
-- ----------------------------
DROP TABLE IF EXISTS `model_operation_logs`;
CREATE TABLE `model_operation_logs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `model_id` int(11) DEFAULT NULL COMMENT '关联的模型ID',
  `slot_index` int(11) DEFAULT NULL COMMENT '槽位索引',
  `operation` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '操作类型（upload/download/delete/sync）',
  `machine_id` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '操作的机器ID',
  `admin_id` int(11) DEFAULT NULL COMMENT '操作的管理员ID',
  `ip_address` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'IP地址',
  `status` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '状态（success/failed/in_progress）',
  `error_msg` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '错误信息（如果失败）',
  `file_size` bigint(20) DEFAULT NULL COMMENT '文件大小',
  `duration_ms` int(11) DEFAULT NULL COMMENT '操作耗时（毫秒）',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  PRIMARY KEY (`id`),
  KEY `idx_model_id` (`model_id`),
  KEY `idx_operation` (`operation`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型操作日志表';

-- ----------------------------
-- Records of model_operation_logs
-- ----------------------------

-- ----------------------------
-- Table structure for models
-- ----------------------------
DROP TABLE IF EXISTS `models`;
CREATE TABLE `models` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '模型主键ID',
  `slot_index` int(11) NOT NULL COMMENT '模型槽位索引（0-99）',
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模型名称',
  `version` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT 'v1' COMMENT '模型版本（如v1, v2等）',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci COMMENT '模型描述',
  `voice_changer_type` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模型类型（RVC/MMVCv15/so-vits-svc-40等）',
  `thumbnail_filename` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '缩略图文件名（存储在槽位目录）',
  `model_filename` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模型文件名（*.onnx/*.pth）',
  `params_json` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'params.json内容（完整JSON字符串）',
  `file_size` bigint(20) DEFAULT NULL COMMENT '文件总大小（字节，包含model+thumbnail）',
  `md5_hash` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '模型文件MD5哈希（用于完整性校验）',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否启用（0=禁用, 1=启用）',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_slot` (`slot_index`) COMMENT '每个槽位只能有一个模型',
  KEY `idx_name` (`name`) COMMENT '按名称索引',
  KEY `idx_type` (`voice_changer_type`) COMMENT '按类型索引',
  KEY `idx_is_active` (`is_active`) COMMENT '按状态索引'
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='语音模型表';

-- ----------------------------
-- Records of models
-- ----------------------------
INSERT INTO `models` VALUES (1, 0, 'Tsukuyomi-chan', 'v2', '月读酱语音模型', 'RVC', 'tsukuyomi-chan.png', 'tsukuyomi_v2_40k_e100_simple.onnx', '{}', NULL, NULL, 1, '2025-11-06 11:19:58', '2025-11-06 11:20:23');
INSERT INTO `models` VALUES (2, 1, 'Amitaro', 'v2', '海苔太郎语音模型', 'RVC', 'amitaro.png', 'amitaro_v2_40k_e100_simple.onnx', '{}', NULL, NULL, 1, '2025-11-06 11:20:04', '2025-11-06 11:20:29');
INSERT INTO `models` VALUES (3, 2, 'Kikoto Mahiro', 'v2', '鬼子真寻语音模型', 'RVC', 'kikoto_mahiro.png', 'kikoto_mahiro_v2_40k_simple.onnx', '{}', NULL, NULL, 1, '2025-11-06 11:20:10', '2025-11-06 11:20:29');
INSERT INTO `models` VALUES (4, 3, 'Tokina Shigure', 'v2', '时雨语音模型', 'RVC', 'tokina_shigure.png', 'tokina_shigure_v2_40k_e100_simple.onnx', '{}', NULL, NULL, 1, '2025-11-06 11:20:10', '2025-11-06 11:20:29');

-- ----------------------------
-- Table structure for user_licenses
-- ----------------------------
DROP TABLE IF EXISTS `user_licenses`;
CREATE TABLE `user_licenses` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `license_id` int(11) NOT NULL COMMENT '授权码ID',
  `bound_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '绑定时间',
  `is_primary` tinyint(1) DEFAULT '0' COMMENT '是否为主授权',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_user_license` (`user_id`,`license_id`) COMMENT '防止重复绑定',
  KEY `idx_user_id` (`user_id`),
  KEY `idx_license_id` (`license_id`),
  CONSTRAINT `user_licenses_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `user_licenses_ibfk_2` FOREIGN KEY (`license_id`) REFERENCES `licenses` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户授权码关联表';

-- ----------------------------
-- Records of user_licenses
-- ----------------------------

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '用户名',
  `password_hash` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '密码哈希（bcrypt）',
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '邮箱',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
  `last_login` timestamp NULL DEFAULT NULL COMMENT '最后登录时间',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否激活',
  `avatar_url` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '头像URL',
  `nickname` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '昵称',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `idx_username` (`username`),
  KEY `idx_email` (`email`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='用户表';

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 'test123', '85777f270ad7cf2a790981bbae3c4e484a1dc55e24a77390d692fbf1cffa12fa', NULL, '2025-10-17 16:14:58', NULL, 1, NULL, 'test123');

-- ----------------------------
-- Table structure for validation_logs
-- ----------------------------
DROP TABLE IF EXISTS `validation_logs`;
CREATE TABLE `validation_logs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `license_id` int(11) DEFAULT NULL COMMENT '授权码ID',
  `machine_id` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT '机器标识',
  `action` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '操作类型（activate/validate/deactivate/offline_token）',
  `ip_address` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL COMMENT 'IP地址',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `result` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '结果（success/failed）',
  `error_msg` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci COMMENT '错误信息',
  PRIMARY KEY (`id`),
  KEY `idx_license_id` (`license_id`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_action` (`action`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='验证日志表';

-- ----------------------------
-- Records of validation_logs
-- ----------------------------
INSERT INTO `validation_logs` VALUES (12, 30, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'activate', '127.0.0.1', '2025-10-17 13:05:16', 'success', 'Activation successful');
INSERT INTO `validation_logs` VALUES (13, 30, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'validate', '127.0.0.1', '2025-10-17 13:05:18', 'success', 'Validation successful');
INSERT INTO `validation_logs` VALUES (14, 30, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'activate', '127.0.0.1', '2025-10-17 13:05:23', 'success', 'Reactivation successful');
INSERT INTO `validation_logs` VALUES (15, 30, 'fake-machine-id-for-testing-12345678', 'activate', '127.0.0.1', '2025-10-17 13:05:25', 'failed', 'License already bound to another device');
INSERT INTO `validation_logs` VALUES (16, NULL, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'activate', '127.0.0.1', '2025-10-17 15:08:09', 'failed', 'License key not found');
INSERT INTO `validation_logs` VALUES (17, NULL, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'activate', '127.0.0.1', '2025-10-17 15:08:37', 'failed', 'License key not found');
INSERT INTO `validation_logs` VALUES (18, 19, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'activate', '127.0.0.1', '2025-10-17 15:09:16', 'success', 'Activation successful');
INSERT INTO `validation_logs` VALUES (19, 19, '4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05', 'activate', '127.0.0.1', '2025-10-17 15:09:17', 'success', 'Reactivation successful');

SET FOREIGN_KEY_CHECKS = 1;

