import React, { useState } from 'react';
import { ModernLoginPage } from './ModernLoginPage';
import { RegisterPage } from './RegisterPage';
import { useAppRoot } from "../../001_provider/001_AppRootProvider";
import '../../styles/animeStyles.css';

type AuthStep = 'login' | 'register';

interface AuthFlowProps {
    onAuthComplete: (authData: any) => void;
    licenseServerUrl?: string;
}

export const AuthFlow: React.FC<AuthFlowProps> = ({
    onAuthComplete,
    licenseServerUrl
}) => {
    const { systemConfigState } = useAppRoot();
    const appName = systemConfigState.systemConfig.app_name;
    
    // 使用当前页面的origin（核心服务器），通过代理连接授权服务器
    const apiUrl = licenseServerUrl || window.location.origin || 'http://127.0.0.1:18888';
    
    const [currentStep, setCurrentStep] = useState<AuthStep>('login');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    const handleLogin = async (username: string, password: string) => {
        setIsLoading(true);
        setError('');

        try {
            // 调用真实登录API（通过核心服务器代理）
            const response = await fetch(`${apiUrl}/api/v1/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username, password }),
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.detail?.message || data.message || '登录失败');
            }

            // 保存认证数据到localStorage
            if (data.data) {
                localStorage.setItem('access_token', data.data.access_token);
                localStorage.setItem('refresh_token', data.data.refresh_token);
                localStorage.setItem('user_info', JSON.stringify(data.data.user));
                localStorage.setItem('is_authenticated', 'true');

                // 完成认证，进入主界面
                onAuthComplete(data.data);
            } else {
                throw new Error('登录响应数据格式错误');
            }
        } catch (err: any) {
            setError(err.message || '登录失败，请重试');
            console.error('Login error:', err);
        } finally {
            setIsLoading(false);
        }
    };

    const handleRegister = async (
        username: string,
        password: string,
        email?: string,
        nickname?: string
    ) => {
        setIsLoading(true);
        setError('');

        try {
            // 调用真实注册API（通过核心服务器代理）
            const response = await fetch(`${apiUrl}/api/v1/auth/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username, password, email, nickname }),
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.detail?.message || data.message || '注册失败');
            }

            if (data.success) {
                // 注册成功，自动登录
                await handleLogin(username, password);
            } else {
                throw new Error(data.message || '注册失败');
            }
        } catch (err: any) {
            setError(err.message || '注册失败，请重试');
            console.error('Register error:', err);
        } finally {
            setIsLoading(false);
        }
    };


    // 渲染当前步骤
    switch (currentStep) {
        case 'login':
            return (
                <ModernLoginPage
                    appName={appName}
                    onLogin={handleLogin}
                    onSwitchToRegister={() => {
                        setCurrentStep('register');
                        setError('');
                    }}
                    isLoading={isLoading}
                    error={error}
                />
            );

        case 'register':
            return (
                <RegisterPage
                    onRegister={handleRegister}
                    onSwitchToLogin={() => {
                        setCurrentStep('login');
                        setError('');
                    }}
                    isLoading={isLoading}
                    error={error}
                />
            );

        default:
            return null;
    }
};

