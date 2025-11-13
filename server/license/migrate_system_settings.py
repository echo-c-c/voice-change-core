"""系统配置表迁移脚本"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db_config import execute_update

def migrate():
    """执行数据库迁移"""
    sql = """
    CREATE TABLE IF NOT EXISTS system_settings (
        id INT PRIMARY KEY AUTO_INCREMENT,
        setting_key VARCHAR(100) UNIQUE NOT NULL,
        setting_value TEXT,
        setting_type VARCHAR(50) DEFAULT 'string',
        description VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_key (setting_key)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    
    try:
        execute_update(sql)
        print("✓ 系统配置表创建成功")
        
        # 插入默认值
        insert_sql = """
        INSERT INTO system_settings (setting_key, setting_value, setting_type, description) 
        VALUES ('app_name', 'UI·变声', 'string', '系统显示名称')
        ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value);
        """
        execute_update(insert_sql)
        print("✓ 默认系统名称设置成功: UI·变声")
        
    except Exception as e:
        print(f"✗ 迁移失败: {e}")

if __name__ == '__main__':
    migrate()




