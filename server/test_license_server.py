#!/usr/bin/env python3
"""
Voice Changer 授权服务器测试脚本
用于诊断授权服务器和数据库连接问题
"""
import requests
import json
import sys
import os
import time
from datetime import datetime

# 配置
LICENSE_SERVER_URL = "http://42.194.185.115:8000"
ADMIN_SERVER_URL = "http://42.194.185.115:8001"
TIMEOUT = 10

# 颜色输出（Windows PowerShell也支持）
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """打印标题"""
    print(f"\n{'=' * 70}")
    print(f"{text:^70}")
    print(f"{'=' * 70}\n")

def print_success(text):
    """打印成功信息"""
    print(f"[OK] {text}")

def print_error(text):
    """打印错误信息"""
    print(f"[ERROR] {text}")

def print_warning(text):
    """打印警告信息"""
    print(f"[WARNING] {text}")

def print_info(text):
    """打印信息"""
    print(f"[INFO] {text}")

def test_endpoint(url, method="GET", data=None, headers=None, timeout=TIMEOUT, description=""):
    """
    测试API端点
    
    Args:
        url: API地址
        method: HTTP方法
        data: 请求数据
        headers: 请求头
        timeout: 超时时间
        description: 描述信息
    
    Returns:
        响应对象或None
    """
    print(f"\n测试: {description}")
    print(f"  URL: {url}")
    print(f"  方法: {method}")
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=timeout, headers=headers)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=timeout, headers=headers)
        else:
            print_error(f"不支持的方法: {method}")
            return None
        
        print(f"  状态码: {response.status_code}")
        
        # 尝试解析JSON响应
        try:
            response_json = response.json()
            print(f"  响应: {json.dumps(response_json, indent=4, ensure_ascii=False)}")
            
            if response.status_code == 200:
                print_success("请求成功")
            elif response.status_code == 400:
                print_warning("请求失败（400 Bad Request）")
                if isinstance(response_json, dict):
                    detail = response_json.get('detail', {})
                    if isinstance(detail, dict):
                        msg = detail.get('message', '未知错误')
                        code = detail.get('code', '')
                        print_error(f"错误信息: {msg}")
                        if code:
                            print_error(f"错误代码: {code}")
            elif response.status_code == 500:
                print_error("服务器内部错误（500）")
                if isinstance(response_json, dict):
                    detail = response_json.get('detail', {})
                    if isinstance(detail, dict):
                        msg = detail.get('message', '未知错误')
                        print_error(f"错误信息: {msg}")
            else:
                print_warning(f"非预期状态码: {response.status_code}")
            
            return response
            
        except json.JSONDecodeError:
            print(f"  响应文本: {response.text[:500]}...")
            return response
            
    except requests.exceptions.ConnectionError as e:
        print_error(f"连接错误: 无法连接到服务器")
        print(f"  详细信息: {str(e)}")
        print_info("请检查:")
        print_info("  1. 服务器是否正在运行")
        print_info("  2. 网络连接是否正常")
        print_info("  3. 防火墙是否阻止连接")
        return None
        
    except requests.exceptions.Timeout:
        print_error(f"请求超时（超过{timeout}秒）")
        print_info("可能原因:")
        print_info("  1. 服务器响应慢")
        print_info("  2. 网络延迟高")
        print_info("  3. 数据库查询超时")
        return None
        
    except Exception as e:
        print_error(f"发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_license_server_health():
    """测试授权服务器健康状态"""
    print_header("1. 测试授权服务器健康状态")
    
    response = test_endpoint(
        f"{LICENSE_SERVER_URL}/api/v1/health",
        method="GET",
        description="授权服务器健康检查"
    )
    
    if response and response.status_code == 200:
        print_success("授权服务器运行正常")
        return True
    else:
        print_error("授权服务器健康检查失败")
        return False

def test_machine_info():
    """测试机器信息API"""
    print_header("2. 测试机器信息API")
    
    response = test_endpoint(
        f"{LICENSE_SERVER_URL}/api/v1/license/machine-info",
        method="GET",
        description="获取机器信息"
    )
    
    if response and response.status_code == 200:
        data = response.json()
        machine_id = data.get('machine_id', 'N/A')
        licenses_count = len(data.get('licenses', []))
        print_success(f"成功获取机器信息")
        print_info(f"机器ID: {machine_id}")
        print_info(f"已绑定授权数: {licenses_count}")
        return machine_id, True
    else:
        print_error("获取机器信息失败")
        return None, False

def test_machine_status():
    """测试机器状态API"""
    print_header("3. 测试机器状态API")
    
    response = test_endpoint(
        f"{LICENSE_SERVER_URL}/api/v1/license/machine-status",
        method="GET",
        description="获取机器授权状态"
    )
    
    if response and response.status_code == 200:
        data = response.json()
        has_valid = data.get('has_valid_license', False)
        licenses = data.get('licenses', [])
        print_success("成功获取机器状态")
        print_info(f"是否有有效授权: {has_valid}")
        print_info(f"授权数量: {len(licenses)}")
        
        if licenses:
            print("\n授权详情:")
            for lic in licenses:
                print(f"  - 授权码: {lic.get('license_key', 'N/A')}")
                print(f"    类型: {lic.get('product_type', 'N/A')}")
                expires = lic.get('expires_at')
                if expires:
                    print(f"    过期时间: {expires}")
                else:
                    print(f"    过期时间: 永久")
        return True
    else:
        print_error("获取机器状态失败")
        return False

def test_activate_license(license_key, machine_id=None):
    """测试激活授权码"""
    print_header("4. 测试激活授权码")
    
    if not machine_id:
        # 先获取机器ID
        response = test_endpoint(
            f"{LICENSE_SERVER_URL}/api/v1/license/machine-info",
            method="GET"
        )
        if response and response.status_code == 200:
            machine_id = response.json().get('machine_id')
        else:
            print_error("无法获取机器ID")
            return False
    
    activation_data = {
        "license_key": license_key,
        "machine_id": machine_id,
        "device_name": f"Test Device - {datetime.now().strftime('%Y%m%d_%H%M%S')}"
    }
    
    print_info(f"使用授权码: {license_key}")
    print_info(f"机器ID: {machine_id}")
    
    response = test_endpoint(
        f"{LICENSE_SERVER_URL}/api/v1/license/activate",
        method="POST",
        data=activation_data,
        description="激活授权码"
    )
    
    if response:
        if response.status_code == 200:
            print_success("授权激活成功")
            return True
        elif response.status_code == 400:
            print_error("授权激活失败（400 Bad Request）")
            try:
                detail = response.json().get('detail', {})
                if isinstance(detail, dict):
                    msg = detail.get('message', '未知错误')
                    print_error(f"错误原因: {msg}")
            except:
                pass
            return False
        elif response.status_code == 500:
            print_error("授权激活失败（500 服务器错误）")
            print_warning("这通常表示数据库连接问题")
            return False
    else:
        print_error("授权激活请求失败")
        return False

def test_admin_server():
    """测试管理后台"""
    print_header("5. 测试管理后台")
    
    response = test_endpoint(
        f"{ADMIN_SERVER_URL}/health",
        method="GET",
        description="管理后台健康检查"
    )
    
    if response and response.status_code == 200:
        print_success("管理后台运行正常")
        return True
    else:
        print_error("管理后台健康检查失败")
        return False

def test_database_connection():
    """测试数据库连接（通过API间接测试）"""
    print_header("6. 测试数据库连接（间接测试）")
    
    print_info("通过查询授权信息来测试数据库连接...")
    
    response = test_endpoint(
        f"{LICENSE_SERVER_URL}/api/v1/license/machine-status",
        method="GET",
        description="数据库连接测试（通过查询API）"
    )
    
    if response:
        if response.status_code == 200:
            print_success("数据库连接正常（API可以正常查询）")
            return True
        elif response.status_code == 500:
            print_error("数据库连接失败（API返回500错误）")
            try:
                detail = response.json().get('detail', {})
                if isinstance(detail, dict):
                    msg = detail.get('message', '')
                    if '数据库连接' in msg or 'MySQL' in msg or 'timed out' in msg:
                        print_error("确认数据库连接问题")
                        print_info("\n请检查:")
                        print_info("  1. MySQL服务器是否允许远程连接（bind-address）")
                        print_info("  2. 防火墙是否开放3306端口")
                        print_info("  3. 数据库用户权限是否正确")
                        print_info("  4. 授权服务器的.env文件配置")
            except:
                pass
            return False
    else:
        print_error("无法测试数据库连接")
        return False

def main():
    """主函数"""
    print_header("Voice Changer 授权服务器诊断测试")
    print_info(f"授权服务器: {LICENSE_SERVER_URL}")
    print_info(f"管理后台: {ADMIN_SERVER_URL}")
    print_info(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # 1. 测试授权服务器健康状态
    results['health'] = test_license_server_health()
    
    # 2. 测试数据库连接
    results['database'] = test_database_connection()
    
    # 3. 测试机器信息API
    machine_id, results['machine_info'] = test_machine_info()
    
    # 4. 测试机器状态API
    results['machine_status'] = test_machine_status()
    
    # 5. 测试管理后台
    results['admin'] = test_admin_server()
    
    # 6. 测试激活授权码（如果提供了授权码）
    if len(sys.argv) > 1:
        license_key = sys.argv[1]
        print_header("7. 测试激活授权码（使用命令行参数）")
        results['activate'] = test_activate_license(license_key, machine_id)
    else:
        print_header("7. 测试激活授权码（跳过）")
        print_info("要测试激活功能，请提供授权码作为命令行参数:")
        print_info("  python test_license_server.py YOUR-LICENSE-KEY")
        results['activate'] = None
    
    # 总结
    print_header("测试结果总结")
    
    print("\n测试项结果:")
    for key, value in results.items():
        if value is True:
            print_success(f"{key}: 通过")
        elif value is False:
            print_error(f"{key}: 失败")
        else:
            print_info(f"{key}: 未测试")
    
    # 诊断建议
    print_header("诊断建议")
    
    if not results.get('health'):
        print_error("授权服务器无法访问")
        print_info("请检查授权服务器是否已启动")
        print_info(f"尝试访问: {LICENSE_SERVER_URL}/api/v1/health")
    
    if not results.get('database'):
        print_error("数据库连接失败")
        print_info("\n请按照以下步骤排查:")
        print_info("1. 检查MySQL服务器配置:")
        print_info("   - bind-address = 0.0.0.0")
        print_info("   - 重启MySQL服务")
        print_info("\n2. 检查防火墙:")
        print_info("   - Ubuntu/Debian: sudo ufw allow 3306/tcp")
        print_info("   - CentOS/RHEL: sudo firewall-cmd --add-port=3306/tcp")
        print_info("\n3. 检查数据库用户权限:")
        print_info("   GRANT ALL ON voice_changer_license.* TO 'vc_admin'@'%';")
        print_info("\n4. 测试数据库连接:")
        print_info("   mysql -h 42.194.185.115 -P 3306 -u vc_admin -p123456")
        print_info("\n5. 查看详细文档:")
        print_info("   - license-server/QUICK_FIX.md")
        print_info("   - license-server/TROUBLESHOOTING.md")
    
    if results.get('database') and not results.get('machine_info'):
        print_warning("数据库连接正常，但机器信息API失败")
        print_info("可能是API内部错误，请查看授权服务器日志")
    
    if results.get('activate') is False:
        print_error("授权激活失败")
        print_info("可能原因:")
        print_info("  1. 授权码不存在或已禁用")
        print_info("  2. 授权码已绑定到其他设备")
        print_info("  3. 授权码已过期")
        print_info("  4. 数据库操作失败")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print_error(f"\n测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

