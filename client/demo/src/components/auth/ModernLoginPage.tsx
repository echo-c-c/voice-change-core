import React, { useState, useEffect } from 'react';
import './ModernLoginPage.css';

interface ModernLoginPageProps {
    onLogin: (username: string, password: string) => Promise<void>;
    onSwitchToRegister: () => void;
    isLoading?: boolean;
    error?: string;
    appName?: string;
}

export const ModernLoginPage: React.FC<ModernLoginPageProps> = ({
    onLogin,
    onSwitchToRegister,
    isLoading = false,
    error = '',
    appName = 'Voice Changer'
}) => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [localError, setLocalError] = useState('');
    const [loginType, setLoginType] = useState<'account' | 'verification' | 'id'>('account');
    const [particles, setParticles] = useState<Array<{ id: number; x: number; delay: number }>>([]);
    const [glowParticles, setGlowParticles] = useState<Array<{ id: number; x: number; delay: number; size: number }>>([]);

    // 生成普通粒子效果
    useEffect(() => {
        const newParticles = Array.from({ length: 15 }, (_, i) => ({
            id: i,
            x: Math.random() * 100,
            delay: Math.random() * 5
        }));
        setParticles(newParticles);
        
        // 生成微光粒子效果（15个，精致小粒子）
        const newGlowParticles = Array.from({ length: 15 }, (_, i) => ({
            id: i + 100, // 使用不同的ID避免冲突
            x: Math.random() * 100,
            delay: Math.random() * 6,
            size: 8 + Math.random() * 6 // 8-14px (小而精致的荧光粒子)
        }));
        setGlowParticles(newGlowParticles);
    }, []);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLocalError('');

        if (!username || !password) {
            setLocalError('请输入用户名和密码');
            return;
        }

        try {
            // 简化登录逻辑，只要输入了用户名和密码就允许登录
            await onLogin(username, password);
        } catch (err: any) {
            setLocalError(err.message || '登录失败');
        }
    };

    const displayError = localError || error;

    return (
        <div className="modern-login-container">
            {/* 普通粒子背景效果 */}
            {particles.map((particle) => (
                <div
                    key={particle.id}
                    style={{
                        position: 'absolute',
                        left: `${particle.x}%`,
                        top: '-20px',
                        width: '4px',
                        height: '4px',
                        background: 'rgba(66, 153, 225, 0.6)',
                        borderRadius: '50%',
                        animationName: 'particleFall',
                        animationDuration: `${8 + Math.random() * 4}s`,
                        animationTimingFunction: 'linear',
                        animationIterationCount: 'infinite',
                        animationDelay: `${particle.delay}s`,
                        boxShadow: '0 0 10px rgba(66, 153, 225, 0.8)',
                        pointerEvents: 'none',
                        zIndex: 5
                    }}
                />
            ))}
            
            {/* 蓝色微光粒子效果 */}
            {glowParticles.map((particle) => (
                <div
                    key={particle.id}
                    style={{
                        position: 'absolute',
                        left: `${particle.x}%`,
                        top: '-20px',
                        width: `${particle.size}px`,
                        height: `${particle.size}px`,
                        background: `radial-gradient(circle, rgba(66, 153, 225, 1) 0%, rgba(66, 153, 225, 0.9) 30%, rgba(66, 153, 225, 0.7) 60%, rgba(66, 153, 225, 0.4) 100%)`,
                        borderRadius: '50%',
                        animationName: 'glowParticleFall',
                        animationDuration: `${10 + Math.random() * 3}s`,
                        animationTimingFunction: 'linear',
                        animationIterationCount: 'infinite',
                        animationDelay: `${particle.delay}s`,
                        boxShadow: `0 0 ${15 + particle.size}px rgba(66, 153, 225, 1), 0 0 ${25 + particle.size * 2}px rgba(66, 153, 225, 0.8), 0 0 ${35 + particle.size * 2.5}px rgba(66, 153, 225, 0.5)`,
                        pointerEvents: 'none',
                        zIndex: 10
                    }}
                />
            ))}

            {/* 固定大方块 - 在右侧登录区域旋转 */}
            <div style={{
                position: 'absolute',
                top: '48%',
                left: '72.5%',
                transform: 'translate(-50%, -50%)',
                width: '42vw',
                height: '60vh',
                background: 'linear-gradient(135deg, rgba(66, 153, 225, 0.15), rgba(159, 122, 234, 0.15))',
                borderRadius: '40px',
                animation: 'continuousRotate 30s linear infinite',
                border: '1px solid rgba(66, 153, 225, 0.3)',
                backdropFilter: 'blur(3px)',
                zIndex: 1,
                pointerEvents: 'none'
            }} />

            {/* 左侧插画区域 */}
            <div className="illustration-section">
                <div className="background-decoration">
                    <div className="decoration-text">{appName.includes('·') ? appName.split('·')[0] : 'Voice'}</div>
                    <div className="decoration-text">{appName.includes('·') ? (appName.split('·')[1] || '') : 'Changer'}</div>
                </div>
                
                <div className="main-illustration">
                    {/* 蓝色猫形生物 */}
                    <div className="cat-character">
                        <div className="cat-body"></div>
                        <div className="cat-ears">
                            <div className="ear left"></div>
                            <div className="ear right"></div>
                        </div>
                        <div className="cat-eyes">
                            <div className="eye left"></div>
                            <div className="eye right"></div>
                        </div>
                        <div className="cat-nose"></div>
                        <div className="cat-mouth"></div>
                        <div className="cat-whiskers">
                            <div className="whisker left-top"></div>
                            <div className="whisker left-bottom"></div>
                            <div className="whisker right-top"></div>
                            <div className="whisker right-bottom"></div>
                        </div>
                        <div className="cat-glow"></div>
                    </div>
                </div>
            </div>

            {/* 右侧登录表单区域 */}
            <div className="login-section">
                <div className="login-panel">
                    {/* Logo和标题 */}
                    <div className="login-header">
                        <div className="logo">
                            <div className="logo-icon">
                                <div className="voice-waves">
                                    <div className="wave"></div>
                                    <div className="wave"></div>
                                    <div className="wave"></div>
                                </div>
                            </div>
                        </div>
                        <h1 className="app-title">{appName}</h1>
                    </div>

                    {/* 登录方式选择 */}
                    <div className="login-tabs">
                        <button 
                            className={`tab ${loginType === 'account' ? 'active' : ''}`}
                            onClick={() => setLoginType('account')}
                        >
                            账号密码登录
                        </button>
                        <button 
                            className={`tab ${loginType === 'verification' ? 'active' : ''}`}
                            onClick={() => setLoginType('verification')}
                        >
                            验证码登录
                        </button>
                        <button 
                            className={`tab ${loginType === 'id' ? 'active' : ''}`}
                            onClick={() => setLoginType('id')}
                        >
                            ID密码登录
                        </button>
                    </div>

                    {/* 登录表单 */}
                    <form onSubmit={handleSubmit} className="login-form">
                        {loginType === 'account' && (
                            <>
                                <div className="input-group">
                                    <div className="phone-input-wrapper">
                                        <select className="country-code">
                                            <option value="+86">+86</option>
                                        </select>
                                        <input
                                            type="text"
                                            className="modern-input"
                                            placeholder="输入注册手机号码"
                                            value={username}
                                            onChange={(e) => setUsername(e.target.value)}
                                            disabled={isLoading}
                                        />
                                    </div>
                                </div>

                                <div className="input-group">
                                    <div className="password-input-wrapper">
                                        <div className="input-icon">🔒</div>
                                        <input
                                            type="password"
                                            className="modern-input"
                                            placeholder="输入密码"
                                            value={password}
                                            onChange={(e) => setPassword(e.target.value)}
                                            disabled={isLoading}
                                        />
                                    </div>
                                </div>
                            </>
                        )}

                        {loginType === 'verification' && (
                            <>
                                <div className="input-group">
                                    <input
                                        type="text"
                                        className="modern-input"
                                        placeholder="输入手机号码"
                                        value={username}
                                        onChange={(e) => setUsername(e.target.value)}
                                        disabled={isLoading}
                                    />
                                </div>
                                <div className="input-group">
                                    <div className="verification-input-wrapper">
                                        <input
                                            type="text"
                                            className="modern-input verification-code"
                                            placeholder="输入验证码"
                                            value={password}
                                            onChange={(e) => setPassword(e.target.value)}
                                            disabled={isLoading}
                                        />
                                        <button type="button" className="send-code-btn">发送验证码</button>
                                    </div>
                                </div>
                            </>
                        )}

                        {loginType === 'id' && (
                            <>
                                <div className="input-group">
                                    <input
                                        type="text"
                                        className="modern-input"
                                        placeholder="输入用户ID"
                                        value={username}
                                        onChange={(e) => setUsername(e.target.value)}
                                        disabled={isLoading}
                                    />
                                </div>
                                <div className="input-group">
                                    <input
                                        type="password"
                                        className="modern-input"
                                        placeholder="输入密码"
                                        value={password}
                                        onChange={(e) => setPassword(e.target.value)}
                                        disabled={isLoading}
                                    />
                                </div>
                            </>
                        )}

                        {/* 错误提示 */}
                        {displayError && (
                            <div className="error-message">
                                <div className="error-icon">⚠️</div>
                                <span>{displayError}</span>
                            </div>
                        )}

                        {/* 注册和激活链接 */}
                        <div className="register-link">
                            <button 
                                type="button" 
                                className="activation-btn"
                                onClick={() => window.open('http://localhost:8000/auth', '_blank')}
                                disabled={isLoading}
                                style={{
                                    background: 'none',
                                    border: 'none',
                                    color: '#4fc3f7',
                                    cursor: 'pointer',
                                    fontSize: '14px',
                                    textDecoration: 'none',
                                    transition: 'all 0.3s ease',
                                    padding: '0',
                                    marginRight: '20px'
                                }}
                                onMouseEnter={(e) => {
                                    e.currentTarget.style.color = '#29b6f6';
                                    e.currentTarget.style.textDecoration = 'underline';
                                }}
                                onMouseLeave={(e) => {
                                    e.currentTarget.style.color = '#4fc3f7';
                                    e.currentTarget.style.textDecoration = 'none';
                                }}
                            >
                                还没有激活？点击这里！
                            </button>
                            <span className="register-text">没有账号?</span>
                            <button 
                                type="button" 
                                className="register-btn"
                                onClick={onSwitchToRegister}
                                disabled={isLoading}
                            >
                                立即注册
                            </button>
                        </div>

                        {/* 登录按钮 */}
                        <button 
                            type="submit" 
                            className="login-button"
                            disabled={isLoading}
                        >
                            {isLoading ? (
                                <div className="loading-spinner"></div>
                            ) : (
                                <>
                                    <span className="button-icon">🚀</span>
                                    进入{appName}
                                </>
                            )}
                        </button>

                        {/* 底部选项 */}
                        <div className="login-footer">
                            <div className="agreement-section">
                                <label className="checkbox-wrapper">
                                    <input type="checkbox" defaultChecked />
                                    <span className="checkmark"></span>
                                </label>
                                <span className="agreement-text">
                                    我已阅读并同意
                                    <a href="#" className="agreement-link">《用户协议》</a>
                                    和
                                    <a href="#" className="agreement-link">《隐私政策》</a>
                                </span>
                            </div>
                            <button type="button" className="forgot-password">
                                忘记密码
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    );
};
