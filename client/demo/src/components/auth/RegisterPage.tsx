import React, { useState, useEffect } from 'react';
import './ModernLoginPage.css';

interface RegisterPageProps {
    onRegister: (username: string, password: string, email?: string, nickname?: string) => Promise<void>;
    onSwitchToLogin: () => void;
    isLoading?: boolean;
    error?: string;
}

export const RegisterPage: React.FC<RegisterPageProps> = ({
    onRegister,
    onSwitchToLogin,
    isLoading = false,
    error = ''
}) => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [email, setEmail] = useState('');
    const [nickname, setNickname] = useState('');
    const [localError, setLocalError] = useState('');
    const [particles, setParticles] = useState<Array<{ id: number; x: number; delay: number }>>([]);
    const [glowParticles, setGlowParticles] = useState<Array<{ id: number; x: number; delay: number; size: number }>>([]);

    // 生成粒子效果
    useEffect(() => {
        const newParticles = Array.from({ length: 15 }, (_, i) => ({
            id: i,
            x: Math.random() * 100,
            delay: Math.random() * 5
        }));
        setParticles(newParticles);
        
        const newGlowParticles = Array.from({ length: 15 }, (_, i) => ({
            id: i + 100,
            x: Math.random() * 100,
            delay: Math.random() * 6,
            size: 8 + Math.random() * 6
        }));
        setGlowParticles(newGlowParticles);
    }, []);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLocalError('');

        // 验证
        if (!username || !password) {
            setLocalError('请输入用户名和密码');
            return;
        }

        if (username.length < 3) {
            setLocalError('用户名至少3个字符');
            return;
        }

        if (password.length < 6) {
            setLocalError('密码至少6个字符');
            return;
        }

        if (password !== confirmPassword) {
            setLocalError('两次密码输入不一致');
            return;
        }

        try {
            await onRegister(username, password, email || undefined, nickname || undefined);
        } catch (err: any) {
            setLocalError(err.message || '注册失败');
        }
    };

    const displayError = localError || error;

    return (
        <div className="modern-login-container">
            {/* 粒子背景效果 */}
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

            {/* 固定大方块 - 在右侧注册区域旋转 */}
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
                    <div className="decoration-text">Voice</div>
                    <div className="decoration-text">Changer</div>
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

            {/* 右侧注册表单区域 */}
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
                        <h1 className="app-title">创建账号</h1>
                        <p style={{
                            color: '#a0aec0',
                            fontSize: '14px',
                            marginTop: '8px',
                            fontWeight: '400'
                        }}>
                            加入 Voice Changer 社区
                        </p>
                    </div>

                    {/* 注册表单 */}
                    <form onSubmit={handleSubmit} className="login-form">
                        <div className="input-group">
                            <div className="password-input-wrapper">
                                <div className="input-icon">👤</div>
                                <input
                                    type="text"
                                    className="modern-input"
                                    placeholder="用户名（至少3个字符）"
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
                                    placeholder="密码（至少6个字符）"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    disabled={isLoading}
                                />
                            </div>
                        </div>

                        <div className="input-group">
                            <div className="password-input-wrapper">
                                <div className="input-icon">🔐</div>
                                <input
                                    type="password"
                                    className="modern-input"
                                    placeholder="确认密码"
                                    value={confirmPassword}
                                    onChange={(e) => setConfirmPassword(e.target.value)}
                                    disabled={isLoading}
                                />
                            </div>
                        </div>

                        <div className="input-group">
                            <div className="password-input-wrapper">
                                <div className="input-icon">📧</div>
                                <input
                                    type="email"
                                    className="modern-input"
                                    placeholder="邮箱（可选）"
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    disabled={isLoading}
                                />
                            </div>
                        </div>

                        <div className="input-group">
                            <div className="password-input-wrapper">
                                <div className="input-icon">✨</div>
                                <input
                                    type="text"
                                    className="modern-input"
                                    placeholder="昵称（可选）"
                                    value={nickname}
                                    onChange={(e) => setNickname(e.target.value)}
                                    disabled={isLoading}
                                />
                            </div>
                        </div>

                        {/* 错误提示 */}
                        {displayError && (
                            <div className="error-message">
                                <div className="error-icon">⚠️</div>
                                <span>{displayError}</span>
                            </div>
                        )}

                        {/* 注册按钮 */}
                        <button 
                            type="submit" 
                            className="login-button"
                            disabled={isLoading}
                        >
                            {isLoading ? (
                                <div className="loading-spinner"></div>
                            ) : (
                                <>
                                    <span className="button-icon">🎉</span>
                                    立即注册
                                </>
                            )}
                        </button>

                        {/* 登录链接 */}
                        <div className="register-link">
                            <span className="register-text">已有账号?</span>
                            <button 
                                type="button" 
                                className="register-btn"
                                onClick={onSwitchToLogin}
                                disabled={isLoading}
                            >
                                立即登录
                            </button>
                        </div>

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
                        </div>
                    </form>
                </div>
            </div>
        </div>
    );
};
