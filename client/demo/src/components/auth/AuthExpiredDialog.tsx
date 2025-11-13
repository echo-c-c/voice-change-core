/**
 * 授权过期对话框
 * 当授权过期时显示给用户
 */

import React from 'react';

interface AuthExpiredDialogProps {
    onReactivate: () => void;
    onExit: () => void;
}

export const AuthExpiredDialog: React.FC<AuthExpiredDialogProps> = ({
    onReactivate,
    onExit
}) => {
    return (
        <div className="dialog-overlay">
            <div className="dialog-box auth-expired-dialog">
                <div className="dialog-header">
                    <h2 className="dialog-title">⚠ 授权已过期</h2>
                </div>

                <div className="dialog-content">
                    <p className="expired-message">
                        您的授权码已过期，无法继续使用Voice Changer。
                    </p>
                    <p className="expired-description">
                        请联系客服获取新的授权码，或重新激活现有授权。
                    </p>
                </div>

                <div className="dialog-actions">
                    <button
                        className="dialog-button button-primary"
                        onClick={onReactivate}
                    >
                        🔄 重新激活
                    </button>
                    <button
                        className="dialog-button button-secondary"
                        onClick={onExit}
                    >
                        ❌ 退出
                    </button>
                </div>
            </div>
        </div>
    );
};

