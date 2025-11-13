-- Voice Changer 授权系统数据库
-- 创建数据库
CREATE DATABASE IF NOT EXISTS voice_changer_license 
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE voice_changer_license;

-- 授权码表
CREATE TABLE IF NOT EXISTS licenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    license_key VARCHAR(64) UNIQUE NOT NULL COMMENT '授权码',
    product_type VARCHAR(32) DEFAULT 'standard' COMMENT '产品类型',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    expires_at TIMESTAMP NULL COMMENT '过期时间（NULL表示永久，精确到分钟）',
    max_devices INT DEFAULT 1 COMMENT '最大绑定设备数',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
    expire_notified BOOLEAN DEFAULT FALSE COMMENT '是否已发送过期通知',
    notes TEXT COMMENT '备注信息',
    INDEX idx_license_key (license_key),
    INDEX idx_is_active (is_active),
    INDEX idx_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='授权码表';

-- 设备绑定表
CREATE TABLE IF NOT EXISTS device_bindings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    license_id INT NOT NULL COMMENT '关联的授权码ID',
    machine_id VARCHAR(128) NOT NULL COMMENT '机器唯一标识',
    device_name VARCHAR(255) COMMENT '设备名称',
    bound_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '绑定时间',
    first_activated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '首次激活时间',
    last_validated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后验证时间',
    is_permanent BOOLEAN DEFAULT TRUE COMMENT '是否永久绑定',
    FOREIGN KEY (license_id) REFERENCES licenses(id) ON DELETE CASCADE,
    UNIQUE KEY unique_license (license_id) COMMENT '确保一个授权码只能绑定一次',
    INDEX idx_machine_id (machine_id),
    INDEX idx_license_id (license_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备绑定表';

-- 验证日志表
CREATE TABLE IF NOT EXISTS validation_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    license_id INT COMMENT '授权码ID',
    machine_id VARCHAR(128) COMMENT '机器标识',
    action VARCHAR(32) NOT NULL COMMENT '操作类型（activate/validate/deactivate/offline_token）',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    result VARCHAR(32) NOT NULL COMMENT '结果（success/failed）',
    error_msg TEXT COMMENT '错误信息',
    INDEX idx_license_id (license_id),
    INDEX idx_machine_id (machine_id),
    INDEX idx_created_at (created_at),
    INDEX idx_action (action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='验证日志表';

-- 管理员表
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL COMMENT '用户名',
    password_hash VARCHAR(128) NOT NULL COMMENT '密码哈希',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    last_login_at TIMESTAMP NULL COMMENT '最后登录时间',
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='管理员表';

-- 过期通知表
CREATE TABLE IF NOT EXISTS expiry_notifications (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    machine_id VARCHAR(128) NOT NULL COMMENT '机器标识',
    license_key VARCHAR(64) NOT NULL COMMENT '授权码',
    expired_at TIMESTAMP NOT NULL COMMENT '过期时间',
    notified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '通知时间',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '状态（pending/acknowledged）',
    INDEX idx_machine (machine_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='过期通知表';

-- 用户表（新增 - 用于用户名密码登录系统）
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希（bcrypt）',
    email VARCHAR(100) COMMENT '邮箱',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
    last_login TIMESTAMP NULL COMMENT '最后登录时间',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否激活',
    avatar_url VARCHAR(255) COMMENT '头像URL',
    nickname VARCHAR(100) COMMENT '昵称',
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 用户授权码关联表（新增）
CREATE TABLE IF NOT EXISTS user_licenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    license_id INT NOT NULL COMMENT '授权码ID',
    bound_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '绑定时间',
    is_primary BOOLEAN DEFAULT FALSE COMMENT '是否为主授权',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (license_id) REFERENCES licenses(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_license (user_id, license_id) COMMENT '防止重复绑定',
    INDEX idx_user_id (user_id),
    INDEX idx_license_id (license_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户授权码关联表';

-- 插入默认管理员账号 (admin/admin123)
-- 密码使用 SHA-256 哈希
INSERT INTO admins (username, password_hash) VALUES 
('admin', 'SHA2(\'admin123\', 256)');

-- 插入测试授权码
INSERT INTO licenses (license_key, product_type, max_devices, notes) VALUES
('TEST-AAAA-BBBB-CCCC-DDDD', 'standard', 1, '测试授权码 - 单设备'),
('TEST-1111-2222-3333-4444', 'professional', 3, '测试授权码 - 专业版（3设备）'),
('DEMO-XXXX-YYYY-ZZZZ-WWWW', 'enterprise', 10, '演示授权码 - 企业版（10设备）');

