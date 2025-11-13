/**
 * 授权状态提供者
 * 管理全局授权状态和定期验证
 */

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { licenseClient, License, MachineInfo } from '../utils/licenseClient';
import { AuthStorage } from '../utils/authStorage';

interface AuthState {
    isAuthenticated: boolean;
    isLoading: boolean;
    licenses: License[];
    machineId: string;
    machineInfo: MachineInfo | null;
    lastCheckTime: number;
}

interface AuthContextType {
    authState: AuthState;
    checkAuth: () => Promise<boolean>;
    activateLicense: (licenseKey: string) => Promise<{ success: boolean; message: string }>;
    logout: () => void;
    refreshAuth: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within AuthProvider');
    }
    return context;
};

interface AuthProviderProps {
    children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
    const [authState, setAuthState] = useState<AuthState>({
        isAuthenticated: false,
        isLoading: true,
        licenses: [],
        machineId: '',
        machineInfo: null,
        lastCheckTime: 0
    });

    /**
     * 检查授权状态
     */
    const checkAuth = async (): Promise<boolean> => {
        try {
            setAuthState(prev => ({ ...prev, isLoading: true }));

            // 简化认证逻辑：检查localStorage中的认证状态
            const isAuthenticated = localStorage.getItem('is_authenticated') === 'true';
            const userInfo = localStorage.getItem('user_info');
            
            if (isAuthenticated && userInfo) {
                console.log('User is authenticated');
                setAuthState(prev => ({
                    ...prev,
                    isAuthenticated: true,
                    licenses: [],
                    lastCheckTime: Date.now(),
                    isLoading: false
                }));
                return true;
            }

            // 未认证
            setAuthState(prev => ({ ...prev, isLoading: false, isAuthenticated: false }));
            return false;
        } catch (error) {
            console.error('Auth check error:', error);
            setAuthState(prev => ({ ...prev, isLoading: false, isAuthenticated: false }));
            return false;
        }
    };

    /**
     * 激活授权码
     */
    const activateLicense = async (licenseKey: string): Promise<{ success: boolean; message: string }> => {
        try {
            const result = await licenseClient.activateLicense(licenseKey);
            
            if (result.success) {
                // 激活成功，重新检查授权状态
                await checkAuth();
            }

            return result;
        } catch (error: any) {
            console.error('License activation error:', error);
            return {
                success: false,
                message: error.message || '激活失败'
            };
        }
    };

    /**
     * 登出（清除授权）
     */
    const logout = () => {
        // 清除localStorage中的认证信息
        localStorage.removeItem('is_authenticated');
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user_info');
        
        setAuthState({
            isAuthenticated: false,
            isLoading: false,
            licenses: [],
            machineId: '',
            machineInfo: null,
            lastCheckTime: 0
        });
    };

    /**
     * 刷新授权状态
     */
    const refreshAuth = async () => {
        await checkAuth();
    };

    /**
     * 启动定期验证
     */
    useEffect(() => {
        // 启动定期检查（每小时）
        licenseClient.startPeriodicCheck(async (isValid) => {
            if (!isValid && authState.isAuthenticated) {
                // 授权失效
                console.warn('Authorization expired!');
                logout();
                // 这里可以显示过期对话框
                alert('授权已过期，请重新激活');
            } else if (isValid && !authState.isAuthenticated) {
                // 授权恢复
                console.log('Authorization restored');
                await checkAuth();
            }
        });

        return () => {
            licenseClient.stopPeriodicCheck();
        };
    }, [authState.isAuthenticated]);

    const contextValue: AuthContextType = {
        authState,
        checkAuth,
        activateLicense,
        logout,
        refreshAuth
    };

    return (
        <AuthContext.Provider value={contextValue}>
            {children}
        </AuthContext.Provider>
    );
};

