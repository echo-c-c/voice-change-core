"""
管理员认证模块
"""
from functools import wraps
from flask import session, redirect, url_for, request
import sys
import os

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from license.db_config import execute_query
from license.crypto_utils import hash_password, verify_password


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def authenticate_admin(username: str, password: str) -> bool:
    """
    验证管理员账号
    
    Args:
        username: 用户名
        password: 密码
    
    Returns:
        验证成功返回True，失败返回False
    """
    try:
        admin = execute_query(
            "SELECT * FROM admins WHERE username = %s",
            (username,),
            fetch_one=True
        )
        
        if not admin:
            return False
        
        # 验证密码
        password_hash = hash_password(password)
        if password_hash == admin['password_hash']:
            # 更新最后登录时间
            from license.db_config import execute_update
            execute_update(
                "UPDATE admins SET last_login_at = NOW() WHERE id = %s",
                (admin['id'],)
            )
            return admin['id']
        
        return False
        
    except Exception as e:
        print(f"验证管理员失败: {e}")
        return False


def get_admin_info(admin_id: int) -> dict:
    """获取管理员信息"""
    try:
        admin = execute_query(
            "SELECT id, username, created_at, last_login_at FROM admins WHERE id = %s",
            (admin_id,),
            fetch_one=True
        )
        return admin
    except Exception as e:
        print(f"获取管理员信息失败: {e}")
        return None

