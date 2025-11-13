"""
授权管理器 - 业务逻辑层（重构版 - 一码一机、时效管理）
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple, List
import json

from db_config import execute_query, execute_insert, execute_update
from crypto_utils import RSACrypto
from machine_fingerprint import generate_machine_id


class LicenseManager:
    """授权管理器"""
    
    def __init__(self):
        self.rsa_crypto = RSACrypto()
    
    def activate_license(
        self, 
        license_key: str, 
        machine_id: str, 
        device_name: str = None,
        ip_address: str = None
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        激活授权码并绑定设备（一码一机，永久绑定）
        
        Args:
            license_key: 授权码
            machine_id: 机器唯一标识
            device_name: 设备名称
            ip_address: IP地址
        
        Returns:
            (成功标志, 消息, 授权信息)
        """
        try:
            # 1. 检查授权码是否存在且有效
            license_info = execute_query(
                "SELECT * FROM licenses WHERE license_key = %s",
                (license_key,),
                fetch_one=True
            )
            
            if not license_info:
                self._log_validation(None, machine_id, 'activate', ip_address, 'failed', 'License key not found')
                return False, "Authorization code not found", None
            
            if not license_info['is_active']:
                self._log_validation(license_info['id'], machine_id, 'activate', ip_address, 'failed', 'License disabled')
                return False, "Authorization code has been disabled", None
            
            # 2. 检查授权码是否已过期（精确到分钟）
            if license_info['expires_at']:
                now = datetime.now().replace(second=0, microsecond=0)  # 精确到分钟
                expires = license_info['expires_at'].replace(second=0, microsecond=0)
                if now > expires:
                    self._log_validation(license_info['id'], machine_id, 'activate', ip_address, 'failed', 'License expired')
                    return False, "Authorization code has expired", None
            
            # 3. 检查授权码是否已被绑定（一码一机）
            existing_binding = execute_query(
                "SELECT * FROM device_bindings WHERE license_id = %s",
                (license_info['id'],),
                fetch_one=True
            )
            
            if existing_binding:
                # 已绑定，检查是否为当前机器
                if existing_binding['machine_id'] == machine_id:
                    # 同一台机器重新激活
                    execute_update(
                        "UPDATE device_bindings SET last_validated_at = NOW() WHERE id = %s",
                        (existing_binding['id'],)
                    )
                    self._log_validation(license_info['id'], machine_id, 'activate', ip_address, 'success', 'Reactivation successful')
                    return True, "Authorization has been activated (reactivated)", self._get_license_info(license_info['id'], machine_id)
                else:
                    # 被其他机器绑定
                    self._log_validation(license_info['id'], machine_id, 'activate', ip_address, 'failed', 'License already bound to another device')
                    return False, "This authorization code has been bound to another device", None
            
            # 4. 创建永久绑定记录
            binding_id = execute_insert(
                """INSERT INTO device_bindings 
                (license_id, machine_id, device_name, is_permanent, bound_at) 
                VALUES (%s, %s, %s, TRUE, NOW())""",
                (license_info['id'], machine_id, device_name or 'Unknown Device')
            )
            
            self._log_validation(license_info['id'], machine_id, 'activate', ip_address, 'success', 'Activation successful')
            
            return True, "Authorization activated successfully", self._get_license_info(license_info['id'], machine_id)
            
        except Exception as e:
            print(f"Error activating license: {e}")
            return False, f"System error: {str(e)}", None
    
    def validate_license(
        self, 
        license_key: str, 
        machine_id: str,
        ip_address: str = None
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        验证授权（简化版：只检查是否绑定到当前机器并检查是否过期）
        
        Args:
            license_key: 授权码
            machine_id: 机器唯一标识
            ip_address: IP地址
        
        Returns:
            (成功标志, 消息, 授权信息)
        """
        try:
            # 1. 获取授权信息
            license_info = execute_query(
                "SELECT * FROM licenses WHERE license_key = %s",
                (license_key,),
                fetch_one=True
            )
            
            if not license_info:
                self._log_validation(None, machine_id, 'validate', ip_address, 'failed', 'License not found')
                return False, "Authorization code not found", None
            
            if not license_info['is_active']:
                self._log_validation(license_info['id'], machine_id, 'validate', ip_address, 'failed', 'License disabled')
                return False, "Authorization code disabled", None
            
            # 2. 检查是否已过期（精确到分钟）
            if license_info['expires_at']:
                now = datetime.now().replace(second=0, microsecond=0)
                expires = license_info['expires_at'].replace(second=0, microsecond=0)
                if now > expires:
                    self._log_validation(license_info['id'], machine_id, 'validate', ip_address, 'failed', 'License expired')
                    return False, "Authorization code has expired", None
            
            # 3. 检查是否绑定到当前机器
            binding = execute_query(
                """SELECT * FROM device_bindings 
                WHERE license_id = %s AND machine_id = %s""",
                (license_info['id'], machine_id),
                fetch_one=True
            )
            
            if not binding:
                self._log_validation(license_info['id'], machine_id, 'validate', ip_address, 'failed', 'Device not bound')
                return False, "Device not bound, please activate first", None
            
            # 4. 更新最后验证时间
            execute_update(
                "UPDATE device_bindings SET last_validated_at = NOW() WHERE id = %s",
                (binding['id'],)
            )
            
            self._log_validation(license_info['id'], machine_id, 'validate', ip_address, 'success', 'Validation successful')
            
            return True, "Validation successful", self._get_license_info(license_info['id'], machine_id)
            
        except Exception as e:
            print(f"Error validating license: {e}")
            return False, f"System error: {str(e)}", None
    
    def get_machine_licenses(self, machine_id: str) -> List[Dict]:
        """
        获取当前机器的所有授权码（过滤掉已过期的）
        
        Args:
            machine_id: 机器唯一标识
        
        Returns:
            授权码列表（包含过期时间）
        """
        try:
            # 获取该机器的所有绑定
            bindings = execute_query(
                """SELECT db.*, l.license_key, l.expires_at, l.is_active, l.product_type
                FROM device_bindings db
                JOIN licenses l ON db.license_id = l.id
                WHERE db.machine_id = %s""",
                (machine_id,)
            )
            
            if not bindings:
                return []
            
            result = []
            now = datetime.now().replace(second=0, microsecond=0)
            
            for binding in bindings:
                # 检查是否过期
                is_expired = False
                if binding['expires_at']:
                    expires = binding['expires_at'].replace(second=0, microsecond=0)
                    is_expired = now > expires
                
                # 只返回未过期且激活的授权码
                if not is_expired and binding['is_active']:
                    result.append({
                        'license_key': binding['license_key'],
                        'product_type': binding['product_type'],
                        'expires_at': binding['expires_at'].isoformat() if binding['expires_at'] else None,
                        'bound_at': binding['bound_at'].isoformat() if binding.get('bound_at') else None,
                        'is_permanent': binding.get('is_permanent', True)
                    })
            
            return result
            
        except Exception as e:
            print(f"Error getting machine licenses: {e}")
            return []
    
    def check_expired_licenses(self) -> List[Dict]:
        """
        检查所有已过期但未通知的授权码
        
        Returns:
            过期授权码列表（包含绑定的机器信息）
        """
        try:
            now = datetime.now().replace(second=0, microsecond=0)
            
            # 查询已过期但未通知的授权码
            expired_licenses = execute_query(
                """SELECT l.id, l.license_key, l.expires_at, l.expire_notified,
                   db.machine_id, db.device_name
                FROM licenses l
                JOIN device_bindings db ON l.id = db.license_id
                WHERE l.expires_at IS NOT NULL 
                AND l.expires_at <= %s 
                AND l.expire_notified = FALSE
                AND l.is_active = TRUE""",
                (now,)
            )
            
            if not expired_licenses:
                return []
            
            result = []
            for lic in expired_licenses:
                result.append({
                    'license_id': lic['id'],
                    'license_key': lic['license_key'],
                    'expires_at': lic['expires_at'].isoformat(),
                    'machine_id': lic['machine_id'],
                    'device_name': lic['device_name']
                })
                
                # 标记为已通知
                execute_update(
                    "UPDATE licenses SET expire_notified = TRUE WHERE id = %s",
                    (lic['id'],)
                )
                
                # 记录到过期通知表
                execute_insert(
                    """INSERT INTO expiry_notifications 
                    (machine_id, license_key, expired_at, status) 
                    VALUES (%s, %s, %s, 'pending')""",
                    (lic['machine_id'], lic['license_key'], lic['expires_at'])
                )
            
            return result
            
        except Exception as e:
            print(f"Error checking expired licenses: {e}")
            return []
    
    def get_expiry_notifications(self, machine_id: str) -> List[Dict]:
        """
        获取指定机器的过期通知
        
        Args:
            machine_id: 机器唯一标识
        
        Returns:
            过期通知列表
        """
        try:
            notifications = execute_query(
                """SELECT * FROM expiry_notifications 
                WHERE machine_id = %s AND status = 'pending'
                ORDER BY notified_at DESC""",
                (machine_id,)
            )
            
            if not notifications:
                return []
            
            return [
                {
                    'id': n['id'],
                    'license_key': n['license_key'],
                    'expired_at': n['expired_at'].isoformat(),
                    'notified_at': n['notified_at'].isoformat()
                }
                for n in notifications
            ]
            
        except Exception as e:
            print(f"Error getting expiry notifications: {e}")
            return []
    
    def acknowledge_expiry_notification(self, notification_id: int) -> bool:
        """
        确认过期通知（标记为已读）
        
        Args:
            notification_id: 通知ID
        
        Returns:
            是否成功
        """
        try:
            execute_update(
                "UPDATE expiry_notifications SET status = 'acknowledged' WHERE id = %s",
                (notification_id,)
            )
            return True
        except Exception as e:
            print(f"Error acknowledging notification: {e}")
            return False
    
    def get_license_status(
        self, 
        license_key: str, 
        machine_id: str = None
    ) -> Optional[Dict]:
        """
        获取授权状态
        
        Args:
            license_key: 授权码
            machine_id: 机器唯一标识（可选）
        
        Returns:
            授权状态信息
        """
        try:
            license_info = execute_query(
                "SELECT * FROM licenses WHERE license_key = %s",
                (license_key,),
                fetch_one=True
            )
            
            if not license_info:
                return None
            
            # 检查是否过期
            is_expired = False
            if license_info['expires_at']:
                now = datetime.now().replace(second=0, microsecond=0)
                expires = license_info['expires_at'].replace(second=0, microsecond=0)
                is_expired = now > expires
            
            # 获取绑定的设备
            binding = execute_query(
                "SELECT * FROM device_bindings WHERE license_id = %s",
                (license_info['id'],),
                fetch_one=True
            )
            
            return {
                'license_key': license_key,
                'is_active': license_info['is_active'],
                'is_expired': is_expired,
                'expires_at': license_info['expires_at'].isoformat() if license_info['expires_at'] else None,
                'max_devices': license_info['max_devices'],
                'is_bound': binding is not None,
                'bound_machine_id': binding['machine_id'] if binding else None,
                'bound_device_name': binding['device_name'] if binding else None,
                'bound_at': binding['bound_at'].isoformat() if binding and binding.get('bound_at') else None,
                'current_machine_activated': binding['machine_id'] == machine_id if (binding and machine_id) else None
            }
            
        except Exception as e:
            print(f"Error getting license status: {e}")
            return None
    
    def _get_license_info(self, license_id: int, machine_id: str) -> Dict:
        """获取授权详细信息"""
        license_info = execute_query(
            "SELECT * FROM licenses WHERE id = %s",
            (license_id,),
            fetch_one=True
        )
        
        binding = execute_query(
            "SELECT * FROM device_bindings WHERE license_id = %s AND machine_id = %s",
            (license_id, machine_id),
            fetch_one=True
        )
        
        # 检查是否过期
        is_expired = False
        if license_info['expires_at']:
            now = datetime.now().replace(second=0, microsecond=0)
            expires = license_info['expires_at'].replace(second=0, microsecond=0)
            is_expired = now > expires
        
        return {
            'license_id': license_id,
            'license_key': license_info['license_key'],
            'is_active': license_info['is_active'],
            'is_expired': is_expired,
            'expires_at': license_info['expires_at'].isoformat() if license_info['expires_at'] else None,
            'max_devices': license_info['max_devices'],
            'device_name': binding['device_name'] if binding else None,
            'bound_at': binding['bound_at'].isoformat() if (binding and binding.get('bound_at')) else None,
            'activated_at': binding['first_activated_at'].isoformat() if binding else None
        }
    
    def _log_validation(
        self, 
        license_id: Optional[int], 
        machine_id: str, 
        action: str, 
        ip_address: str,
        result: str, 
        error_msg: str = None
    ):
        """记录验证日志"""
        try:
            execute_insert(
                """INSERT INTO validation_logs 
                (license_id, machine_id, action, ip_address, result, error_msg) 
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (license_id, machine_id, action, ip_address, result, error_msg)
            )
        except Exception as e:
            print(f"Failed to log validation: {e}")


