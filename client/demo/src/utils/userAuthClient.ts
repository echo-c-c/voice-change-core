/**
 * 用户认证客户端
 * 处理用户注册、登录、授权码绑定等操作
 */

// 使用当前页面的origin（核心服务器），而不是直接连接到授权服务器
const AUTH_SERVER_URL = window.location.origin || 'http://127.0.0.1:18888';

interface UserTokens {
    access_token: string;
    refresh_token: string;
    token_type: string;
}

interface UserInfo {
    id: number;
    username: string;
    email: string | null;
    nickname: string | null;
    avatar_url: string | null;
    is_active: boolean;
    created_at: string;
    last_login: string | null;
    licenses: Array<{
        license_key: string;
        product_type: string;
        expires_at: string | null;
        is_active: boolean;
    }>;
}

interface AuthResponse {
    success: boolean;
    message: string;
    data?: any;
}

class UserAuthClient {
    private accessToken: string | null = null;
    private refreshToken: string | null = null;

    constructor() {
        // 从localStorage加载token
        this.loadTokens();
    }

    /**
     * 从localStorage加载tokens
     */
    private loadTokens() {
        this.accessToken = localStorage.getItem('access_token');
        this.refreshToken = localStorage.getItem('refresh_token');
    }

    /**
     * 保存tokens到localStorage
     */
    private saveTokens(tokens: UserTokens) {
        this.accessToken = tokens.access_token;
        this.refreshToken = tokens.refresh_token;
        localStorage.setItem('access_token', tokens.access_token);
        localStorage.setItem('refresh_token', tokens.refresh_token);
    }

    /**
     * 清除tokens
     */
    private clearTokens() {
        this.accessToken = null;
        this.refreshToken = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user_info');
    }

    /**
     * 获取Authorization header
     */
    private getAuthHeader(): HeadersInit {
        if (!this.accessToken) {
            return {};
        }
        return {
            'Authorization': `Bearer ${this.accessToken}`
        };
    }

    /**
     * 用户注册
     */
    async register(
        username: string,
        password: string,
        email?: string,
        nickname?: string
    ): Promise<AuthResponse> {
        try {
            const response = await fetch(`${AUTH_SERVER_URL}/api/v1/auth/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ username, password, email, nickname })
            });

            const data = await response.json();

            if (response.ok) {
                return {
                    success: true,
                    message: data.message || '注册成功',
                    data: data.data
                };
            } else {
                return {
                    success: false,
                    message: data.detail || data.message || '注册失败'
                };
            }
        } catch (error: any) {
            console.error('Register error:', error);
            return {
                success: false,
                message: error.message || '网络错误，请检查授权服务器是否运行'
            };
        }
    }

    /**
     * 用户登录
     */
    async login(username: string, password: string): Promise<AuthResponse> {
        try {
            const response = await fetch(`${AUTH_SERVER_URL}/api/v1/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                // 保存tokens
                this.saveTokens(data.data);
                // 保存用户信息到localStorage
                localStorage.setItem('user_info', JSON.stringify(data.data.user));
                
                return {
                    success: true,
                    message: '登录成功',
                    data: data.data
                };
            } else {
                return {
                    success: false,
                    message: data.detail || data.message || '登录失败'
                };
            }
        } catch (error: any) {
            console.error('Login error:', error);
            return {
                success: false,
                message: error.message || '网络错误，请检查授权服务器是否运行'
            };
        }
    }

    /**
     * 绑定授权码
     */
    async bindLicense(licenseKey: string): Promise<AuthResponse> {
        try {
            const response = await fetch(`${AUTH_SERVER_URL}/api/v1/auth/bind-license`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    ...this.getAuthHeader()
                },
                body: JSON.stringify({ license_key: licenseKey })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                return {
                    success: true,
                    message: data.message || '授权码绑定成功',
                    data: data.data
                };
            } else {
                // Token过期，尝试刷新
                if (response.status === 401) {
                    const refreshed = await this.refreshAccessToken();
                    if (refreshed) {
                        // 重试
                        return await this.bindLicense(licenseKey);
                    }
                }

                return {
                    success: false,
                    message: data.detail || data.message || '授权码绑定失败'
                };
            }
        } catch (error: any) {
            console.error('Bind license error:', error);
            return {
                success: false,
                message: error.message || '网络错误'
            };
        }
    }

    /**
     * 获取用户信息
     */
    async getUserInfo(): Promise<{ success: boolean; data?: UserInfo; message?: string }> {
        try {
            const response = await fetch(`${AUTH_SERVER_URL}/api/v1/auth/user-info`, {
                method: 'GET',
                headers: this.getAuthHeader()
            });

            const data = await response.json();

            if (response.ok && data.success) {
                // 更新localStorage中的用户信息
                localStorage.setItem('user_info', JSON.stringify(data.data));
                
                return {
                    success: true,
                    data: data.data
                };
            } else {
                // Token过期，尝试刷新
                if (response.status === 401) {
                    const refreshed = await this.refreshAccessToken();
                    if (refreshed) {
                        // 重试
                        return await this.getUserInfo();
                    }
                }

                return {
                    success: false,
                    message: data.detail || data.message || '获取用户信息失败'
                };
            }
        } catch (error: any) {
            console.error('Get user info error:', error);
            return {
                success: false,
                message: error.message || '网络错误'
            };
        }
    }

    /**
     * 刷新access token
     */
    async refreshAccessToken(): Promise<boolean> {
        if (!this.refreshToken) {
            return false;
        }

        try {
            const response = await fetch(`${AUTH_SERVER_URL}/api/v1/auth/refresh-token`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ refresh_token: this.refreshToken })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                this.accessToken = data.data.access_token;
                localStorage.setItem('access_token', data.data.access_token);
                return true;
            } else {
                // Refresh token也过期了，清除所有信息
                this.clearTokens();
                return false;
            }
        } catch (error) {
            console.error('Refresh token error:', error);
            this.clearTokens();
            return false;
        }
    }

    /**
     * 登出
     */
    async logout(): Promise<void> {
        try {
            // 调用服务器登出接口（可选）
            if (this.accessToken) {
                await fetch(`${AUTH_SERVER_URL}/api/v1/auth/logout`, {
                    method: 'POST',
                    headers: this.getAuthHeader()
                });
            }
        } catch (error) {
            console.error('Logout error:', error);
        } finally {
            // 清除本地tokens
            this.clearTokens();
        }
    }

    /**
     * 检查是否已登录
     */
    isLoggedIn(): boolean {
        return this.accessToken !== null;
    }

    /**
     * 获取缓存的用户信息
     */
    getCachedUserInfo(): UserInfo | null {
        const cached = localStorage.getItem('user_info');
        if (cached) {
            try {
                return JSON.parse(cached);
            } catch (e) {
                return null;
            }
        }
        return null;
    }
}

// 导出单例
export const userAuthClient = new UserAuthClient();
export type { UserInfo, UserTokens, AuthResponse };

