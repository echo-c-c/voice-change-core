"""
用户管理模块
处理用户注册、登录、授权码绑定等功能
"""
from datetime import datetime
from typing import Optional, Dict, Tuple, List
import hashlib
import re

from .db_config import execute_query, execute_insert, execute_update
from .jwt_utils import create_tokens, JWTUtils


class UserManager:
    """用户管理器"""
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """
        密码哈希（使用SHA-256，生产环境建议使用bcrypt）
        
        Args:
            password: 明文密码
        
        Returns:
            密码哈希
        """
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    @staticmethod
    def _verify_password(password: str, password_hash: str) -> bool:
        """
        验证密码
        
        Args:
            password: 明文密码
            password_hash: 密码哈希
        
        Returns:
            是否匹配
        """
        return UserManager._hash_password(password) == password_hash
    
    @staticmethod
    def _validate_username(username: str) -> Tuple[bool, str]:
        """
        验证用户名格式
        
        Args:
            username: 用户名
        
        Returns:
            (是否有效, 错误信息)
        """
        if not username or len(username) < 3:
            return False, "用户名至少3个字符"
        if len(username) > 50:
            return False, "用户名最多50个字符"
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "用户名只能包含字母、数字和下划线"
        return True, ""
    
    @staticmethod
    def _validate_password(password: str) -> Tuple[bool, str]:
        """
        验证密码格式
        
        Args:
            password: 密码
        
        Returns:
            (是否有效, 错误信息)
        """
        if not password or len(password) < 6:
            return False, "密码至少6个字符"
        if len(password) > 100:
            return False, "密码最多100个字符"
        return True, ""
    
    @staticmethod
    def _validate_email(email: Optional[str]) -> Tuple[bool, str]:
        """
        验证邮箱格式
        
        Args:
            email: 邮箱
        
        Returns:
            (是否有效, 错误信息)
        """
        if not email:
            return True, ""  # 邮箱可选
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return False, "邮箱格式不正确"
        return True, ""
    
    def register(
        self, 
        username: str, 
        password: str, 
        email: Optional[str] = None,
        nickname: Optional[str] = None
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        用户注册
        
        Args:
            username: 用户名
            password: 密码
            email: 邮箱（可选）
            nickname: 昵称（可选）
        
        Returns:
            (成功标志, 消息, 用户信息字典)
        """
        try:
            # 验证输入
            valid, msg = self._validate_username(username)
            if not valid:
                return False, msg, None
            
            valid, msg = self._validate_password(password)
            if not valid:
                return False, msg, None
            
            valid, msg = self._validate_email(email)
            if not valid:
                return False, msg, None
            
            # 检查用户名是否已存在
            existing_user = execute_query(
                "SELECT id FROM users WHERE username = %s",
                (username,),
                fetch_one=True
            )
            
            if existing_user:
                return False, "用户名已存在", None
            
            # 检查邮箱是否已被使用
            if email:
                existing_email = execute_query(
                    "SELECT id FROM users WHERE email = %s",
                    (email,),
                    fetch_one=True
                )
                if existing_email:
                    return False, "邮箱已被使用", None
            
            # 创建用户
            password_hash = self._hash_password(password)
            user_id = execute_insert(
                """INSERT INTO users (username, password_hash, email, nickname) 
                VALUES (%s, %s, %s, %s)""",
                (username, password_hash, email, nickname or username)
            )
            
            # 返回用户信息
            user_info = {
                'id': user_id,
                'username': username,
                'email': email,
                'nickname': nickname or username,
                'created_at': datetime.now().isoformat()
            }
            
            return True, "注册成功", user_info
            
        except Exception as e:
            print(f"注册失败: {e}")
            return False, f"系统错误: {str(e)}", None
    
    def login(
        self, 
        username: str, 
        password: str
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        用户登录
        
        Args:
            username: 用户名
            password: 密码
        
        Returns:
            (成功标志, 消息, 认证信息字典包含tokens和user_info)
        """
        try:
            # 查询用户
            user = execute_query(
                """SELECT id, username, password_hash, email, nickname, 
                is_active, created_at, last_login 
                FROM users WHERE username = %s""",
                (username,),
                fetch_one=True
            )
            
            if not user:
                return False, "用户名或密码错误", None
            
            # 检查用户是否被禁用
            if not user['is_active']:
                return False, "账号已被禁用，请联系管理员", None
            
            # 验证密码
            if not self._verify_password(password, user['password_hash']):
                return False, "用户名或密码错误", None
            
            # 更新最后登录时间
            execute_update(
                "UPDATE users SET last_login = NOW() WHERE id = %s",
                (user['id'],)
            )
            
            # 生成JWT tokens
            tokens = create_tokens(user['id'], user['username'])
            
            # 准备用户信息
            user_info = {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'nickname': user['nickname'],
                'created_at': user['created_at'].isoformat() if user['created_at'] else None,
                'last_login': datetime.now().isoformat()
            }
            
            # 返回认证信息
            auth_info = {
                **tokens,
                'user': user_info
            }
            
            return True, "登录成功", auth_info
            
        except Exception as e:
            print(f"登录失败: {e}")
            return False, f"系统错误: {str(e)}", None
    
    def get_user_info(self, user_id: int) -> Optional[Dict]:
        """
        获取用户信息
        
        Args:
            user_id: 用户ID
        
        Returns:
            用户信息字典
        """
        try:
            user = execute_query(
                """SELECT id, username, email, nickname, avatar_url, 
                created_at, last_login, is_active 
                FROM users WHERE id = %s""",
                (user_id,),
                fetch_one=True
            )
            
            if not user:
                return None
            
            user_info = {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'nickname': user['nickname'],
                'avatar_url': user['avatar_url'],
                'created_at': user['created_at'].isoformat() if user['created_at'] else None,
                'last_login': user['last_login'].isoformat() if user['last_login'] else None,
                'is_active': user['is_active']
            }
            
            return user_info
            
        except Exception as e:
            print(f"获取用户信息失败: {e}")
            return None
