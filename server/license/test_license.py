"""
授权系统测试脚本
"""
import requests
import json
from machine_fingerprint import generate_machine_id, get_device_info


# 服务器地址
BASE_URL = "http://localhost:8000"


def test_health():
    """测试健康检查"""
    print("\n1. 健康检查")
    print("-" * 60)
    
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")


def test_activate(license_key, machine_id, device_name):
    """测试激活授权"""
    print("\n2. 激活授权")
    print("-" * 60)
    print(f"授权码: {license_key}")
    print(f"机器ID: {machine_id}")
    
    response = requests.post(
        f"{BASE_URL}/api/v1/license/activate",
        json={
            'license_key': license_key,
            'machine_id': machine_id,
            'device_name': device_name
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    return result.get('success', False)


def test_validate(license_key, machine_id):
    """测试验证授权"""
    print("\n3. 验证授权")
    print("-" * 60)
    
    response = requests.post(
        f"{BASE_URL}/api/v1/license/validate",
        json={
            'license_key': license_key,
            'machine_id': machine_id
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")


def test_offline_token(license_key, machine_id):
    """测试获取离线token"""
    print("\n4. 获取离线token")
    print("-" * 60)
    
    response = requests.post(
        f"{BASE_URL}/api/v1/license/offline-token",
        json={
            'license_key': license_key,
            'machine_id': machine_id,
            'days': 30
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    
    if result.get('success'):
        token = result.get('token')
        print(f"Token: {token[:50]}...")
        
        # 测试验证离线token
        print("\n5. 验证离线token")
        print("-" * 60)
        
        response = requests.post(
            f"{BASE_URL}/api/v1/license/offline-validate",
            json={
                'token': token,
                'machine_id': machine_id
            }
        )
        
        print(f"状态码: {response.status_code}")
        result = response.json()
        print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
    else:
        print(f"获取失败: {result}")


def test_status(license_key, machine_id):
    """测试查询状态"""
    print("\n6. 查询授权状态")
    print("-" * 60)
    
    response = requests.get(
        f"{BASE_URL}/api/v1/license/status",
        params={
            'license_key': license_key,
            'machine_id': machine_id
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")


def test_deactivate(license_key, machine_id):
    """测试解绑"""
    print("\n7. 解绑设备")
    print("-" * 60)
    
    response = requests.post(
        f"{BASE_URL}/api/v1/license/deactivate",
        json={
            'license_key': license_key,
            'machine_id': machine_id
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, indent=2, ensure_ascii=False)}")


def main():
    """主函数"""
    print("=" * 60)
    print("Voice Changer 授权系统测试")
    print("=" * 60)
    
    # 获取设备信息
    device_info = get_device_info()
    machine_id = device_info['machine_id']
    device_name = device_info['device_name']
    
    print(f"\n设备信息:")
    print(f"  机器ID: {machine_id}")
    print(f"  设备名称: {device_name}")
    
    # 使用测试授权码
    test_license_key = "TEST-AAAA-BBBB-CCCC-DDDD"
    
    try:
        # 1. 健康检查
        test_health()
        
        # 2. 激活授权
        success = test_activate(test_license_key, machine_id, device_name)
        
        if success:
            # 3. 验证授权
            test_validate(test_license_key, machine_id)
            
            # 4. 获取离线token
            test_offline_token(test_license_key, machine_id)
            
            # 5. 查询状态
            test_status(test_license_key, machine_id)
            
            # 6. 解绑（可选）
            # test_deactivate(test_license_key, machine_id)
        
        print("\n" + "=" * 60)
        print("测试完成")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到授权服务器")
        print("请确保授权服务器正在运行: python start_license_server.py")
    except Exception as e:
        print(f"\n测试失败: {e}")


if __name__ == '__main__':
    main()

