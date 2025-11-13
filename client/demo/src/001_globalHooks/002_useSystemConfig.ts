/**
 * 系统配置管理Hook
 * 从后端获取系统配置（如系统名称）
 */
import { useState, useEffect } from 'react';

export interface SystemConfig {
    app_name: string;
    version?: string;
}

const DEFAULT_CONFIG: SystemConfig = {
    app_name: 'Voice Changer',
    version: '1.0.0'
};

export type SystemConfigState = {
    systemConfig: SystemConfig;
    configLoaded: boolean;
    loadSystemConfig: () => Promise<void>;
}

export const useSystemConfig = (): SystemConfigState => {
    const [systemConfig, setSystemConfig] = useState<SystemConfig>(DEFAULT_CONFIG);
    const [configLoaded, setConfigLoaded] = useState<boolean>(false);

    const loadSystemConfig = async () => {
        try {
            // 从核心服务器获取系统配置（核心服务器会代理到授权服务器）
            const apiUrl = window.location.origin || 'http://127.0.0.1:18888';
            const response = await fetch(`${apiUrl}/api/v1/system/config`);
            const data = await response.json();
            
            if (data.success && data.data) {
                setSystemConfig({
                    app_name: data.data.app_name || DEFAULT_CONFIG.app_name,
                    version: data.data.version || DEFAULT_CONFIG.version
                });
                setConfigLoaded(true);
                
                // 更新浏览器标题
                document.title = `${data.data.app_name} - 实时变声器`;
            } else {
                // 使用默认配置
                setSystemConfig(DEFAULT_CONFIG);
                setConfigLoaded(true);
            }
        } catch (error) {
            console.error('Failed to load system config:', error);
            // 使用默认配置
            setSystemConfig(DEFAULT_CONFIG);
            setConfigLoaded(true);
        }
    };

    useEffect(() => {
        loadSystemConfig();
    }, []);

    return {
        systemConfig,
        configLoaded,
        loadSystemConfig
    };
};




