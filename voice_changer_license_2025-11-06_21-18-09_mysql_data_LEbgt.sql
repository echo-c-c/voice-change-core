-- MySQL dump 10.13  Distrib 5.7.44, for Linux (x86_64)
--
-- Host: localhost    Database: voice_changer_license
-- ------------------------------------------------------
-- Server version	5.7.44-log

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admins`
--

DROP TABLE IF EXISTS `admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `admins` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(64) NOT NULL COMMENT '用户名',
  `password_hash` varchar(128) NOT NULL COMMENT '密码哈希',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `last_login_at` timestamp NULL DEFAULT NULL COMMENT '最后登录时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `idx_username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COMMENT='管理员表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admins`
--

LOCK TABLES `admins` WRITE;
/*!40000 ALTER TABLE `admins` DISABLE KEYS */;
INSERT INTO `admins` VALUES (1,'admin','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9','2025-10-17 02:16:31','2025-11-06 12:27:01');
/*!40000 ALTER TABLE `admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `device_bindings`
--

DROP TABLE IF EXISTS `device_bindings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `device_bindings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `license_id` int(11) NOT NULL COMMENT '关联的授权码ID',
  `machine_id` varchar(128) NOT NULL COMMENT '机器唯一标识',
  `device_name` varchar(255) DEFAULT NULL COMMENT '设备名称',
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
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COMMENT='设备绑定表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `device_bindings`
--

