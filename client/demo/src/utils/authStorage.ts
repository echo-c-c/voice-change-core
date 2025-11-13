/**
 * 授权状态本地存储
 * 管理授权缓存的存储、读取和验证
 */

import { License } from './licenseClient';

const CACHE_KEY = 'vc_auth_cache';
const CACHE_DURATION = 60 * 60 * 1000; // 1小时

export interface CachedAuth {
    isValid: boolean;
    licenses: License[];
    lastCheck: number;
    machineId: string;
}

export class AuthStorage {
    /**
     * 保存授权状态到本地
     */
    static save(isValid: boolean, licenses: License[], machineId: string): void {
        try {
            const data: CachedAuth = {
                isValid,
                licenses,
                lastCheck: Date.now(),
                machineId
            };
            localStorage.setItem(CACHE_KEY, JSON.stringify(data));
            console.log('Auth cache saved');
        } catch (error) {
            console.error('Failed to save auth cache:', error);
        }
    }

    /**
     * 从本地读取授权状态
     */
    static load(): CachedAuth | null {
        try {
            const cached = localStorage.getItem(CACHE_KEY);
            if (!cached) {
                return null;
            }

            const data: CachedAuth = JSON.parse(cached);
            return data;
        } catch (error) {
            console.error('Failed to load auth cache:', error);
            return null;
        }
    }

    /**
     * 检查缓存是否有效（未过期）
     */
    static isValid(): boolean {
        const cached = this.load();
        if (!cached) {
            return false;
        }

        const now = Date.now();
        const elapsed = now - cached.lastCheck;

        // 检查是否过期
        if (elapsed > CACHE_DURATION) {
            console.log('Auth cache expired');
            return false;
        }

        return cached.isValid === true;
    }

    /**
     * 清除授权缓存
     */
    static clear(): void {
        try {
            localStorage.removeItem(CACHE_KEY);
            console.log('Auth cache cleared');
        } catch (error) {
            console.error('Failed to clear auth cache:', error);
        }
    }

    /**
     * 获取缓存的授权信息
     */
    static getCachedInfo(): { isValid: boolean; lastCheck: number; licenses: License[] } {
        const cached = this.load();
        if (!cached) {
            return {
                isValid: false,
                lastCheck: 0,
                licenses: []
            };
        }

        return {
            isValid: this.isValid(),
            lastCheck: cached.lastCheck,
            licenses: cached.licenses
        };
    }
}

