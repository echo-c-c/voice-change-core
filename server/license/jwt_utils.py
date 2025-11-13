"""
JWT Token工具模块
用于生成、验证和刷新JWT Token
"""
import jwt
import datetime
import json
import os
from typing import Optional, Dict, Any

# 加载配置
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

JWT_CONFIG = config.get('jwt', {})
JWT_SECRET_KEY = JWT_CONFIG.get('secret_key', 'your-secret-key-change-in-production')
JWT_ALGORITHM = JWT_CONFIG.get('algorithm', 'HS256')
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = JWT_CONFIG.get('access_token_expire_minutes', 60 * 24)  # 24小时
JWT_REFRESH_TOKEN_EXPIRE_DAYS = JWT_CONFIG.get('refresh_token_expire_days', 30)  # 30天


class JWTUtils:
    """JWT工具类"""
    
    @staticmethod
    def generate_access_token(user_id: int, username: str, additional_data: Optional[Dict[str, Any]] = None) -> str:
        """
        生成访问令牌
        
        Args:
            user_id: 用户ID
            username: 用户名
            additional_data: 额外数据
        
        Returns:
            JWT token字符串
        """
        now = datetime.datetime.utcnow()
        expire = now + datetime.timedelta(minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
        
        payload = {
            'user_id': user_id,
            'username': username,
            'type': 'access',
            'iat': now,
            'exp': expire
        }
        
        if additional_data:
            payload.update(additional_data)
        
        token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return token
    
    @staticmethod
    def generate_refresh_token(user_id: int, username: str) -> str:
        """
        生成刷新令牌
        
        Args:
            user_id: 用户ID
            username: 用户名
        
        Returns:
            JWT refresh token字符串
        """
        now = datetime.datetime.utcnow()
        expire = now + datetime.timedelta(days=JWT_REFRESH_TOKEN_EXPIRE_DAYS)
        
        payload = {
            'user_id': user_id,
            'username': username,
            'type': 'refresh',
            'iat': now,
            'exp': expire
        }
        
        token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return token
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """
        验证Token
        
        Args:
            token: JWT token字符串
        
        Returns:
            解码后的payload，验证失败返回None
        """
        try:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            print("Token已过期")
            return None
        except jwt.InvalidTokenError as e:
            print(f"Token无效: {e}")
            return None
    
    @staticmethod
    def verify_access_token(token: str) -> Optional[Dict[str, Any]]:
        """
        验证访问令牌
        
        Args:
            token: JWT access token
        
        Returns:
            payload或None
        """
        payload = JWTUtils.verify_token(token)
        if payload and payload.get('type') == 'access':
            return payload
        return None
    
    @staticmethod
    def verify_refresh_token(token: str) -> Optional[Dict[str, Any]]:
        """
        验证刷新令牌
        
        Args:
            token: JWT refresh token
        
        Returns:
            payload或None
        """
        payload = JWTUtils.verify_token(token)
        if payload and payload.get('type') == 'refresh':
            return payload
        return None
    
    @staticmethod
    def refresh_access_token(refresh_token: str) -> Optional[str]:
        """
        使用刷新令牌生成新的访问令牌
        
        Args:
            refresh_token: 刷新令牌
        
        Returns:
            新的访问令牌或None
        """
        payload = JWTUtils.verify_refresh_token(refresh_token)
        if not payload:
            return None
        
        user_id = payload.get('user_id')
        username = payload.get('username')
        
        if not user_id or not username:
            return None
        
        return JWTUtils.generate_access_token(user_id, username)


# 便捷函数
def create_tokens(user_id: int, username: str) -> Dict[str, str]:
    """
    创建访问令牌和刷新令牌
    
    Args:
        user_id: 用户ID
        username: 用户名
    
    Returns:
        包含access_token和refresh_token的字典
    """
    access_token = JWTUtils.generate_access_token(user_id, username)
    refresh_token = JWTUtils.generate_refresh_token(user_id, username)
    
    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'Bearer',
        'expires_in': JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60  # 秒
    }
