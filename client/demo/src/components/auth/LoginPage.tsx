import React, { useState } from 'react';
import '../../styles/animeStyles.css';

interface LoginPageProps {
    onLogin: (username: string, password: string) => Promise<void>;
    onSwitchToRegister: () => void;
    isLoading?: boolean;
    error?: string;
}

export const LoginPage: React.FC<LoginPageProps> = ({
    onLogin,
    onSwitchToRegister,
    isLoading = false,
    error = ''
}) => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [localError, setLocalError] = useState('');

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLocalError('');

        if (!username || !password) {
            setLocalError('请输入用户名和密码');
            return;
        }

        try {
            await onLogin(username, password);
        } catch (err: any) {
            setLocalError(err.message || '登录失败');
        }
    };

    return (
        <div style={{
            minHeight: '100vh',
            background: 'var(--gradient-bg)',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            padding: '20px'
        }}>
            <div className="anime-card" style={{
                width: '100%',
                maxWidth: '400px',
                padding: '40px',
                animation: 'fadeIn 0.5s ease-out'
            }}>
                <div style={{ textAlign: 'center', marginBottom: '32px' }}>
                    <h1 className="anime-text-gradient" style={{
                        fontSize: 'var(--font-huge)',
                        fontWeight: 'var(--weight-bold)',
                        marginBottom: '8px'
                    }}>
                        🎤 Voice Changer
                    </h1>
                    <p style={{ color: 'var(--color-text-secondary)', fontSize: 'var(--font-md)' }}>
                        欢迎回来！
                    </p>
                </div>

                <form onSubmit={handleSubmit}>
                    <div style={{ marginBottom: '20px' }}>
                        <label style={{
                            display: 'block',
                            marginBottom: '8px',
                            color: 'var(--color-text-primary)',
                            fontWeight: 'var(--weight-medium)'
                        }}>
                            用户名
                        </label>
                        <input
                            type="text"
                            className="anime-input"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            placeholder="请输入用户名"
                            disabled={isLoading}
                        />
                    </div>

                    <div style={{ marginBottom: '24px' }}>
                        <label style={{
                            display: 'block',
                            marginBottom: '8px',
                            color: 'var(--color-text-primary)',
                            fontWeight: 'var(--weight-medium)'
                        }}>
                            密码
                        </label>
                        <input
                            type="password"
                            className="anime-input"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="请输入密码"
                            disabled={isLoading}
                        />
                    </div>

                    {(error || localError) && (
                        <div style={{
                            padding: '12px',
                            borderRadius: 'var(--radius-md)',
                            background: 'rgba(239, 68, 68, 0.1)',
                            border: '1px solid var(--color-error)',
                            marginBottom: '20px',
                            color: 'var(--color-error)',
                            fontSize: 'var(--font-sm)'
                        }}>
                            ⚠️ {error || localError}
                        </div>
                    )}

                    <button
                        type="submit"
                        className="anime-button"
                        disabled={isLoading}
                        style={{
                            width: '100%',
                            padding: '14px',
                            fontSize: 'var(--font-lg)',
                            marginBottom: '16px'
                        }}
                    >
                        {isLoading ? '登录中...' : '🚀 登录'}
                    </button>

                    <button
                        type="button"
                        className="anime-button-outline"
                        onClick={onSwitchToRegister}
                        disabled={isLoading}
                        style={{
                            width: '100%',
                            padding: '14px',
                            fontSize: 'var(--font-md)'
                        }}
                    >
                        还没有账号？立即注册
                    </button>
                </form>

                <div style={{
                    marginTop: '24px',
                    textAlign: 'center',
                    fontSize: 'var(--font-xs)',
                    color: 'var(--color-text-light)'
                }}>
                    <p>登录即表示您同意我们的服务条款和隐私政策</p>
                </div>
            </div>
        </div>
    );
};
