"""
Voice Changer 授权验证集成示例
将此代码集成到 MMVCServerSIO.py 中
"""
import sys
import os

# 添加license模块路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'license'))

from license.client_license import get_license_manager
import time
import threading


class LicenseMiddleware:
    """授权验证中间件"""
    
    def __init__(self):
        self.license_manager = get_license_manager()
        self.is_licensed = False
        self.heartbeat_thread = None
        self.heartbeat_interval = 1800  # 30分钟
        
    def check_license(self):
        """检查授权状态"""
        print("=" * 70)
        print(" " * 25 + "授权验证")
        print("=" * 70)
        
        # 检查是否已授权
        if self.license_manager.is_licensed():
            self.is_licensed = True
            license_info = self.license_manager.get_license_info()
            
            print(f"\n[OK] License verified")
            print(f"  License Key: {license_info.get('license_key')}")
            print(f"  Device: {license_info.get('device_name')}")
            print(f"  Activated: {license_info.get('activated_at')}")
            print(f"  Last Validated: {license_info.get('last_validated')}")
            
            # 启动心跳线程
            self.start_heartbeat()
            return True
        else:
            self.is_licensed = False
            print(f"\n[ERROR] Not licensed")
            print(f"\nPlease activate license to use Voice Changer")
            
            # 提示用户输入授权码
            return self.activate_license()
    
    def activate_license(self):
        """激活授权码"""
        print("\n" + "-" * 70)
        
        license_key = input("请输入授权码: ").strip()
        
        if not license_key:
            print("[ERROR] License key cannot be empty")
            return False
        
        print(f"\nActivating...")
        success, message = self.license_manager.activate(license_key)
        
        if success:
            print(f"[OK] {message}")
            self.is_licensed = True
            
            # 启动心跳线程
            self.start_heartbeat()
            return True
        else:
            print(f"[ERROR] {message}")
            return False
    
    def start_heartbeat(self):
        """启动心跳验证线程"""
        if self.heartbeat_thread and self.heartbeat_thread.is_alive():
            return
        
        def heartbeat_worker():
            while self.is_licensed:
                time.sleep(self.heartbeat_interval)
                
                # 执行心跳验证
                success, message = self.license_manager.validate()
                
                if success:
                    print(f"\n[Heartbeat] License validated - {time.strftime('%Y-%m-%d %H:%M:%S')}")
                else:
                    print(f"\n[Heartbeat] License validation failed: {message}")
                    self.is_licensed = False
                    print("\nProgram will exit in 5 seconds...")
                    time.sleep(5)
                    os._exit(1)
        
        self.heartbeat_thread = threading.Thread(target=heartbeat_worker, daemon=True)
        self.heartbeat_thread.start()
        print(f"\n[OK] Heartbeat started (interval: {self.heartbeat_interval // 60} minutes)")
    
    def deactivate(self):
        """解绑授权"""
        if not self.is_licensed:
            print("Not currently licensed")
            return False
        
        success, message = self.license_manager.deactivate()
        
        if success:
            print(f"[OK] {message}")
            self.is_licensed = False
            return True
        else:
            print(f"[ERROR] {message}")
            return False


# ============= 集成到 MMVCServerSIO.py =============

"""
在 MMVCServerSIO.py 中添加以下代码：

1. 导入授权中间件：
   from voice_changer_license_integration import LicenseMiddleware

2. 在main函数开始处添加授权检查：
   def main():
       # 创建授权中间件
       license_middleware = LicenseMiddleware()
       
       # 检查授权状态
       if not license_middleware.check_license():
           print("\n授权失败，程序退出")
           return
       
       # 原有的服务器启动代码...
       print("\\n" + "=" * 70)
       print(" " * 20 + "Voice Changer Server")
       print("=" * 70)
       
       # ... 其他代码 ...

3. 添加授权检查装饰器（可选）：
   def require_license(func):
       '''授权检查装饰器'''
       def wrapper(*args, **kwargs):
           if not license_middleware.is_licensed:
               raise Exception("未授权访问")
           return func(*args, **kwargs)
       return wrapper

4. 在关键功能上添加授权检查：
   @require_license
   async def convert_voice(...):
       # 语音转换逻辑
       pass
"""


# ============= 测试代码 =============

if __name__ == '__main__':
    print("Voice Changer 授权集成测试\n")
    
    middleware = LicenseMiddleware()
    
    # 方式1：自动检查授权
    if middleware.check_license():
        print("\n授权验证通过，服务器可以启动")
        
        # 模拟服务器运行
        try:
            print("\n服务器运行中... (按Ctrl+C停止)")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n正在停止服务器...")
    else:
        print("\n授权验证失败")
    
    print("\n程序结束")

