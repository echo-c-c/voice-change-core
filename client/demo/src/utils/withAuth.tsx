/**
 * 授权守卫高阶组件
 * 包装需要授权才能访问的组件
 */

import React from 'react';
import { useAuth } from '../001_provider/002_AuthProvider';

export const withAuth = <P extends object>(
    Component: React.ComponentType<P>
): React.FC<P> => {
    const WithAuthComponent: React.FC<P> = (props) => {
        const { authState } = useAuth();

        if (authState.isLoading) {
            return (
                <div style={{ 
                    display: 'flex', 
                    justifyContent: 'center', 
                    alignItems: 'center', 
                    height: '100vh',
                    fontSize: '18px',
                    color: '#666'
                }}>
                    正在验证授权...
                </div>
            );
        }

        if (!authState.isAuthenticated) {
            return (
                <div style={{ 
                    display: 'flex', 
                    justifyContent: 'center', 
                    alignItems: 'center', 
                    height: '100vh',
                    fontSize: '18px',
                    color: '#666',
                    flexDirection: 'column',
                    gap: '20px'
                }}>
                    <p>请先登录</p>
                    <p style={{ fontSize: '14px', color: '#999' }}>
                        您需要有效的授权码才能使用此功能
                    </p>
                </div>
            );
        }

        return <Component {...props} />;
    };

    WithAuthComponent.displayName = `WithAuth(${Component.displayName || Component.name || 'Component'})`;

    return WithAuthComponent;
};

