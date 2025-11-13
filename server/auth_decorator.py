"""
授权验证装饰器
用于在运行时验证授权状态
"""
import os
import functools
from typing import Callable


def require_authorization(func: Callable) -> Callable:
    """
    授权验证装饰器
    用于保护需要授权的函数/方法
    
    使用示例:
        @require_authorization
        def protected_function():
            pass
    
    Args:
        func: 要保护的函数
    
    Returns:
        装饰后的函数
    
    Raises:
        Exception: 未授权访问时抛出异常
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # 检查全局授权标志
        authorized = os.environ.get('VC_AUTHORIZED', '0')
        
        if authorized != '1':
            raise Exception(
                "Unauthorized access: Voice Changer license not activated. "
                "Please activate your license to use this feature."
            )
        
        # 检查是否应该停止（授权过期）
        should_stop = os.environ.get('VC_SHOULD_STOP', '0')
        
        if should_stop == '1':
            raise Exception(
                "Service stopped: License has expired. "
                "Please activate a new license to continue."
            )
        
        # 授权通过，执行原函数
        return func(*args, **kwargs)
    
    return wrapper


def check_authorization() -> bool:
    """
    检查当前授权状态（不抛出异常）
    
    Returns:
        是否已授权
    """
    authorized = os.environ.get('VC_AUTHORIZED', '0')
    should_stop = os.environ.get('VC_SHOULD_STOP', '0')
    
    return authorized == '1' and should_stop != '1'


def set_authorization(authorized: bool):
    """
    设置授权状态
    
    Args:
        authorized: 是否授权
    """
    os.environ['VC_AUTHORIZED'] = '1' if authorized else '0'


def set_should_stop(should_stop: bool):
    """
    设置服务停止标志
    
    Args:
        should_stop: 是否应该停止
    """
    os.environ['VC_SHOULD_STOP'] = '1' if should_stop else '0'


def clear_authorization():
    """清除授权状态"""
    os.environ['VC_AUTHORIZED'] = '0'
    os.environ['VC_SHOULD_STOP'] = '0'


# 用于类方法的装饰器
class AuthorizationRequired:
    """
    类级别的授权装饰器
    
    使用示例:
        @AuthorizationRequired()
        class MyClass:
            def method1(self):
                pass  # 自动受保护
    """
    
    def __init__(self):
        pass
    
    def __call__(self, cls):
        """装饰类，为所有公共方法添加授权检查"""
        for attr_name in dir(cls):
            # 跳过私有方法和特殊方法
            if attr_name.startswith('_'):
                continue
            
            attr = getattr(cls, attr_name)
            
            # 只装饰方法
            if callable(attr):
                setattr(cls, attr_name, require_authorization(attr))
        
        return cls


if __name__ == '__main__':
    # 测试装饰器
    print("=" * 60)
    print("Authorization Decorator Test")
    print("=" * 60)
    
    @require_authorization
    def protected_function():
        return "Success: Function executed"
    
    # 测试1：未授权
    print("\n1. Testing without authorization:")
    try:
        result = protected_function()
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Exception: {e}")
    
    # 测试2：已授权
    print("\n2. Testing with authorization:")
    set_authorization(True)
    try:
        result = protected_function()
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Exception: {e}")
    
    # 测试3：授权但应该停止
    print("\n3. Testing with authorization but should stop:")
    set_should_stop(True)
    try:
        result = protected_function()
        print(f"   Result: {result}")
    except Exception as e:
        print(f"   Exception: {e}")
    
    # 测试4：检查授权状态
    print("\n4. Testing authorization status check:")
    clear_authorization()
    print(f"   Unauthorized: {check_authorization()}")
    
    set_authorization(True)
    print(f"   Authorized: {check_authorization()}")
    
    set_should_stop(True)
    print(f"   Should stop: {check_authorization()}")
    
    # 测试5：类装饰器
    print("\n5. Testing class decorator:")
    
    @AuthorizationRequired()
    class ProtectedClass:
        def public_method(self):
            return "Public method executed"
        
        def _private_method(self):
            return "Private method executed"
    
    clear_authorization()
    obj = ProtectedClass()
    
    try:
        result = obj.public_method()
        print(f"   Public method (unauthorized): {result}")
    except Exception as e:
        print(f"   Public method (unauthorized): Exception - {type(e).__name__}")
    
    # 私有方法不受保护
    result = obj._private_method()
    print(f"   Private method: {result}")
    
    # 授权后可以访问
    set_authorization(True)
    set_should_stop(False)
    result = obj.public_method()
    print(f"   Public method (authorized): {result}")
    
    print("\n" + "=" * 60)

