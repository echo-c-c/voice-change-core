"""
本地授权存储模块
加密存储授权信息到本地
"""
import os
import json
from datetime import datetime
from .crypto_utils import AESCrypto


class LocalLicenseStorage:
    """本地授权存储管理器"""
    
    def __init__(self, storage_file='.license_data'):
        """
        初始化存储管理器
        
        Args:
            storage_file: 存储文件路径
        """
        self.storage_file = storage_file
        self.crypto = AESCrypto()
    
    def save_license(self, license_data: dict):
        """
        保存授权信息到本地
        
        Args:
            license_data: 授权数据
        """
        try:
            # 添加时间戳
            license_data['saved_at'] = datetime.now().isoformat()
            
            # 转换为JSON
            json_str = json.dumps(license_data, ensure_ascii=False)
            
            # 加密
            encrypted = self.crypto.encrypt(json_str)
            
            # 写入文件
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                f.write(encrypted)
            
            return True
        except Exception as e:
            print(f"保存授权信息失败: {e}")
            return False
    
    def load_license(self) -> dict:
        """
        从本地加载授权信息
        
        Returns:
            授权数据字典，失败返回None
        """
        try:
            if not os.path.exists(self.storage_file):
                return None
            
            # 读取文件
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                encrypted = f.read()
            
            # 解密
            decrypted = self.crypto.decrypt(encrypted)
            if not decrypted:
                return None
            
            # 解析JSON
            license_data = json.loads(decrypted)
            
            return license_data
        except Exception as e:
            print(f"加载授权信息失败: {e}")
            return None
    
    def clear_license(self):
        """清除本地授权信息"""
        try:
            if os.path.exists(self.storage_file):
                os.remove(self.storage_file)
            return True
        except Exception as e:
            print(f"清除授权信息失败: {e}")
            return False
    
    def update_field(self, field: str, value):
        """
        更新授权信息的某个字段
        
        Args:
            field: 字段名
            value: 新值
        """
        license_data = self.load_license()
        if license_data:
            license_data[field] = value
            return self.save_license(license_data)
        return False


if __name__ == '__main__':
    # 测试本地存储
    print("=" * 60)
    print("本地授权存储测试")
    print("=" * 60)
    
    storage = LocalLicenseStorage('test_license.dat')
    
    # 保存授权信息
    test_data = {
        'license_key': 'TEST-AAAA-BBBB-CCCC-DDDD',
        'machine_id': 'abc123def456',
        'device_name': 'Test Device',
        'activated_at': datetime.now().isoformat(),
        'offline_token': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...'
    }
    
    print("\n1. 保存授权信息:")
    if storage.save_license(test_data):
        print("   ✓ 保存成功")
    
    # 加载授权信息
    print("\n2. 加载授权信息:")
    loaded_data = storage.load_license()
    if loaded_data:
        print("   ✓ 加载成功")
        for key, value in loaded_data.items():
            print(f"   {key}: {value}")
    
    # 更新字段
    print("\n3. 更新字段:")
    if storage.update_field('last_validated', datetime.now().isoformat()):
        print("   ✓ 更新成功")
    
    # 清除授权
    print("\n4. 清除授权:")
    if storage.clear_license():
        print("   ✓ 清除成功")
    
    print("\n" + "=" * 60)

