import React, { useMemo, useState } from "react";
import { INDEXEDDB_KEY_AUDIO_OUTPUT } from "../../../const";
import { useAppRoot } from "../../../001_provider/001_AppRootProvider";
import { useAppState } from "../../../001_provider/001_AppStateProvider";
import { useAuth } from "../../../001_provider/002_AuthProvider";
import { useIndexedDB } from "@dannadori/voice-changer-client-js";
import { userAuthClient } from "../../../utils/userAuthClient";
import "../../../styles/modernTheme.css";

export type HeaderAreaProps = {
    mainTitle: string;
    subTitle: string;
};

export const HeaderArea = (props: HeaderAreaProps) => {
    const { appGuiSettingState, systemConfigState } = useAppRoot();
    const { clearSetting } = useAppState();
    const { logout } = useAuth();
    const { removeItem, removeDB } = useIndexedDB({ clientType: null });
    const [showUserMenu, setShowUserMenu] = useState(false);

    // 用户信息
    const userInfo = userAuthClient.getCachedUserInfo();
    const displayName = userInfo?.nickname || userInfo?.username || "用户";
    const initials = displayName.substring(0, 2).toUpperCase();

    // 标题
    const title = props.mainTitle || systemConfigState.systemConfig.app_name;

    const headerArea = useMemo(() => {
        const onClearSettingClicked = async () => {
            await clearSetting();
            await removeItem(INDEXEDDB_KEY_AUDIO_OUTPUT);
            await removeDB();
            location.reload();
        };

        const handleLogout = async () => {
            if (confirm('确定要退出登录吗？')) {
                await userAuthClient.logout();
                logout();
                location.reload();
            }
        };

        return (
            <div
                className="modern-card"
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '16px',
                    marginBottom: '12px',
                    background: '#2D2D2D',
                    border: '1px solid #3A3A3A',
                    borderRadius: '8px'
                }}
            >
                {/* 左侧标题区 */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                    <div>
                        <span
                            style={{
                                fontSize: '24px',
                                fontWeight: '700',
                                color: '#E5E5E5',
                                textShadow: 'none',
                                display: 'block'
                            }}
                        >
                            {title}
                        </span>
                        <div style={{ display: 'flex', gap: '8px', marginTop: '4px' }}>
                            <span className="modern-badge modern-badge-primary" style={{ fontSize: '12px' }}>
                                {props.subTitle}
                            </span>
                            <span className="modern-badge modern-badge-primary" style={{ fontSize: '12px' }}>
                                v{appGuiSettingState.version}
                            </span>
                            {appGuiSettingState.edition && (
                                <span className="modern-badge modern-badge-primary" style={{ fontSize: '12px' }}>
                                    {appGuiSettingState.edition}
                                </span>
                            )}
                        </div>
                    </div>
                </div>

                {/* 右侧用户区（已移除 GitHub/帮助/工具 图标） */}
                <div className="icons" style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
                    <div style={{ position: 'relative' }}>
                        <div
                            onClick={() => setShowUserMenu(!showUserMenu)}
                            style={{
                                display: 'flex',
                                alignItems: 'center',
                                gap: '8px',
                                padding: '8px 16px',
                                background: '#3A3A3A',
                                borderRadius: '9999px',
                                cursor: 'pointer',
                                transition: 'all 150ms ease-out'
                            }}
                            onMouseEnter={(e) => { e.currentTarget.style.background = '#4A4A4A'; }}
                            onMouseLeave={(e) => { e.currentTarget.style.background = '#3A3A3A'; }}
                        >
                            {/* 用户头像 */}
                            <div style={{
                                width: '32px',
                                height: '32px',
                                borderRadius: '50%',
                                background: '#3B82F6',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                color: 'white',
                                fontWeight: '700',
                                fontSize: '14px',
                                boxShadow: '0 2px 4px rgba(0, 0, 0, 0.2)'
                            }}>
                                {initials}
                            </div>
                            {/* 用户名 */}
                            <span style={{ color: '#E5E5E5', fontWeight: '500', fontSize: '16px' }}>{displayName}</span>
                            {/* 下拉箭头 */}
                            <span style={{ color: '#E5E5E5', fontSize: '14px', transition: 'transform 150ms ease-out', transform: showUserMenu ? 'rotate(180deg)' : 'rotate(0deg)' }}>⌄</span>
                        </div>

                        {/* 用户菜单下拉 */}
                        {showUserMenu && (
                            <div
                                className="modern-card"
                                style={{
                                    position: 'absolute',
                                    right: 0,
                                    marginTop: '8px',
                                    width: '280px',
                                    background: '#2D2D2D',
                                    border: '1px solid #3A3A3A',
                                    borderRadius: '8px',
                                    boxShadow: '0 4px 12px rgba(0, 0, 0, 0.5)',
                                    animation: 'fadeIn 200ms ease-out',
                                    padding: '8px'
                                }}
                            >
                                {/* 用户详细信息 */}
                                <div style={{ padding: '16px', borderBottom: '1px solid #3A3A3A', marginBottom: '8px' }}>
                                    <div style={{ fontSize: '16px', fontWeight: '600', color: '#E5E5E5', marginBottom: '4px' }}>{displayName}</div>
                                    {userInfo?.email && (
                                        <div style={{ fontSize: '12px', color: '#A0A0A0' }}>{userInfo.email}</div>
                                    )}
                                    {userInfo?.licenses && userInfo.licenses.length > 0 && (
                                        <div style={{ marginTop: '4px', fontSize: '12px' }}>
                                            <span className="modern-badge modern-badge-success">已绑定 {userInfo.licenses.length} 个授权码</span>
                                        </div>
                                    )}
                                </div>

                                {/* 菜单选项 */}
                                <div
                                    onClick={onClearSettingClicked}
                                    style={{ padding: '8px 16px', cursor: 'pointer', borderRadius: '4px', transition: 'background 150ms ease-out', fontSize: '14px', color: '#E5E5E5' }}
                                    onMouseEnter={(e) => { e.currentTarget.style.background = '#3A3A3A'; }}
                                    onMouseLeave={(e) => { e.currentTarget.style.background = 'transparent'; }}
                                >
                                    🔧 清除设置
                                </div>

                                <div
                                    onClick={handleLogout}
                                    style={{ padding: '8px 16px', cursor: 'pointer', borderRadius: '4px', transition: 'background 150ms ease-out', fontSize: '14px', color: '#EF4444', fontWeight: '500' }}
                                    onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(239, 68, 68, 0.1)'; }}
                                    onMouseLeave={(e) => { e.currentTarget.style.background = 'transparent'; }}
                                >
                                    🚪 退出登录
                                </div>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        );
    }, [props.subTitle, title, appGuiSettingState.version, appGuiSettingState.edition, showUserMenu, userInfo]);

    return headerArea;
};

