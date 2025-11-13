"""
生成测试授权码
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crypto_utils import generate_license_key
from db_config import execute_insert
from datetime import datetime, timedelta


def generate_licenses(count=5, product_type='standard', max_devices=1, expires_days=None):
    """
    生成测试授权码
    
    Args:
        count: 生成数量
        product_type: 产品类型
        max_devices: 最大设备数
        expires_days: 有效期（天），None表示永久
    """
    print("=" * 60)
    print(f"生成 {count} 个测试授权码")
    print("=" * 60)
    
    # 计算过期时间
    expires_at = None
    if expires_days:
        expires_at = datetime.now() + timedelta(days=expires_days)
    
    licenses = []
    
    for i in range(count):
        license_key = generate_license_key()
        
        try:
            license_id = execute_insert(
                """INSERT INTO licenses 
                (license_key, product_type, max_devices, expires_at, notes) 
                VALUES (%s, %s, %s, %s, %s)""",
                (license_key, product_type, max_devices, expires_at, f'测试授权码 #{i+1}')
            )
            
            licenses.append({
                'id': license_id,
                'license_key': license_key,
                'product_type': product_type,
                'max_devices': max_devices,
                'expires_at': expires_at
            })
            
            print(f"\n{i+1}. {license_key}")
            print(f"   产品类型: {product_type}")
            print(f"   最大设备数: {max_devices}")
            print(f"   过期时间: {expires_at.strftime('%Y-%m-%d') if expires_at else '永久'}")
            
        except Exception as e:
            print(f"\n生成失败: {e}")
    
    print("\n" + "=" * 60)
    print(f"成功生成 {len(licenses)} 个授权码")
    print("=" * 60)
    
    return licenses


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='生成测试授权码')
    parser.add_argument('-n', '--count', type=int, default=5, help='生成数量')
    parser.add_argument('-t', '--type', default='standard', 
                        choices=['standard', 'professional', 'enterprise'],
                        help='产品类型')
    parser.add_argument('-d', '--devices', type=int, default=1, help='最大设备数')
    parser.add_argument('-e', '--expires', type=int, help='有效期（天），不指定则永久')
    
    args = parser.parse_args()
    
    generate_licenses(
        count=args.count,
        product_type=args.type,
        max_devices=args.devices,
        expires_days=args.expires
    )


if __name__ == '__main__':
    main()

