/**
 * 授权客户端
 * 用于Voice Changer前端与授权服务器通信
 */

export interface License {
    license_key: string;
    product_type: string;
    expires_at: string | null;
    status: string;
}

export interface MachineInfo {
    machine_id: string;
    device_name: string;
    system: string;
}

export interface AuthResponse {
    success: boolean;
    message: string;
    data?: any;
}

export class LicenseClient {
    private licenseServerUrl: string;
    private checkInterval: number;
    private intervalId: NodeJS.Timeout | null = null;

    constructor(licenseServerUrl?: string) {
        // 使用核心服务器地址（通过代理访问授权服务器）
        // 优先级：传入参数 > 环境变量 > window.location.origin > 默认地址
        const envUrl = typeof process !== 'undefined' && process.env ? process.env.REACT_APP_LICENSE_SERVER_URL : undefined;
        this.licenseServerUrl = licenseServerUrl 
            || envUrl
            || (typeof window !== 'undefined' ? window.location.origin : '')
            || 'http://127.0.0.1:18888';
        this.checkInterval = 60 * 60 * 1000; // 1小时
    }

    /**
     * 获取机器信息
     */
    async getMachineInfo(): Promise<MachineInfo | null> {
        try {
            const response = await fetch(`${this.licenseServerUrl}/api/v1/machine/info`);
            if (response.ok) {
                return await response.json();
            }
            return null;
        } catch (error) {
            console.error('Failed to get machine info:', error);
            return null;
        }
    }

    /**
     * 检查授权状态
     */
    async checkAuthorization(): Promise<boolean> {
        try {
            const machineInfo = await this.getMachineInfo();
            if (!machineInfo) {
                return false;
            }

            const response = await fetch(
                `${this.licenseServerUrl}/api/v1/license/machine-status?machine_id=${machineInfo.machine_id}`
            );

            if (response.ok) {
                const data = await response.json();
                return data.has_valid_license === true;
            }

            return false;
        } catch (error) {
            console.error('Authorization check failed:', error);
            return false;
        }
    }

    /**
     * 激活授权码
     */
    async activateLicense(licenseKey: string): Promise<AuthResponse> {
        try {
            const machineInfo = await this.getMachineInfo();
            if (!machineInfo) {
                return {
                    success: false,
                    message: '无法获取机器信息'
                };
            }

            const response = await fetch(
                `${this.licenseServerUrl}/api/v1/license/activate`,
                {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        license_key: licenseKey,
                        machine_id: machineInfo.machine_id,
                        device_name: machineInfo.device_name
                    })
                }
            );

            const data = await response.json();

            if (response.ok) {
                return {
                    success: true,
                    message: '授权激活成功',
                    data: data
                };
            } else {
                return {
                    success: false,
                    message: data.message || data.detail || '激活失败'
                };
            }
        } catch (error) {
            console.error('License activation failed:', error);
            return {
                success: false,
                message: '网络错误，请检查授权服务器是否运行'
            };
        }
    }

    /**
     * 获取授权列表
     */
    async getLicenses(): Promise<License[]> {
        try {
            const machineInfo = await this.getMachineInfo();
            if (!machineInfo) {
                return [];
            }

            const response = await fetch(
                `${this.licenseServerUrl}/api/v1/license/machine-status?machine_id=${machineInfo.machine_id}`
            );

            if (response.ok) {
                const data = await response.json();
                return data.licenses || [];
            }

            return [];
        } catch (error) {
            console.error('Failed to get licenses:', error);
            return [];
        }
    }

    /**
     * 从缓存获取授权状态
     */
    getCachedAuthStatus(): { isValid: boolean; lastCheck: number } {
        try {
            const cached = localStorage.getItem('vc_auth_cache');
            if (!cached) {
                return { isValid: false, lastCheck: 0 };
            }

            const data = JSON.parse(cached);
            const now = Date.now();
            const oneHour = 60 * 60 * 1000;

            // 检查缓存是否过期
            if (now - data.lastCheck > oneHour) {
                return { isValid: false, lastCheck: data.lastCheck };
            }

            return {
                isValid: data.isValid === true,
                lastCheck: data.lastCheck
            };
        } catch (error) {
            console.error('Failed to read auth cache:', error);
            return { isValid: false, lastCheck: 0 };
        }
    }

    /**
     * 更新授权缓存
     */
    updateAuthCache(isValid: boolean, licenses: License[] = []): void {
        try {
            const data = {
                isValid,
                licenses,
                lastCheck: Date.now()
            };
            localStorage.setItem('vc_auth_cache', JSON.stringify(data));
        } catch (error) {
            console.error('Failed to update auth cache:', error);
        }
    }

    /**
     * 清除授权缓存
     */
    clearAuthCache(): void {
        try {
            localStorage.removeItem('vc_auth_cache');
        } catch (error) {
            console.error('Failed to clear auth cache:', error);
        }
    }

    /**
     * 启动定期检查
     */
    startPeriodicCheck(callback: (isValid: boolean) => void): void {
        if (this.intervalId) {
            console.warn('Periodic check is already running');
            return;
        }

        this.intervalId = setInterval(async () => {
            console.log('Performing periodic authorization check...');
            const isValid = await this.checkAuthorization();
            callback(isValid);

            // 更新缓存
            if (isValid) {
                const licenses = await this.getLicenses();
                this.updateAuthCache(true, licenses);
            } else {
                this.clearAuthCache();
            }
        }, this.checkInterval);

        console.log(`Periodic check started (interval: ${this.checkInterval / 1000}s)`);
    }

    /**
     * 停止定期检查
     */
    stopPeriodicCheck(): void {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
            console.log('Periodic check stopped');
        }
    }
}

// 创建单例实例
export const licenseClient = new LicenseClient();

