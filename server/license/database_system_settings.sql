-- 系统配置表
CREATE TABLE IF NOT EXISTS system_settings (
    id INT PRIMARY KEY AUTO_INCREMENT,
    setting_key VARCHAR(100) UNIQUE NOT NULL COMMENT '配置键',
    setting_value TEXT COMMENT '配置值',
    setting_type VARCHAR(50) DEFAULT 'string' COMMENT '值类型：string, number, boolean, json',
    description VARCHAR(255) COMMENT '配置说明',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_key (setting_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

-- 插入默认系统名称
INSERT INTO system_settings (setting_key, setting_value, setting_type, description) 
VALUES ('app_name', 'UI·变声', 'string', '系统显示名称')
ON DUPLICATE KEY UPDATE setting_value = 'UI·变声';




