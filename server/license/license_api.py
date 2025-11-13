"""
授权服务器API（重构版 - 时效管理、一码一机）
基于FastAPI实现RESTful API
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Optional
import json
import os

from license_manager import LicenseManager
from machine_fingerprint import generate_machine_id, get_device_info
from user_manager import UserManager
from jwt_utils import JWTUtils

# 加载配置
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

# 创建FastAPI应用
app = FastAPI(
    title="Voice Changer License Server",
    description="Authorization Verification Server API",
    version="2.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=config['license_server']['cors_origins'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 授权管理器实例
license_manager = LicenseManager()
user_manager = UserManager()


# ============ 请求模型 ============

class ActivateRequest(BaseModel):
    license_key: str
    machine_id: str
    device_name: Optional[str] = None


class ValidateRequest(BaseModel):
    license_key: str
    machine_id: str


class QuickActivateRequest(BaseModel):
    license_key: str


class UserRegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    nickname: Optional[str] = None


class UserLoginRequest(BaseModel):
    username: str
    password: str


class BindLicenseRequest(BaseModel):
    license_key: str
    is_primary: Optional[bool] = False


# ============ API端点 ============

@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "Voice Changer License Server",
        "version": "2.0.0",
        "status": "running",
        "features": [
            "One license per machine (permanent binding)",
            "Expiry management (minute precision)",
            "Real-time validation",
            "No unbinding allowed"
        ]
    }


@app.get("/api/v1/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/api/v1/machine/info")
async def get_machine_info():
    """
    获取当前机器详细信息（用于前端显示）
    
    返回:
    {
        "machine_id": "机器唯一标识",
        "device_name": "设备名称",
        "system": "操作系统"
    }
    """
    device_info = get_device_info()
    return {
        "machine_id": device_info['machine_id'],
        "device_name": device_info['device_name'],
        "system": device_info.get('system', 'Unknown')
    }


@app.post("/api/v1/license/activate")
async def activate_license(request: ActivateRequest, req: Request):
    """
    激活授权码并绑定设备（一码一机，永久绑定）
    
    请求体:
    {
        "license_key": "授权码",
        "machine_id": "机器唯一标识",
        "device_name": "设备名称（可选）"
    }
    
    返回:
    {
        "success": true/false,
        "message": "消息",
        "data": {...} // 授权信息（包含过期时间）
    }
    """
    ip_address = req.client.host
    
    success, message, data = license_manager.activate_license(
        request.license_key,
        request.machine_id,
        request.device_name,
        ip_address
    )
    
    if success:
        return {
            "success": True,
            "message": message,
            "data": data
        }
    else:
        # 返回中文错误消息
        return HTTPException(status_code=400, detail={
            "success": False,
            "message": message,
            "code": "ACTIVATION_FAILED"
        })


@app.post("/api/v1/license/quick-activate")
async def quick_activate(request: QuickActivateRequest, req: Request):
    """
    快速激活（自动获取机器ID）- 用于授权页面
    
    请求体:
    {
        "license_key": "授权码"
    }
    
    返回:
    {
        "success": true/false,
        "message": "消息",
        "data": {...} // 授权信息
    }
    """
    ip_address = req.client.host
    machine_id = generate_machine_id()
    
    success, message, data = license_manager.activate_license(
        request.license_key,
        machine_id,
        None,
        ip_address
    )
    
    if success:
        return {
            "success": True,
            "message": message,
            "data": data
        }
    else:
        # 返回中文错误消息
        return HTTPException(status_code=400, detail={
            "success": False,
            "message": message,
            "code": "ACTIVATION_FAILED"
        })


@app.post("/api/v1/license/validate")
async def validate_license(request: ValidateRequest, req: Request):
    """
    验证授权（检查绑定状态和过期时间）
    
    请求体:
    {
        "license_key": "授权码",
        "machine_id": "机器唯一标识"
    }
    
    返回:
    {
        "success": true/false,
        "message": "消息",
        "data": {...} // 授权信息
    }
    """
    ip_address = req.client.host
    
    success, message, data = license_manager.validate_license(
        request.license_key,
        request.machine_id,
        ip_address
    )
    
    if success:
        return {
            "success": True,
            "message": message,
            "data": data
        }
    else:
        # 返回中文错误消息
        return HTTPException(status_code=400, detail={
            "success": False,
            "message": message,
            "code": "ACTIVATION_FAILED"
        })


@app.post("/api/v1/license/validate-realtime")
async def validate_realtime(request: ValidateRequest, req: Request):
    """
    实时验证（用于定期检查，返回是否过期）
    
    请求体:
    {
        "license_key": "授权码",
        "machine_id": "机器唯一标识"
    }
    
    返回:
    {
        "success": true/false,
        "is_valid": true/false,
        "is_expired": true/false,
        "message": "消息",
        "expires_at": "过期时间（ISO格式）或null"
    }
    """
    ip_address = req.client.host
    
    success, message, data = license_manager.validate_license(
        request.license_key,
        request.machine_id,
        ip_address
    )
    
    return {
        "success": success,
        "is_valid": success,
        "is_expired": data.get('is_expired', False) if data else True,
        "message": message,
        "expires_at": data.get('expires_at') if data else None
    }


@app.get("/api/v1/license/machine-info")
async def get_machine_info():
    """
    获取机器码和授权状态
    
    返回:
    {
        "success": true,
        "machine_id": "机器唯一标识",
        "licenses": [...] // 已绑定的授权码列表
    }
    """
    machine_id = generate_machine_id()
    licenses = license_manager.get_machine_licenses(machine_id)
    
    return {
        "success": True,
        "machine_id": machine_id,
        "licenses": licenses
    }


@app.get("/api/v1/license/machine-status")
async def get_machine_status(machine_id: Optional[str] = None):
    """
    获取当前机器的所有授权码及过期状态
    
    参数:
        machine_id: 机器唯一标识（可选，不提供则自动获取）
    
    返回:
    {
        "success": true,
        "machine_id": "机器唯一标识",
        "licenses": [...], // 有效授权码列表
        "has_valid_license": true/false
    }
    """
    if not machine_id:
        machine_id = generate_machine_id()
    
    licenses = license_manager.get_machine_licenses(machine_id)
    
    return {
        "success": True,
        "machine_id": machine_id,
        "licenses": licenses,
        "has_valid_license": len(licenses) > 0
    }


@app.get("/api/v1/license/check-expiry")
async def check_expiry(machine_id: Optional[str] = None):
    """
    检查授权是否过期（用于客户端轮询）
    
    参数:
        machine_id: 机器唯一标识（可选，不提供则自动获取）
    
    返回:
    {
        "success": true,
        "has_valid_license": true/false,
        "notifications": [...] // 过期通知列表
    }
    """
    if not machine_id:
        machine_id = generate_machine_id()
    
    licenses = license_manager.get_machine_licenses(machine_id)
    notifications = license_manager.get_expiry_notifications(machine_id)
    
    return {
        "success": True,
        "has_valid_license": len(licenses) > 0,
        "notifications": notifications
    }


@app.get("/api/v1/license/status")
async def get_license_status(license_key: str, machine_id: Optional[str] = None):
    """
    查询授权状态
    
    参数:
        license_key: 授权码
        machine_id: 机器唯一标识（可选）
    
    返回:
    {
        "success": true/false,
        "data": {...} // 授权状态信息
    }
    """
    status = license_manager.get_license_status(license_key, machine_id)
    
    if status:
        return {
            "success": True,
            "data": status
        }
    else:
        raise HTTPException(status_code=404, detail="License key not found")


# ============ 用户认证API ============

@app.post("/api/v1/auth/register")
async def register_user(request: UserRegisterRequest):
    """
    用户注册
    
    请求体:
    {
        "username": "用户名",
        "password": "密码",
        "email": "邮箱（可选）",
        "nickname": "昵称（可选）"
    }
    
    返回:
    {
        "success": true/false,
        "message": "消息",
        "data": {...} // 用户信息
    }
    """
    success, message, user_info = user_manager.register(
        request.username,
        request.password,
        request.email,
        request.nickname
    )
    
    if success:
        return {
            "success": True,
            "message": message,
            "data": user_info
        }
    else:
        raise HTTPException(status_code=400, detail={
            "success": False,
            "message": message,
            "code": "REGISTRATION_FAILED"
        })


@app.post("/api/v1/auth/login")
async def login_user(request: UserLoginRequest):
    """
    用户登录
    
    请求体:
    {
        "username": "用户名",
        "password": "密码"
    }
    
    返回:
    {
        "success": true,
        "message": "登录成功",
        "data": {
            "access_token": "访问令牌",
            "refresh_token": "刷新令牌",
            "token_type": "Bearer",
            "expires_in": 86400,
            "user": {...}
        }
    }
    """
    success, message, auth_info = user_manager.login(
        request.username,
        request.password
    )
    
    if success:
        return {
            "success": True,
            "message": message,
            "data": auth_info
        }
    else:
        raise HTTPException(status_code=401, detail={
            "success": False,
            "message": message,
            "code": "LOGIN_FAILED"
        })


@app.post("/api/v1/auth/bind-license")
async def bind_user_license(request: BindLicenseRequest, req: Request):
    """
    绑定授权码到用户账号
    
    需要JWT认证
    
    请求头:
        Authorization: Bearer <access_token>
    
    请求体:
    {
        "license_key": "授权码",
        "is_primary": false
    }
    
    返回:
    {
        "success": true/false,
        "message": "消息",
        "data": {...} // 绑定信息
    }
    """
    # 从请求头获取token
    auth_header = req.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        raise HTTPException(status_code=401, detail={
            "success": False,
            "message": "未提供认证令牌",
            "code": "NO_TOKEN"
        })
    
    token = auth_header.split(' ')[1]
    payload = JWTUtils.verify_access_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail={
            "success": False,
            "message": "令牌无效或已过期",
            "code": "INVALID_TOKEN"
        })
    
    user_id = payload.get('user_id')
    
    success, message, binding_info = user_manager.bind_license(
        user_id,
        request.license_key,
        request.is_primary
    )
    
    if success:
        return {
            "success": True,
            "message": message,
            "data": binding_info
        }
    else:
        raise HTTPException(status_code=400, detail={
            "success": False,
            "message": message,
            "code": "BIND_FAILED"
        })


@app.get("/api/v1/auth/user-info")
async def get_current_user_info(req: Request):
    """
    获取当前用户信息
    
    需要JWT认证
    
    请求头:
        Authorization: Bearer <access_token>
    
    返回:
    {
        "success": true,
        "data": {...} // 用户信息（包含授权码列表）
    }
    """
    # 从请求头获取token
    auth_header = req.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        raise HTTPException(status_code=401, detail={
            "success": False,
            "message": "未提供认证令牌",
            "code": "NO_TOKEN"
        })
    
    token = auth_header.split(' ')[1]
    payload = JWTUtils.verify_access_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail={
            "success": False,
            "message": "令牌无效或已过期",
            "code": "INVALID_TOKEN"
        })
    
    user_id = payload.get('user_id')
    user_info = user_manager.get_user_info(user_id)
    
    if user_info:
        return {
            "success": True,
            "data": user_info
        }
    else:
        raise HTTPException(status_code=404, detail={
            "success": False,
            "message": "用户不存在",
            "code": "USER_NOT_FOUND"
        })


@app.post("/api/v1/auth/refresh-token")
async def refresh_access_token(refresh_token: str):
    """
    刷新访问令牌
    
    请求体:
    {
        "refresh_token": "刷新令牌"
    }
    
    返回:
    {
        "success": true,
        "data": {
            "access_token": "新的访问令牌",
            "expires_in": 86400
        }
    }
    """
    new_access_token = JWTUtils.refresh_access_token(refresh_token)
    
    if new_access_token:
        return {
            "success": True,
            "data": {
                "access_token": new_access_token,
                "token_type": "Bearer",
                "expires_in": 86400
            }
        }
    else:
        raise HTTPException(status_code=401, detail={
            "success": False,
            "message": "刷新令牌无效或已过期",
            "code": "INVALID_REFRESH_TOKEN"
        })


@app.post("/api/v1/auth/logout")
async def logout_user():
    """
    用户登出
    
    客户端应该删除本地存储的token
    
    返回:
    {
        "success": true,
        "message": "登出成功"
    }
    """
    # JWT是无状态的，登出主要由客户端处理
    # 服务端可以在这里记录登出日志或实现token黑名单
    return {
        "success": True,
        "message": "登出成功"
    }


# ============ 授权页面 ============

@app.get("/auth", response_class=HTMLResponse)
async def auth_page():
    """授权页面"""
    auth_page_path = os.path.join(os.path.dirname(__file__), 'auth_page', 'index.html')
    
    if os.path.exists(auth_page_path):
        with open(auth_page_path, 'r', encoding='utf-8') as f:
            return f.read()
    else:
        return """
        <html>
            <head><title>Voice Changer Authorization</title></head>
            <body>
                <h1>Voice Changer Authorization</h1>
                <p>Authorization page not found. Please check installation.</p>
            </body>
        </html>
        """


@app.get("/auth/style.css")
async def auth_style():
    """授权页面样式"""
    style_path = os.path.join(os.path.dirname(__file__), 'auth_page', 'style.css')
    if os.path.exists(style_path):
        return FileResponse(style_path, media_type="text/css")
    else:
        raise HTTPException(status_code=404, detail="Style file not found")


@app.get("/auth/script.js")
async def auth_script():
    """授权页面脚本"""
    script_path = os.path.join(os.path.dirname(__file__), 'auth_page', 'script.js')
    if os.path.exists(script_path):
        return FileResponse(script_path, media_type="application/javascript")
    else:
        raise HTTPException(status_code=404, detail="Script file not found")


# ============ 系统配置API ============

@app.get("/api/v1/system/config")
async def get_system_config():
    """
    获取系统配置（公共API，无需认证）
    返回前端需要的配置项
    
    返回:
    {
        "success": true,
        "data": {
            "app_name": "系统名称",
            "version": "版本号"
        }
    }
    """
    try:
        from db_config import execute_query
        
        # 获取系统名称
        result = execute_query(
            "SELECT setting_value FROM system_settings WHERE setting_key = 'app_name'",
            fetch_one=True
        )
        
        app_name = result['setting_value'] if result else 'Voice Changer'
        
        return {
            "success": True,
            "data": {
                "app_name": app_name,
                "version": "1.0.0"  # 可从其他地方读取版本号
            }
        }
    except Exception as e:
        # 如果查询失败（表不存在等），返回默认值
        return {
            "success": True,
            "message": str(e),
            "data": {
                "app_name": "Voice Changer"  # 降级默认值
            }
        }


if __name__ == '__main__':
    import uvicorn
    
    host = config['license_server']['host']
    port = config['license_server']['port']
    
    print("=" * 60)
    print("Voice Changer Authorization Server v2.0")
    print("=" * 60)
    print(f"Server address: http://{host}:{port}")
    print(f"API docs: http://{host}:{port}/docs")
    print(f"Interactive docs: http://{host}:{port}/redoc")
    print(f"Auth page: http://{host}:{port}/auth")
    print("=" * 60)
    print("Features:")
    print("  - One license per machine (permanent binding)")
    print("  - Expiry management (minute precision)")
    print("  - Real-time validation")
    print("  - No unbinding allowed")
    print("=" * 60)
    
    uvicorn.run(app, host=host, port=port)
