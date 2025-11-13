"""
授权服务器启动脚本
"""
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_config import init_database
from crypto_utils import RSACrypto
from license_api import app, config
from expiry_checker import get_expiry_checker
import uvicorn


def main():
    """主函数"""
    print("=" * 70)
    print(" " * 20 + "Voice Changer Authorization Server v2.0")
    print("=" * 70)
    
    # 1. 初始化数据库
    print("\n[1/4] Initializing database...")
    try:
        init_database()
    except Exception as e:
        print(f"Warning: Database initialization failed - {e}")
        print("If database already exists, you can ignore this warning")
    
    # 2. 初始化RSA密钥
    print("\n[2/4] Initializing RSA keys...")
    try:
        rsa_crypto = RSACrypto()
        print("[OK] RSA key initialization complete")
    except Exception as e:
        print(f"[ERROR] RSA key initialization failed: {e}")
        return
    
    # 3. 启动过期检查器
    print("\n[3/4] Starting license expiry checker...")
    try:
        expiry_checker = get_expiry_checker(check_interval=60)  # 每60秒检查一次
        expiry_checker.start_checker()
        print("[OK] Expiry checker started")
    except Exception as e:
        print(f"[WARNING] Expiry checker failed to start: {e}")
        print("Server will continue without expiry checking")
    
    # 4. 启动API服务器
    print("\n[4/4] Starting authorization API server...")
    print("=" * 70)
    
    host = config['license_server']['host']
    port = config['license_server']['port']
    
    print(f"\nServer Information:")
    print(f"  - Server URL: http://{host}:{port}")
    print(f"  - API Docs: http://{host}:{port}/docs")
    print(f"  - Auth Page: http://{host}:{port}/auth")
    print(f"\nFeatures:")
    print(f"  - One license per machine (permanent binding)")
    print(f"  - Expiry management (minute precision)")
    print(f"  - Automatic expiry checking (60s interval)")
    print(f"\nPress Ctrl+C to stop the server")
    print("=" * 70)
    print()
    
    try:
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\nServer stopped")
        if 'expiry_checker' in locals():
            expiry_checker.stop_checker()
    except Exception as e:
        print(f"\nServer startup failed: {e}")


if __name__ == '__main__':
    main()