if __name__ == '__main__':
    # 测试授权管理器
    from machine_fingerprint import get_device_info
    
    print("=" * 60)
    print("License Manager Test")
    print("=" * 60)
    
    manager = LicenseManager()
    device_info = get_device_info()
    
    test_license_key = "TEST-AAAA-BBBB-CCCC-DDDD"
    machine_id = device_info['machine_id']
    
    print(f"\nUsing license key: {test_license_key}")
    print(f"Machine ID: {machine_id}")
    
    # 测试激活
    print("\n1. Activate license:")
    success, msg, info = manager.activate_license(
        test_license_key, 
        machine_id, 
        device_info['device_name'],
        '127.0.0.1'
    )
    print(f"   Result: {msg}")
    if info:
        print(f"   Info: {json.dumps(info, indent=2, ensure_ascii=False)}")
    
    # 测试验证
    print("\n2. Validate license:")
    success, msg, info = manager.validate_license(test_license_key, machine_id, '127.0.0.1')
    print(f"   Result: {msg}")
    
    # 测试获取机器所有授权码
    print("\n3. Get machine licenses:")
    licenses = manager.get_machine_licenses(machine_id)
    if licenses:
        print(f"   {json.dumps(licenses, indent=2, ensure_ascii=False)}")
    else:
        print("   No licenses found")
    
    # 测试获取状态
    print("\n4. Get license status:")
    status = manager.get_license_status(test_license_key, machine_id)
    if status:
        print(f"   {json.dumps(status, indent=2, ensure_ascii=False)}")
    
    print("\n" + "=" * 60)
