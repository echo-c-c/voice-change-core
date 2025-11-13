"""
客户端授权验证模块
集成到Voice Changer客户端
"""
import requests
import json
import os
from datetime import datetime, timedelta
from typing import Tuple, Optional, Dict

from .machine_fingerprint import generate_machine_id, get_device_info
from .local_storage import LocalLicenseStorage
from .crypto_utils import JWTToken


# 加载配置
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

# 授权服务器地址（这里需要替换为实际的服务器地址）
LICENSE_SERVER_URL = "http://localhost:8000"  # 开发环境
# LICENSE_SERVER_URL = "https://your-license-server.com"  # 生产环境


class ClientLicenseManager:
    """客户端授权管理器"""
    
    def __init__(self):
        self.storage = LocalLicenseStorage()
        self.machine_id = generate_machine_id()
        self.device_info = get_device_info()
        self.heartbeat_interval = config['security']['heartbeat_interval_minutes']
    
    def is_licensed(self) -> bool:
        """
        检查是否已授权
        
        Returns:
            是否已授权
        """
        # 1. 检查本地授权信息
        license_data = self.storage.load_license()
        if not license_data:
            return False
        
        # 2. 检查离线token是否有效
        if license_data.get('offline_token'):
            if self._validate_offline_token(license_data['offline_token']):
                return True
        
        # 3. 尝试在线验证
        try:
            success, _ = self._online_validate(license_data.get('license_key'))
            return success
        except:
            # 网络错误，检查最后验证时间
            last_validated = license_data.get('last_validated')
            if last_validated:
                last_time = datetime.fromisoformat(last_validated)
                # 允许最多7天离线
                if datetime.now() - last_time < timedelta(days=7):
                    return True
        
        return False
    
    def activate(self, license_key: str) -> Tuple[bool, str]:
        """
        激活授权码
        
        Args:
            license_key: 授权码
        
        Returns:
            (成功标志, 消息)
        """
        try:
            # 调用授权服务器激活接口
            response = requests.post(
                f"{LICENSE_SERVER_URL}/api/v1/license/activate",
                json={
                    'license_key': license_key,
                    'machine_id': self.machine_id,
                    'device_name': self.device_info['device_name']
                },
                timeout=10
            )
            
            data = response.json()
            
            if response.status_code == 200 and data.get('success'):
                # 保存授权信息到本地
                license_info = data.get('data', {})
                license_info['license_key'] = license_key
                license_info['machine_id'] = self.machine_id
                license_info['last_validated'] = datetime.now().isoformat()
                
                self.storage.save_license(license_info)
                
                # 获取离线token
                self._get_offline_token(license_key)
                
                return True, data.get('message', '激活成功')
            else:
                return False, data.get('detail', '激活失败')
                
        except requests.exceptions.RequestException as e:
            return False, f"网络错误: {str(e)}"
        except Exception as e:
            return False, f"激活失败: {str(e)}"
    
    def validate(self) -> Tuple[bool, str]:
        """
        验证授权（心跳）
        
        Returns:
            (成功标志, 消息)
        """
        license_data = self.storage.load_license()
        if not license_data:
            return False, "未找到授权信息"
        
        license_key = license_data.get('license_key')
        if not license_key:
            return False, "授权信息不完整"
        
        return self._online_validate(license_key)
    
    def deactivate(self) -> Tuple[bool, str]:
        """
        解绑当前设备
        
        Returns:
            (成功标志, 消息)
        """
        license_data = self.storage.load_license()
        if not license_data:
            return False, "未找到授权信息"
        
        license_key = license_data.get('license_key')
        if not license_key:
            return False, "授权信息不完整"
        
        try:
            response = requests.post(
                f"{LICENSE_SERVER_URL}/api/v1/license/deactivate",
                json={
                    'license_key': license_key,
                    'machine_id': self.machine_id
                },
                timeout=10
            )
            
            data = response.json()
            
            if response.status_code == 200 and data.get('success'):
                # 清除本地授权信息
                self.storage.clear_license()
                return True, data.get('message', '解绑成功')
            else:
                return False, data.get('detail', '解绑失败')
                
        except Exception as e:
            return False, f"解绑失败: {str(e)}"
    
    def get_license_info(self) -> Optional[Dict]:
        """
        获取本地授权信息
        
        Returns:
            授权信息字典
        """
        return self.storage.load_license()
    
    def _online_validate(self, license_key: str) -> Tuple[bool, str]:
        """在线验证"""
        try:
            response = requests.post(
                f"{LICENSE_SERVER_URL}/api/v1/license/validate",
                json={
                    'license_key': license_key,
                    'machine_id': self.machine_id
                },
                timeout=10
            )
            
            data = response.json()
            
            if response.status_code == 200 and data.get('success'):
                # 更新最后验证时间
                self.storage.update_field('last_validated', datetime.now().isoformat())
                return True, '验证成功'
            else:
                return False, data.get('detail', '验证失败')
                
        except Exception as e:
            raise e
    
    def _get_offline_token(self, license_key: str, days: int = 30):
        """获取离线token"""
        try:
            response = requests.post(
                f"{LICENSE_SERVER_URL}/api/v1/license/offline-token",
                json={
                    'license_key': license_key,
                    'machine_id': self.machine_id,
                    'days': days
                },
                timeout=10
            )
            
            data = response.json()
            
            if response.status_code == 200 and data.get('success'):
                token = data.get('token')
                if token:
                    # 保存token到本地
                    self.storage.update_field('offline_token', token)
                    self.storage.update_field('offline_token_expires', 
                        (datetime.now() + timedelta(days=days)).isoformat())
                    return True
        except:
            pass
        
        return False
    
    def _validate_offline_token(self, token: str) -> bool:
        """验证离线token"""
        try:
            payload = JWTToken.verify_token(token)
            if not payload:
                return False
            
            # 验证机器ID
            if payload.get('machine_id') != self.machine_id:
                return False
            
            return True
        except:
            return False


# 全局实例
_license_manager_instance = None


def get_license_manager() -> ClientLicenseManager:
    """获取授权管理器单例"""
    global _license_manager_instance
    if _license_manager_instance is None:
        _license_manager_instance = ClientLicenseManager()
    return _license_manager_instance


if __name__ == '__main__':
    # 测试客户端授权管理器
    print("=" * 60)
    print("客户端授权管理器测试")
    print("=" * 60)
    
    manager = get_license_manager()
    
    print(f"\n当前机器ID: {manager.machine_id}")
    print(f"设备名称: {manager.device_info['device_name']}")
    
    # 检查授权状态
    print("\n1. 检查授权状态:")
    if manager.is_licensed():
        print("   ✓ 已授权")
        license_info = manager.get_license_info()
        if license_info:
            print(f"   授权码: {license_info.get('license_key')}")
            print(f"   设备名称: {license_info.get('device_name')}")
    else:
        print("   ✗ 未授权")
        
        # 尝试激活
        print("\n2. 激活授权码:")
        test_license_key = input("   请输入授权码: ").strip()
        if test_license_key:
            success, message = manager.activate(test_license_key)
            print(f"   结果: {message}")
    
    print("\n" + "=" * 60)

