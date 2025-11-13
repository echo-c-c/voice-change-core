"""
数据库连接测试脚本
用于验证MySQL数据库配置是否正确
"""
import sys
import json
import os
from pathlib import Path

def load_config():
    """加载配置文件"""
    config_path = Path(__file__).parent / 'config.json'
    
    if not config_path.exists():
        print("❌ 配置文件不存在: config.json")
        print("\n请确保 server/license/config.json 文件存在")
        return None
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")
        return None

def test_pymysql_import():
    """测试PyMySQL是否已安装"""
    print("[1/4] 检查PyMySQL...")
    try:
        import pymysql
        print(f"  ✓ PyMySQL版本: {pymysql.__version__}")
        return True
    except ImportError:
        print("  ❌ PyMySQL未安装")
        print("\n请运行: pip install pymysql")
        return False

def test_config(config):
    """测试配置文件"""
    print("\n[2/4] 检查配置文件...")
    
    if 'database' not in config:
        print("  ❌ 配置文件缺少 'database' 部分")
        return False
    
    db_config = config['database']
    required_keys = ['host', 'port', 'user', 'password', 'database']
    
    for key in required_keys:
        if key not in db_config:
            print(f"  ❌ 配置缺少字段: {key}")
            return False
    
    print("  ✓ 配置文件格式正确")
    print(f"  - 主机: {db_config['host']}")
    print(f"  - 端口: {db_config['port']}")
    print(f"  - 用户: {db_config['user']}")
    print(f"  - 数据库: {db_config['database']}")
    print(f"  - 密码: {'*' * len(str(db_config['password']))}")
    
    return True

def test_mysql_connection(config):
    """测试MySQL连接"""
    print("\n[3/4] 测试MySQL连接...")
    
    try:
        import pymysql
        
        db_config = config['database']
        
        # 尝试连接
        connection = pymysql.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            charset='utf8mb4'
        )
        
        print("  ✓ 数据库连接成功")
        
        # 测试查询
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0]
            print(f"  ✓ MySQL版本: {version}")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"  ❌ 数据库连接失败: {e}")
        print("\n可能的原因:")
        print("  1. MySQL服务未启动")
        print("  2. 数据库密码错误")
        print("  3. 数据库不存在")
        print("  4. 防火墙阻止连接")
        return False

def test_tables(config):
    """测试数据库表是否存在"""
    print("\n[4/4] 检查数据库表...")
    
    try:
        import pymysql
        
        db_config = config['database']
        connection = pymysql.connect(
            host=db_config['host'],
            port=db_config['port'],
            user=db_config['user'],
            password=db_config['password'],
            database=db_config['database'],
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            tables = [row[0] for row in cursor.fetchall()]
        
        connection.close()
        
        required_tables = [
            'licenses',
            'device_bindings',
            'validation_logs',
            'admins',
            'expiry_notifications',
            'users',
            'user_licenses'
        ]
        
        missing_tables = []
        for table in required_tables:
            if table in tables:
                print(f"  ✓ 表 {table} 存在")
            else:
                print(f"  ❌ 表 {table} 不存在")
                missing_tables.append(table)
        
        if missing_tables:
            print(f"\n❌ 缺少 {len(missing_tables)} 个表")
            print("\n请运行SQL脚本创建表:")
            print("  mysql -u root -p < server/license/database.sql")
            return False
        
        print(f"\n✓ 所有 {len(required_tables)} 个表都存在")
        return True
        
    except Exception as e:
        print(f"  ❌ 检查表失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 70)
    print("  Voice Changer - 数据库连接测试")
    print("=" * 70)
    print()
    
    # 加载配置
    config = load_config()
    if not config:
        sys.exit(1)
    
    # 运行测试
    tests = [
        lambda: test_pymysql_import(),
        lambda: test_config(config),
        lambda: test_mysql_connection(config),
        lambda: test_tables(config)
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"❌ 测试异常: {e}")
            results.append(False)
            break
    
    # 汇总结果
    print("\n" + "=" * 70)
    print("  测试结果")
    print("=" * 70)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\n通过测试: {passed}/{total}")
    
    if passed == total:
        print("\n✓ 所有测试通过！数据库配置正确。")
        print("\n下一步:")
        print("  1. 启动授权服务器: python start_license_server.py")
        print("  2. 启动管理后台: python ../admin/admin_api.py")
    else:
        print(f"\n❌ {total - passed} 个测试失败")
        print("\n请根据错误提示修复问题，然后重新运行此脚本")
    
    print("\n" + "=" * 70)

if __name__ == '__main__':
    main()