LOCK TABLES `device_bindings` WRITE;
/*!40000 ALTER TABLE `device_bindings` DISABLE KEYS */;
INSERT INTO `device_bindings` VALUES (6,30,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','LAPTOP-KJV4QNBF','2025-10-17 05:05:16','2025-10-17 05:05:23',1,'2025-10-17 05:05:16',0,NULL),(7,19,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','测试设备','2025-10-17 07:09:16','2025-10-17 07:09:17',1,'2025-10-17 07:09:16',0,NULL),(8,57,'cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16','Win32','2025-11-06 06:16:59','2025-11-06 06:16:59',1,'2025-11-06 06:16:59',0,NULL);
/*!40000 ALTER TABLE `device_bindings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `expiry_notifications`
--

DROP TABLE IF EXISTS `expiry_notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `expiry_notifications` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `machine_id` varchar(128) NOT NULL COMMENT '机器标识',
  `license_key` varchar(64) NOT NULL COMMENT '授权码',
  `expired_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '过期时间',
  `notified_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '通知时间',
  `status` varchar(20) DEFAULT 'pending' COMMENT '状态（pending/acknowledged）',
  PRIMARY KEY (`id`),
  KEY `idx_machine` (`machine_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='过期通知表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `expiry_notifications`
--

LOCK TABLES `expiry_notifications` WRITE;
/*!40000 ALTER TABLE `expiry_notifications` DISABLE KEYS */;
/*!40000 ALTER TABLE `expiry_notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `licenses`
--

DROP TABLE IF EXISTS `licenses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `licenses` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `license_key` varchar(64) NOT NULL COMMENT '授权码',
  `product_type` varchar(32) DEFAULT 'standard' COMMENT '产品类型',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `expires_at` timestamp NULL DEFAULT NULL COMMENT '过期时间（NULL表示永久）',
  `max_devices` int(11) DEFAULT '1' COMMENT '最大绑定设备数',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否激活',
  `notes` text COMMENT '备注信息',
  `expire_notified` tinyint(1) DEFAULT '0' COMMENT 'Whether expiry notification has been sent',
  PRIMARY KEY (`id`),
  UNIQUE KEY `license_key` (`license_key`),
  KEY `idx_license_key` (`license_key`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=58 DEFAULT CHARSET=utf8mb4 COMMENT='授权码表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `licenses`
--

LOCK TABLES `licenses` WRITE;
/*!40000 ALTER TABLE `licenses` DISABLE KEYS */;
INSERT INTO `licenses` VALUES (2,'TEST-1111-2222-3333-4444','professional','2025-10-17 02:16:31',NULL,3,1,'测试授权码 - 专业版（3设备）',0),(19,'TEST-AAAA-BBBB-CCCC-DDDD','standard','2025-10-17 03:21:33',NULL,1,1,'测试授权码 - 标准版',0),(20,'URHX-RGIJ-M8B3-PYRY-Y0C3','standard','2025-10-17 03:26:38',NULL,11,1,'',0),(27,'E24E-LQJT-PSUC-ZAE5-D1KN','standard','2025-10-17 04:59:54',NULL,1,1,'Test permanent license',0),(28,'IFWP-Y96Z-158P-M6AB-S2F2','professional','2025-10-17 05:00:07',NULL,1,1,'Test expiring license',0),(29,'JA9K-DFBQ-7RRX-R76O-V81H','standard','2025-10-17 05:03:05',NULL,1,1,'Test license - permanent',0),(30,'TF4I-5V20-KBHC-BVPE-DRKB','standard','2025-10-17 05:05:13',NULL,1,1,'Test license - permanent',0),(57,'CE2Q-YVVZ-P995-118O-BLJN','standard','2025-11-06 06:16:52',NULL,1,1,'',0);
/*!40000 ALTER TABLE `licenses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `model_operation_logs`
--

DROP TABLE IF EXISTS `model_operation_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `model_operation_logs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `model_id` int(11) DEFAULT NULL COMMENT '关联的模型ID',
  `slot_index` int(11) DEFAULT NULL COMMENT '槽位索引',
  `operation` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '操作类型（upload/download/delete/sync）',
  `machine_id` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '操作的机器ID',
  `admin_id` int(11) DEFAULT NULL COMMENT '操作的管理员ID',
  `ip_address` varchar(45) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'IP地址',
  `status` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '状态（success/failed/in_progress）',
  `error_msg` text COLLATE utf8mb4_unicode_ci COMMENT '错误信息（如果失败）',
  `file_size` bigint(20) DEFAULT NULL COMMENT '文件大小',
  `duration_ms` int(11) DEFAULT NULL COMMENT '操作耗时（毫秒）',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  PRIMARY KEY (`id`),
  KEY `idx_model_id` (`model_id`),
  KEY `idx_operation` (`operation`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型操作日志表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `model_operation_logs`
--

LOCK TABLES `model_operation_logs` WRITE;
/*!40000 ALTER TABLE `model_operation_logs` DISABLE KEYS */;
INSERT INTO `model_operation_logs` VALUES (1,1,0,'delete',NULL,1,'119.39.66.23','success',NULL,NULL,NULL,'2025-11-06 06:06:52'),(2,2,1,'delete',NULL,1,'119.39.66.23','success',NULL,NULL,NULL,'2025-11-06 06:06:55'),(3,3,2,'delete',NULL,1,'119.39.66.23','success',NULL,NULL,NULL,'2025-11-06 06:06:57'),(4,4,3,'delete',NULL,1,'119.39.66.23','success',NULL,NULL,NULL,'2025-11-06 06:07:00'),(5,5,1,'upload',NULL,1,'119.39.66.23','success',NULL,55782488,NULL,'2025-11-06 06:09:24'),(6,6,2,'upload',NULL,1,'119.39.66.23','success',NULL,55600148,NULL,'2025-11-06 06:12:16'),(7,7,3,'upload',NULL,1,'119.39.66.23','success',NULL,55563634,NULL,'2025-11-06 06:15:38'),(8,NULL,1,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 06:28:35'),(9,NULL,1,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,400077,NULL,'2025-11-06 06:33:22'),(10,NULL,2,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 06:33:23'),(11,NULL,2,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 06:36:43'),(12,NULL,2,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,217737,NULL,'2025-11-06 06:37:11'),(13,NULL,3,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 06:37:12'),(14,NULL,3,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,181223,NULL,'2025-11-06 06:40:13'),(15,NULL,3,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,181223,NULL,'2025-11-06 06:42:50'),(16,NULL,1,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,400077,NULL,'2025-11-06 06:42:51'),(17,8,4,'upload',NULL,1,'119.39.19.67','success',NULL,55555053,NULL,'2025-11-06 07:36:58'),(18,NULL,4,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 07:40:50'),(19,NULL,4,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 07:53:54'),(20,NULL,4,'download','cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16',NULL,NULL,'success',NULL,55382411,NULL,'2025-11-06 08:28:30'),(21,8,4,'delete',NULL,1,'119.39.66.23','success',NULL,NULL,NULL,'2025-11-06 08:29:18');
/*!40000 ALTER TABLE `model_operation_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `models`
--

DROP TABLE IF EXISTS `models`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `models` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '模型主键ID',
  `slot_index` int(11) NOT NULL COMMENT '模型槽位索引（0-99）',
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模型名称',
  `version` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT 'v1' COMMENT '模型版本（如v1, v2等）',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '模型描述',
  `voice_changer_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模型类型（RVC/MMVCv15/so-vits-svc-40等）',
  `thumbnail_filename` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '缩略图文件名（存储在槽位目录）',
  `model_filename` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模型文件名（*.onnx/*.pth）',
  `index_filename` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Index文件名（用于RVC特征检索，可选）',
  `params_json` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'params.json内容（完整JSON字符串）',
  `file_size` bigint(20) DEFAULT NULL COMMENT '文件总大小（字节，包含model+thumbnail+index）',
  `md5_hash` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '模型文件MD5哈希（用于完整性校验）',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否启用（0=禁用, 1=启用）',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_slot` (`slot_index`) COMMENT '每个槽位只能有一个模型',
  KEY `idx_name` (`name`) COMMENT '按名称索引',
  KEY `idx_type` (`voice_changer_type`) COMMENT '按类型索引',
  KEY `idx_is_active` (`is_active`) COMMENT '按状态索引'
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='语音模型表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `models`
--

LOCK TABLES `models` WRITE;
/*!40000 ALTER TABLE `models` DISABLE KEYS */;
INSERT INTO `models` VALUES (5,1,'Tsukuyomi-chan','v1','Tsukuyomi-chan','RVC','thumbnail.png','tsukuyomi_v2_40k_e100_simple.onnx',NULL,'{\"slotIndex\": 1, \"voiceChangerType\": \"RVC\", \"name\": \"Tsukuyomi-chan\", \"description\": \"Tsukuyomi-chan\", \"version\": \"v1\", \"iconFile\": \"thumbnail.png\", \"modelFile\": \"tsukuyomi_v2_40k_e100_simple.onnx\"}',55782488,'643922d25d2677cce540efe771bcee38',1,'2025-11-06 06:09:24','2025-11-06 06:09:24'),(6,2,'Amitaro','v1','Amitaro','RVC','thumbnail.png','amitaro_v2_40k_e100_simple.onnx',NULL,'{\"slotIndex\": 2, \"voiceChangerType\": \"RVC\", \"name\": \"Amitaro\", \"description\": \"Amitaro\", \"version\": \"v1\", \"iconFile\": \"thumbnail.png\", \"modelFile\": \"amitaro_v2_40k_e100_simple.onnx\"}',55600148,'c73915f8bb81ab254c515ecc8dbfd999',1,'2025-11-06 06:12:16','2025-11-06 06:12:16'),(7,3,'Kikoto Mahiro','v1','Kikoto Mahiro','RVC','thumbnail.png','kikoto_mahiro_v2_40k_simple.onnx',NULL,'{\"slotIndex\": 3, \"voiceChangerType\": \"RVC\", \"name\": \"Kikoto Mahiro\", \"description\": \"Kikoto Mahiro\", \"version\": \"v1\", \"iconFile\": \"thumbnail.png\", \"modelFile\": \"kikoto_mahiro_v2_40k_simple.onnx\"}',55563634,'8cc909636058d6d752486ec0d0a61587',1,'2025-11-06 06:15:38','2025-11-06 06:15:38');
/*!40000 ALTER TABLE `models` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_settings`
--

DROP TABLE IF EXISTS `system_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `system_settings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `setting_key` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置键',
  `setting_value` text COLLATE utf8mb4_unicode_ci COMMENT '配置值',
  `setting_type` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT 'string' COMMENT '配置类型',
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '描述',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `setting_key` (`setting_key`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci ROW_FORMAT=DYNAMIC COMMENT='系统设置表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_settings`
--

LOCK TABLES `system_settings` WRITE;
/*!40000 ALTER TABLE `system_settings` DISABLE KEYS */;
INSERT INTO `system_settings` VALUES (1,'app_name','Voice Changer','string','系统显示名称','2025-10-29 09:23:39','2025-10-29 09:23:39');
/*!40000 ALTER TABLE `system_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_licenses`
--

DROP TABLE IF EXISTS `user_licenses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户授权码关联表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_licenses`
--

LOCK TABLES `user_licenses` WRITE;
/*!40000 ALTER TABLE `user_licenses` DISABLE KEYS */;
/*!40000 ALTER TABLE `user_licenses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL COMMENT '用户名',
  `password_hash` varchar(255) NOT NULL COMMENT '密码哈希（bcrypt）',
  `email` varchar(100) DEFAULT NULL COMMENT '邮箱',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
  `last_login` timestamp NULL DEFAULT NULL COMMENT '最后登录时间',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '是否激活',
  `avatar_url` varchar(255) DEFAULT NULL COMMENT '头像URL',
  `nickname` varchar(100) DEFAULT NULL COMMENT '昵称',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  KEY `idx_username` (`username`),
  KEY `idx_email` (`email`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COMMENT='用户表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'test123','85777f270ad7cf2a790981bbae3c4e484a1dc55e24a77390d692fbf1cffa12fa',NULL,'2025-10-17 08:14:58',NULL,1,NULL,'test123'),(2,'test','8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92',NULL,'2025-11-06 06:17:34','2025-11-06 08:25:37',1,NULL,'test');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `validation_logs`
--

DROP TABLE IF EXISTS `validation_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `validation_logs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `license_id` int(11) DEFAULT NULL COMMENT '授权码ID',
  `machine_id` varchar(128) DEFAULT NULL COMMENT '机器标识',
  `action` varchar(32) NOT NULL COMMENT '操作类型（activate/validate/deactivate/offline_token）',
  `ip_address` varchar(45) DEFAULT NULL COMMENT 'IP地址',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `result` varchar(32) NOT NULL COMMENT '结果（success/failed）',
  `error_msg` text COMMENT '错误信息',
  PRIMARY KEY (`id`),
  KEY `idx_license_id` (`license_id`),
  KEY `idx_machine_id` (`machine_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_action` (`action`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COMMENT='验证日志表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `validation_logs`
--

LOCK TABLES `validation_logs` WRITE;
/*!40000 ALTER TABLE `validation_logs` DISABLE KEYS */;
INSERT INTO `validation_logs` VALUES (12,30,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','activate','127.0.0.1','2025-10-17 05:05:16','success','Activation successful'),(13,30,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','validate','127.0.0.1','2025-10-17 05:05:18','success','Validation successful'),(14,30,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','activate','127.0.0.1','2025-10-17 05:05:23','success','Reactivation successful'),(15,30,'fake-machine-id-for-testing-12345678','activate','127.0.0.1','2025-10-17 05:05:25','failed','License already bound to another device'),(16,NULL,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','activate','127.0.0.1','2025-10-17 07:08:09','failed','License key not found'),(17,NULL,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','activate','127.0.0.1','2025-10-17 07:08:37','failed','License key not found'),(18,19,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','activate','127.0.0.1','2025-10-17 07:09:16','success','Activation successful'),(19,19,'4a7f45b5641b36d11de6b4db7cafb73137563e8b5dd90f0d7af02e8826248a05','activate','127.0.0.1','2025-10-17 07:09:17','success','Reactivation successful'),(20,57,'cd52deddc6e826728e76a8cf810b92e7e81575d2b841fd4a69ba750e5639cf16','activate','119.39.66.23','2025-11-06 06:16:59','success','Activation successful');
/*!40000 ALTER TABLE `validation_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'voice_changer_license'
--

--
-- Dumping routines for database 'voice_changer_license'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-06 21:18:10
