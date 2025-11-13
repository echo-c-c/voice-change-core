"""
加密工具模块
提供RSA、AES加密和JWT token功能
"""
import os
import json
import jwt
from datetime import datetime, timedelta
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet
import base64
import hashlib


# JWT密钥（从配置文件读取）
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

JWT_SECRET = config['admin_server']['secret_key']
RSA_PRIVATE_KEY_PATH = config['paths']['rsa_private_key']
RSA_PUBLIC_KEY_PATH = config['paths']['rsa_public_key']


class RSACrypto:
    """RSA加密工具类"""
    
    def __init__(self):
        self.private_key = None
        self.public_key = None
        self._load_or_generate_keys()
    
    def _load_or_generate_keys(self):
        """加载或生成RSA密钥对"""
        # 确保keys目录存在
        keys_dir = os.path.dirname(RSA_PRIVATE_KEY_PATH)
        os.makedirs(keys_dir, exist_ok=True)
        
        if os.path.exists(RSA_PRIVATE_KEY_PATH) and os.path.exists(RSA_PUBLIC_KEY_PATH):
            # 加载现有密钥
            with open(RSA_PRIVATE_KEY_PATH, 'rb') as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None,
                    backend=default_backend()
                )
            
            with open(RSA_PUBLIC_KEY_PATH, 'rb') as f:
                self.public_key = serialization.load_pem_public_key(
                    f.read(),
                    backend=default_backend()
                )
            print("[OK] RSA keys loaded")
        else:
            # 生成新密钥
            print("生成RSA密钥对...")
            self.private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=config['security']['rsa_key_size'],
                backend=default_backend()
            )
            self.public_key = self.private_key.public_key()
            
            # 保存私钥
            with open(RSA_PRIVATE_KEY_PATH, 'wb') as f:
                f.write(self.private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            # 保存公钥
            with open(RSA_PUBLIC_KEY_PATH, 'wb') as f:
                f.write(self.public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ))
            
            print("[OK] RSA key pair generated and saved")
    
    def sign(self, data: str) -> str:
        """
        使用私钥签名
        
        Args:
            data: 要签名的数据
        
        Returns:
            Base64编码的签名
        """
        signature = self.private_key.sign(
            data.encode('utf-8'),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return base64.b64encode(signature).decode('utf-8')
    
    def verify(self, data: str, signature: str) -> bool:
        """
        使用公钥验证签名
        
        Args:
            data: 原始数据
            signature: Base64编码的签名
        
        Returns:
            验证是否成功
        """
        try:
            self.public_key.verify(
                base64.b64decode(signature),
                data.encode('utf-8'),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except:
            return False


class AESCrypto:
    """AES加密工具类"""
    
    def __init__(self, key: str = None):
        """
        初始化AES加密器
        
        Args:
            key: 加密密钥（如果不提供，使用机器ID生成）
        """
        if key is None:
            # 使用配置的密钥
            key = JWT_SECRET
        
        # 生成32字节密钥
        key_bytes = hashlib.sha256(key.encode('utf-8')).digest()
        self.cipher = Fernet(base64.urlsafe_b64encode(key_bytes))
    
    def encrypt(self, data: str) -> str:
        """
        加密数据
        
        Args:
            data: 要加密的字符串
        
        Returns:
            加密后的Base64字符串
        """
        encrypted = self.cipher.encrypt(data.encode('utf-8'))
        return encrypted.decode('utf-8')
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        解密数据
        
        Args:
            encrypted_data: 加密的Base64字符串
        
        Returns:
            解密后的原始字符串
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_data.encode('utf-8'))
            return decrypted.decode('utf-8')
        except:
            return None


class JWTToken:
    """JWT Token工具类"""
    
    @staticmethod
    def generate_token(payload: dict, expires_days: int = 30) -> str:
        """
        生成JWT token
        
        Args:
            payload: 载荷数据
            expires_days: 有效天数
        
        Returns:
            JWT token字符串
        """
        payload_copy = payload.copy()
        payload_copy['exp'] = datetime.utcnow() + timedelta(days=expires_days)
        payload_copy['iat'] = datetime.utcnow()
        
        token = jwt.encode(payload_copy, JWT_SECRET, algorithm='HS256')
        return token
    
    @staticmethod
    def verify_token(token: str) -> dict:
        """
        验证并解析JWT token
        
        Args:
            token: JWT token字符串
        
        Returns:
            解析后的载荷数据，如果验证失败返回None
        """
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            print("Token已过期")
            return None
        except jwt.InvalidTokenError:
            print("无效的Token")
            return None


def generate_license_key() -> str:
    """
    生成授权码
    格式：XXXX-XXXX-XXXX-XXXX-XXXX
    
    Returns:
        授权码字符串
    """
    import secrets
    import string
    
    # 生成20个字符（不包含连字符）
    chars = string.ascii_uppercase + string.digits
    key_parts = []
    
    for _ in range(5):
        part = ''.join(secrets.choice(chars) for _ in range(4))
        key_parts.append(part)
    
    return '-'.join(key_parts)


def hash_password(password: str) -> str:
    """
    密码哈希
    
    Args:
        password: 明文密码
    
    Returns:
        SHA-256哈希值
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    """
    验证密码
    
    Args:
        password: 明文密码
        password_hash: 哈希值
    
    Returns:
        是否匹配
    """
    return hash_password(password) == password_hash


if __name__ == '__main__':
    print("=" * 60)
    print("加密工具测试")
    print("=" * 60)
    
    # 测试RSA
    print("\n1. RSA签名测试:")
    rsa_crypto = RSACrypto()
    test_data = "Hello, Voice Changer!"
    signature = rsa_crypto.sign(test_data)
    print(f"   原始数据: {test_data}")
    print(f"   签名: {signature[:50]}...")
    print(f"   验证结果: {rsa_crypto.verify(test_data, signature)}")
    
    # 测试AES
    print("\n2. AES加密测试:")
    aes_crypto = AESCrypto()
    encrypted = aes_crypto.encrypt(test_data)
    decrypted = aes_crypto.decrypt(encrypted)
    print(f"   原始数据: {test_data}")
    print(f"   加密数据: {encrypted[:50]}...")
    print(f"   解密数据: {decrypted}")
    
    # 测试JWT
    print("\n3. JWT Token测试:")
    payload = {'machine_id': '123456', 'license_key': 'TEST-KEY'}
    token = JWTToken.generate_token(payload, expires_days=30)
    verified = JWTToken.verify_token(token)
    print(f"   载荷: {payload}")
    print(f"   Token: {token[:50]}...")
    print(f"   验证结果: {verified}")
    
    # 测试授权码生成
    print("\n4. 授权码生成:")
    for i in range(3):
        print(f"   {i+1}. {generate_license_key()}")
    
    print("\n" + "=" * 60)

