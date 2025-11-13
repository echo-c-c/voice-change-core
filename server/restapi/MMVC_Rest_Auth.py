"""
用户认证API路由 - 代理模式
将所有请求转发到授权服务器
"""
from fastapi import APIRouter, HTTPException, Request, Header
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional, Dict, Any
import httpx
import os

router = APIRouter()

# 授权服务器URL（从环境变量读取，默认使用远程服务器）
LICENSE_SERVER_URL = os.environ.get('LICENSE_SERVER_URL', 'http://42.194.185.115:8000')


# ============ 请求模型 ============

class UserRegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    nickname: Optional[str] = None


class UserLoginRequest(BaseModel):
    username: str
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class BindLicenseRequest(BaseModel):
    license_key: str


# ============ 代理辅助函数 ============

async def _proxy_request(
    method: str,
    path: str,
    request: Request,
    body: Optional[Dict[str, Any]] = None
) -> Response:
    """
    代理请求到授权服务器
    
    Args:
        method: HTTP方法 (GET, POST, PUT, DELETE)
        path: API路径（可以是auth/、system/、license/等）
        request: FastAPI Request对象
        body: 请求体（可选）
    
    Returns:
        FastAPI Response对象
    """
    # 根据路径前缀构建URL
    if path.startswith('system/') or path.startswith('license/') or path.startswith('machine/'):
        # system、license、machine相关API直接使用 /api/v1/path
        url = f"{LICENSE_SERVER_URL}/api/v1/{path}"
    else:
        # 其他路径默认添加auth前缀
        url = f"{LICENSE_SERVER_URL}/api/v1/auth/{path}"
    
    # 准备请求头（转发重要头部，排除host和connection）
    headers = {}
    for header_name, header_value in request.headers.items():
        # 跳过不应该转发的头部
        if header_name.lower() not in ['host', 'connection', 'content-length']:
            headers[header_name] = header_value
    
    # 设置超时
    timeout = httpx.Timeout(30.0, connect=10.0)
    
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            # 根据方法转发请求
            if method == 'GET':
                response = await client.get(url, headers=headers)
            elif method == 'POST':
                response = await client.post(url, headers=headers, json=body)
            elif method == 'PUT':
                response = await client.put(url, headers=headers, json=body)
            elif method == 'DELETE':
                response = await client.delete(url, headers=headers)
            else:
                raise HTTPException(status_code=405, detail="Method not allowed")
            
            # 准备响应头（排除不应该转发的头部）
            response_headers = {}
            for header_name, header_value in response.headers.items():
                if header_name.lower() not in ['content-length', 'connection', 'transfer-encoding']:
                    response_headers[header_name] = header_value
            
            # 返回响应（保持状态码和响应体）
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=response_headers,
                media_type=response.headers.get('content-type', 'application/json')
            )
            
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail={
                "success": False,
                "message": "授权服务器响应超时",
                "code": "GATEWAY_TIMEOUT"
            }
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=502,
            detail={
                "success": False,
                "message": "无法连接到授权服务器",
                "code": "BAD_GATEWAY"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": f"代理请求失败: {str(e)}",
                "code": "PROXY_ERROR"
            }
        )


# ============ API端点 ============

@router.post("/api/v1/auth/register")
async def register_user(request: UserRegisterRequest, req: Request):
    """
    用户注册（代理到授权服务器）
    """
    body = {
        "username": request.username,
        "password": request.password,
        "email": request.email,
        "nickname": request.nickname
    }
    return await _proxy_request('POST', 'register', req, body)


@router.post("/api/v1/auth/login")
async def login_user(request: UserLoginRequest, req: Request):
    """
    用户登录（代理到授权服务器）
    """
    body = {
        "username": request.username,
        "password": request.password
    }
    return await _proxy_request('POST', 'login', req, body)


@router.get("/api/v1/auth/user-info")
async def get_current_user_info(req: Request):
    """
    获取当前用户信息（代理到授权服务器）
    """
    return await _proxy_request('GET', 'user-info', req)


@router.post("/api/v1/auth/refresh-token")
async def refresh_token(request: RefreshTokenRequest, req: Request):
    """
    刷新访问令牌（代理到授权服务器）
    """
    body = {
        "refresh_token": request.refresh_token
    }
    return await _proxy_request('POST', 'refresh-token', req, body)


@router.post("/api/v1/auth/logout")
async def logout_user(req: Request):
    """
    用户登出（代理到授权服务器）
    """
    return await _proxy_request('POST', 'logout', req)


@router.post("/api/v1/auth/bind-license")
async def bind_license(request: BindLicenseRequest, req: Request):
    """
    绑定授权码（代理到授权服务器）
    """
    body = {
        "license_key": request.license_key
    }
    return await _proxy_request('POST', 'bind-license', req, body)


@router.get("/api/v1/system/config")
async def get_system_config(req: Request):
    """
    获取系统配置（代理到授权服务器）
    """
    return await _proxy_request('GET', 'system/config', req)


# ============ 授权相关API（代理到授权服务器）============

@router.get("/api/v1/machine/info")
async def get_machine_info(req: Request):
    """
    获取机器信息（代理到授权服务器）
    """
    return await _proxy_request('GET', 'machine/info', req)


@router.get("/api/v1/license/machine-status")
async def get_machine_status(req: Request):
    """
    获取机器授权状态（代理到授权服务器）
    """
    return await _proxy_request('GET', 'license/machine-status', req)


@router.post("/api/v1/license/activate")
async def activate_license(req: Request):
    """
    激活授权码（代理到授权服务器）
    """
    body = await req.json()
    return await _proxy_request('POST', 'license/activate', req, body)


@router.get("/api/v1/license/check-expiry")
async def check_expiry(req: Request):
    """
    检查授权过期通知（代理到授权服务器）
    """
    return await _proxy_request('GET', 'license/check-expiry', req)
