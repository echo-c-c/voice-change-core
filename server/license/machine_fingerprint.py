"""
机器指纹生成模块
基于硬件信息生成唯一的机器标识
"""
import hashlib
import platform
import uuid
import subprocess
import os


def get_cpu_id() -> str:
    """获取CPU序列号"""
    try:
        if platform.system() == "Windows":
            # 使用WMIC获取CPU ID
            output = subprocess.check_output(
                "wmic cpu get ProcessorId",
                shell=True,
                stderr=subprocess.DEVNULL
            ).decode('utf-8', errors='ignore')
            
            lines = output.strip().split('\n')
            if len(lines) >= 2:
                cpu_id = lines[1].strip()
                return cpu_id
        elif platform.system() == "Linux":
            # Linux系统从/proc/cpuinfo读取
            with open('/proc/cpuinfo', 'r') as f:
                for line in f:
                    if 'Serial' in line:
                        return line.split(':')[1].strip()
        elif platform.system() == "Darwin":  # macOS
            output = subprocess.check_output(
                "sysctl -n machdep.cpu.brand_string",
                shell=True
            ).decode('utf-8', errors='ignore').strip()
            return output
    except:
        pass
    
    # 如果无法获取，使用处理器名称
    return platform.processor()


def get_motherboard_id() -> str:
    """获取主板序列号"""
    try:
        if platform.system() == "Windows":
            # 使用WMIC获取主板序列号
            output = subprocess.check_output(
                "wmic baseboard get SerialNumber",
                shell=True,
                stderr=subprocess.DEVNULL
            ).decode('utf-8', errors='ignore')
            
            lines = output.strip().split('\n')
            if len(lines) >= 2:
                board_id = lines[1].strip()
                if board_id and board_id != "To be filled by O.E.M.":
                    return board_id
            
            # 备用：获取主板UUID
            output = subprocess.check_output(
                "wmic csproduct get UUID",
                shell=True,
                stderr=subprocess.DEVNULL
            ).decode('utf-8', errors='ignore')
            
            lines = output.strip().split('\n')
            if len(lines) >= 2:
                return lines[1].strip()
                
        elif platform.system() == "Linux":
            # Linux从DMI读取
            try:
                with open('/sys/class/dmi/id/product_uuid', 'r') as f:
                    return f.read().strip()
            except:
                pass
    except:
        pass
    
    # 如果无法获取，使用机器名称
    return platform.node()


def get_mac_address() -> str:
    """获取MAC地址"""
    try:
        # 获取第一个网络接口的MAC地址
        mac = uuid.getnode()
        mac_str = ':'.join(('%012X' % mac)[i:i+2] for i in range(0, 12, 2))
        return mac_str
    except:
        return "00:00:00:00:00:00"


def get_disk_serial() -> str:
    """获取硬盘序列号"""
    try:
        if platform.system() == "Windows":
            # 获取C盘序列号
            output = subprocess.check_output(
                "wmic diskdrive get SerialNumber",
                shell=True,
                stderr=subprocess.DEVNULL
            ).decode('utf-8', errors='ignore')
            
            lines = output.strip().split('\n')
            if len(lines) >= 2:
                disk_serial = lines[1].strip()
                if disk_serial:
                    return disk_serial
    except:
        pass
    
    return ""


def generate_machine_id() -> str:
    """
    生成唯一的机器标识
    
    算法：
    1. 收集多个硬件信息
    2. 组合后进行SHA-256哈希
    3. 返回64位十六进制字符串
    
    Returns:
        64位机器唯一标识
    """
    # 收集硬件信息
    cpu_id = get_cpu_id()
    board_id = get_motherboard_id()
    mac_addr = get_mac_address()
    disk_serial = get_disk_serial()
    
    # 组合信息（添加盐值增加安全性）
    salt = "VoiceChanger2025"
    combined = f"{cpu_id}|{board_id}|{mac_addr}|{disk_serial}|{salt}"
    
    # SHA-256哈希
    machine_hash = hashlib.sha256(combined.encode('utf-8')).hexdigest()
    
    return machine_hash


def get_device_info() -> dict:
    """
    获取设备详细信息
    
    Returns:
        包含设备信息的字典
    """
    return {
        'machine_id': generate_machine_id(),
        'device_name': platform.node(),
        'system': platform.system(),
        'system_version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'cpu_id': get_cpu_id(),
        'mac_address': get_mac_address()
    }


def verify_machine_id(stored_machine_id: str) -> bool:
    """
    验证机器ID是否匹配
    
    Args:
        stored_machine_id: 存储的机器ID
    
    Returns:
        是否匹配
    """
    current_machine_id = generate_machine_id()
    return current_machine_id == stored_machine_id


if __name__ == '__main__':
    # 测试机器指纹生成
    print("=" * 60)
    print("机器指纹信息")
    print("=" * 60)
    
    device_info = get_device_info()
    for key, value in device_info.items():
        print(f"{key:20s}: {value}")
    
    print("=" * 60)
    print(f"机器唯一ID: {generate_machine_id()}")
    print("=" * 60)

