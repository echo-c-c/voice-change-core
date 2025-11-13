"""
管理后台启动脚本
"""
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from admin_api import app, config


def main():
    """主函数"""
    print("=" * 70)
    print(" " * 20 + "Voice Changer 管理后台")
    print("=" * 70)
    
    host = config['admin_server']['host']
    port = config['admin_server']['port']
    
    print(f"\n服务器信息:")
    print(f"  - 访问地址: http://{host}:{port}")
    print(f"  - 默认账号: admin")
    print(f"  - 默认密码: admin123")
    print(f"\n按 Ctrl+C 停止服务器")
    print("=" * 70)
    print()
    
    try:
        app.run(
            host=host,
            port=port,
            debug=False
        )
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"\n服务器启动失败: {e}")


if __name__ == '__main__':
    main()

