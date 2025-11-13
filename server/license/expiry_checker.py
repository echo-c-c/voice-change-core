"""
授权过期检查服务
后台定时检查过期的授权码并通知相关设备
"""
import threading
import time
from datetime import datetime
from typing import List, Dict

from license_manager import LicenseManager


class LicenseExpiryChecker:
    """授权过期检查器"""
    
    def __init__(self, check_interval: int = 60):
        """
        初始化过期检查器
        
        Args:
            check_interval: 检查间隔（秒），默认60秒
        """
        self.check_interval = check_interval
        self.running = False
        self.thread = None
        self.license_manager = LicenseManager()
    
    def start_checker(self):
        """启动后台检查线程"""
        if self.running:
            print("Expiry checker is already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._check_loop, daemon=True)
        self.thread.start()
        print(f"Expiry checker started (check interval: {self.check_interval}s)")
    
    def stop_checker(self):
        """停止后台检查线程"""
        if not self.running:
            print("Expiry checker is not running")
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("Expiry checker stopped")
    
    def _check_loop(self):
        """检查循环"""
        print("Starting expiry check loop...")
        
        while self.running:
            try:
                # 检查过期的授权码
                expired_list = self.check_expired_licenses()
                
                if expired_list:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
                          f"Found {len(expired_list)} expired license(s)")
                    
                    # 通知相关设备
                    self.notify_expired_devices(expired_list)
                
            except Exception as e:
                print(f"Error in expiry check loop: {e}")
            
            # 等待下一次检查
            time.sleep(self.check_interval)
    
    def check_expired_licenses(self) -> List[Dict]:
        """
        检查所有已过期但未通知的授权码
        
        Returns:
            过期授权码列表
        """
        try:
            expired_list = self.license_manager.check_expired_licenses()
            return expired_list
        except Exception as e:
            print(f"Error checking expired licenses: {e}")
            return []
    
    def notify_expired_devices(self, expired_list: List[Dict]):
        """
        通知过期设备
        
        Args:
            expired_list: 过期授权码列表
        """
        for item in expired_list:
            try:
                print(f"License expired notification:")
                print(f"  - License Key: {item['license_key']}")
                print(f"  - Machine ID: {item['machine_id']}")
                print(f"  - Device Name: {item['device_name']}")
                print(f"  - Expired At: {item['expires_at']}")
                
                # 这里可以添加更多通知方式：
                # 1. 发送邮件通知
                # 2. 推送WebSocket消息到客户端
                # 3. 记录到日志文件
                # 4. 调用webhook
                
            except Exception as e:
                print(f"Error notifying device: {e}")
    
    def manual_check(self) -> Dict:
        """
        手动触发一次检查（用于测试）
        
        Returns:
            检查结果
        """
        print("Manual expiry check triggered...")
        expired_list = self.check_expired_licenses()
        
        if expired_list:
            self.notify_expired_devices(expired_list)
        
        return {
            "checked_at": datetime.now().isoformat(),
            "expired_count": len(expired_list),
            "expired_licenses": expired_list
        }


# 全局实例
_expiry_checker_instance = None


def get_expiry_checker(check_interval: int = 60) -> LicenseExpiryChecker:
    """
    获取全局过期检查器实例（单例模式）
    
    Args:
        check_interval: 检查间隔（秒）
    
    Returns:
        LicenseExpiryChecker实例
    """
    global _expiry_checker_instance
    
    if _expiry_checker_instance is None:
        _expiry_checker_instance = LicenseExpiryChecker(check_interval)
    
    return _expiry_checker_instance


if __name__ == '__main__':
    # 测试过期检查器
    print("=" * 60)
    print("License Expiry Checker Test")
    print("=" * 60)
    
    checker = LicenseExpiryChecker(check_interval=10)  # 10秒检查一次（测试用）
    
    # 手动检查一次
    print("\nManual check:")
    result = checker.manual_check()
    print(f"Result: {result}")
    
    # 启动后台检查
    print("\nStarting background checker...")
    checker.start_checker()
    
    try:
        # 运行30秒后停止
        print("Running for 30 seconds...")
        time.sleep(30)
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        checker.stop_checker()
    
    print("\n" + "=" * 60)

