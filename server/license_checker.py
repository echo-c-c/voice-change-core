"""
授权检查器（客户端使用）
用于Voice Changer启动时检查授权并定期验证
支持重试机制和超时配置
"""
import os
import sys
import time
import threading
import webbrowser
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError
from typing import Optional, List, Dict
from datetime import datetime

# 添加license目录到路径
license_dir = os.path.join(os.path.dirname(__file__), 'license')
sys.path.insert(0, license_dir)

from machine_fingerprint import generate_machine_id, get_device_info


class LicenseChecker:
    """授权检查器"""
    
    def __init__(
        self, 
        license_server_url: str = "http://42.194.185.115:8000",
        connect_timeout: int = 10,
        read_timeout: int = 30,
        max_retries: int = 3,
        retry_backoff: float = 1.0,
        check_interval: int = 3600
    ):
        """
        初始化授权检查器
        
        Args:
            license_server_url: 授权服务器地址（默认: http://42.194.185.115:8000）
            connect_timeout: 连接超时时间（秒）
            read_timeout: 读取超时时间（秒）
            max_retries: 最大重试次数
            retry_backoff: 重试退避基数（秒）
            check_interval: 定期检查间隔（秒，默认1小时）
        """
        self.license_server_url = license_server_url.rstrip('/')
        self.machine_id = generate_machine_id()
        self.device_info = get_device_info()
        self.is_authorized = False
        self.licenses = []
        
        # 超时配置
        self.connect_timeout = connect_timeout
        self.read_timeout = read_timeout
        self.timeout = (connect_timeout, read_timeout)
        
        # 重试配置
        self.max_retries = max_retries
        self.retry_backoff = retry_backoff
        
        # 定期检查配置
        self.check_interval = check_interval
        
        # 线程控制
        self.check_thread = None
        self.running = False
    
    def _make_request_with_retry(self, url: str, params: Optional[Dict] = None) -> Optional[requests.Response]:
        """
        带重试机制的HTTP请求
        
        Args:
            url: 请求URL
            params: 请求参数
            
        Returns:
            响应对象，失败返回None
        """
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                if attempt > 0:
                    # 指数退避：1s, 2s, 4s...
                    wait_time = self.retry_backoff * (2 ** (attempt - 1))
                    print(f"Retrying request (attempt {attempt + 1}/{self.max_retries}) after {wait_time}s...")
                    time.sleep(wait_time)
                
                response = requests.get(
                    url,
                    params=params,
                    timeout=self.timeout
                )
                
                # 成功响应，返回结果
                return response
                
            except ConnectionError as e:
                last_error = f"Connection error: {e}"
                print(f"Connection error (attempt {attempt + 1}/{self.max_retries}): {e}")
                
            except Timeout as e:
                last_error = f"Timeout error: {e}"
                print(f"Request timeout (attempt {attempt + 1}/{self.max_retries}): {e}")
                
            except RequestException as e:
                last_error = f"Request error: {e}"
                print(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                
            except Exception as e:
                last_error = f"Unexpected error: {e}"
                print(f"Unexpected error (attempt {attempt + 1}/{self.max_retries}): {e}")
        
        # 所有重试都失败
        print(f"All {self.max_retries} retry attempts failed. Last error: {last_error}")
        return None
    
    def check_authorization(self, callback=None) -> bool:
        """
        检查当前机器是否已授权（带重试机制）

        Args:
            callback: 可选的回调函数，用于报告状态变化

        Returns:
            是否已授权
        """
        try:
            print(f"Checking authorization status... (server: {self.license_server_url})")

            if callback:
                callback('checking', '正在检查授权...')

            response = self._make_request_with_retry(
                f"{self.license_server_url}/api/v1/license/machine-status",
                params={'machine_id': self.machine_id}
            )

            if response is None:
                print("Failed to connect to license server after retries")
                if callback:
                    callback('failed', 'Failed to connect to license server')
                return False

            if response.status_code == 200:
                data = response.json()
                self.licenses = data.get('licenses', [])
                self.is_authorized = data.get('has_valid_license', False)

                if self.is_authorized:
                    print(f"Authorization verified: {len(self.licenses)} license(s) found")
                    if callback:
                        callback('passed', f'Authorization verified: {len(self.licenses)} license(s)', self.licenses)
                    return True
                else:
                    print("No valid license found")
                    if callback:
                        callback('failed', 'No valid license found')
                    return False
            else:
                print(f"Authorization check failed: HTTP {response.status_code}")
                if response.status_code >= 500:
                    print("Server error, this may be temporary")
                if callback:
                    callback('failed', f'HTTP {response.status_code}')
                return False

        except Exception as e:
            print(f"Error checking authorization: {e}")
            import traceback
            traceback.print_exc()
            if callback:
                callback('failed', str(e))
            return False
    
    def open_auth_page(self):
        """打开授权页面"""
        # 将机器ID作为URL参数传递，确保授权页面使用正确的机器ID
        auth_url = f"{self.license_server_url}/auth?machine_id={self.machine_id}"
        print(f"Opening authorization page: {auth_url}")
        print(f"Machine ID: {self.machine_id}")
        print(f"请在授权页面使用此机器ID激活授权码")
        
        try:
            webbrowser.open(auth_url)
            print("Authorization page opened in browser")
        except Exception as e:
            print(f"Failed to open browser: {e}")
            print(f"Please manually open: {auth_url}")
            print(f"重要：请确保在授权页面使用机器ID: {self.machine_id}")
    
    def wait_for_authorization(self, timeout: int = 600, check_interval: int = 5) -> bool:
        """
        等待用户激活授权
        
        Args:
            timeout: 超时时间（秒）
            check_interval: 检查间隔（秒）
        
        Returns:
            是否授权成功
        """
        print(f"Waiting for authorization (timeout: {timeout}s)...")
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # 检查授权状态
            if self.check_authorization():
                print("Authorization successful!")
                return True
            
            # 等待一段时间后再检查
            time.sleep(check_interval)
            elapsed = int(time.time() - start_time)
            print(f"Waiting... ({elapsed}/{timeout}s)")
        
        print("Authorization timeout")
        return False
    
    def start_periodic_check(self):
        """启动定期授权检查（后台线程）"""
        if self.running:
            print("Periodic check is already running")
            return
        
        self.running = True
        self.check_thread = threading.Thread(target=self._periodic_check_loop, daemon=True)
        self.check_thread.start()
        interval_minutes = self.check_interval // 60
        print(f"Started periodic authorization check (interval: {interval_minutes} minutes / {self.check_interval}s)")
    
    def stop_periodic_check(self):
        """停止定期授权检查"""
        if not self.running:
            return
        
        self.running = False
        if self.check_thread:
            self.check_thread.join(timeout=5)
        print("Stopped periodic authorization check")
    
    def _periodic_check_loop(self):
        """定期检查循环"""
        while self.running:
            try:
                # 等待一段时间
                time.sleep(self.check_interval)
                
                # 检查授权状态
                was_authorized = self.is_authorized
                self.check_authorization()
                
                # 如果授权状态变化
                if was_authorized and not self.is_authorized:
                    print("=" * 70)
                    print("WARNING: Authorization has expired or been revoked!")
                    print("=" * 70)
                    self.handle_license_expired()
                elif not was_authorized and self.is_authorized:
                    print("Authorization restored")
                
            except Exception as e:
                print(f"Error in periodic check: {e}")
    
    def handle_license_expired(self):
        """处理授权过期"""
        print("\n" + "=" * 70)
        print("LICENSE EXPIRED")
        print("=" * 70)
        print("Your license has expired.")
        print("Voice Changer service will stop.")
        print("Please activate a new license to continue using the service.")
        print("=" * 70 + "\n")
        
        # 打开授权页面
        self.open_auth_page()
        
        # 停止Voice Changer服务
        self.stop_voice_changer_service()
    
    def stop_voice_changer_service(self):
        """停止Voice Changer服务"""
        print("Stopping Voice Changer service...")
        
        # 设置全局停止标志
        os.environ['VC_AUTHORIZED'] = '0'
        os.environ['VC_SHOULD_STOP'] = '1'
        
        # 可以在这里添加更多停止逻辑
        # 例如：发送停止信号到主服务线程
    
    def get_license_info(self) -> List[Dict]:
        """
        获取当前授权信息
        
        Returns:
            授权列表
        """
        return self.licenses
    
    def check_expiry_notifications(self) -> List[Dict]:
        """
        检查过期通知（带重试机制）
        
        Returns:
            过期通知列表
        """
        try:
            response = self._make_request_with_retry(
                f"{self.license_server_url}/api/v1/license/check-expiry",
                params={'machine_id': self.machine_id}
            )
            
            if response and response.status_code == 200:
                data = response.json()
                return data.get('notifications', [])
            else:
                return []
                
        except Exception as e:
            print(f"Error checking expiry notifications: {e}")
            return []
    
    def test_connection(self) -> bool:
        """
        测试授权服务器连接
        
        Returns:
            是否连接成功
        """
        try:
            print(f"Testing connection to license server: {self.license_server_url}")
            response = self._make_request_with_retry(
                f"{self.license_server_url}/api/v1/health"
            )
            
            if response and response.status_code == 200:
                print("✓ License server connection test successful")
                return True
            else:
                print(f"✗ License server health check failed: {response.status_code if response else 'No response'}")
                return False
                
        except Exception as e:
            print(f"✗ License server connection test failed: {e}")
            return False


def main():
    """测试授权检查器"""
    print("=" * 70)
    print("License Checker Test")
    print("=" * 70)
    
    checker = LicenseChecker()
    
    print(f"\nMachine ID: {checker.machine_id}")
    print(f"Device Name: {checker.device_info['device_name']}")
    
    # 检查授权
    print("\n1. Checking authorization...")
    if checker.check_authorization():
        print("   ✓ Already authorized")
        print(f"   Active licenses: {len(checker.licenses)}")
        
        for lic in checker.licenses:
            print(f"\n   License: {lic['license_key']}")
            print(f"   Type: {lic['product_type']}")
            if lic['expires_at']:
                print(f"   Expires: {lic['expires_at']}")
            else:
                print(f"   Expires: Never (permanent)")
    else:
        print("   ✗ Not authorized")
        print("\n2. Opening authorization page...")
        checker.open_auth_page()
        
        print("\n3. Waiting for authorization (60 seconds)...")
        if checker.wait_for_authorization(timeout=60, check_interval=5):
            print("   ✓ Authorization successful!")
        else:
            print("   ✗ Authorization failed or timeout")
    
    # 启动定期检查
    print("\n4. Starting periodic check...")
    checker.start_periodic_check()
    
    try:
        print("   Running for 30 seconds...")
        time.sleep(30)
    except KeyboardInterrupt:
        print("\n   Interrupted by user")
    finally:
        checker.stop_periodic_check()
    
    print("\n" + "=" * 70)
    print("Test completed")
    print("=" * 70)


if __name__ == '__main__':
    main()

