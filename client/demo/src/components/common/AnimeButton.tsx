/**
 * AnimeButton - 动漫风格按钮组件
 */
import React, { CSSProperties, ReactNode } from 'react';
import '../../styles/animeStyles.css';

export type ButtonVariant = 'primary' | 'secondary' | 'accent' | 'outline' | 'ghost';
export type ButtonSize = 'small' | 'medium' | 'large';

export interface AnimeButtonProps {
    children: ReactNode;
    onClick?: (e: React.MouseEvent<HTMLButtonElement>) => void;
    variant?: ButtonVariant;
    size?: ButtonSize;
    disabled?: boolean;
    type?: 'button' | 'submit' | 'reset';
    fullWidth?: boolean;
    icon?: ReactNode;
    loading?: boolean;
    className?: string;
    style?: CSSProperties;
}

export const AnimeButton: React.FC<AnimeButtonProps> = ({
    children,
    onClick,
    variant = 'primary',
    size = 'medium',
    disabled = false,
    type = 'button',
    fullWidth = false,
    icon,
    loading = false,
    className = '',
    style = {}
}) => {
    // 按钮基础类名
    const baseClass = variant === 'outline' 
        ? 'anime-button-outline' 
        : variant === 'ghost'
        ? ''
        : 'anime-button';

    // 变体类名
    const variantClass = variant === 'secondary' 
        ? 'anime-button-secondary' 
        : variant === 'accent'
        ? 'anime-button-accent'
        : '';

    // 尺寸样式
    const sizeStyles: CSSProperties = {
        small: {
            padding: 'var(--spacing-xs) var(--spacing-md)',
            fontSize: 'var(--font-sm)',
        },
        medium: {
            padding: 'var(--spacing-sm) var(--spacing-lg)',
            fontSize: 'var(--font-md)',
        },
        large: {
            padding: 'var(--spacing-md) var(--spacing-xl)',
            fontSize: 'var(--font-lg)',
        }
    }[size];

    // Ghost变体样式
    const ghostStyles: CSSProperties = variant === 'ghost' ? {
        background: 'transparent',
        color: 'var(--color-primary-main)',
        border: 'none',
        padding: 'var(--spacing-sm)',
        cursor: 'pointer',
        transition: 'all var(--transition-normal)',
        borderRadius: 'var(--radius-md)',
    } : {};

    // 完整样式
    const buttonStyles: CSSProperties = {
        ...sizeStyles,
        ...ghostStyles,
        width: fullWidth ? '100%' : 'auto',
        opacity: disabled || loading ? 0.6 : 1,
        cursor: disabled || loading ? 'not-allowed' : 'pointer',
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 'var(--spacing-sm)',
        ...style
    };

    // 处理点击
    const handleClick = (e: React.MouseEvent<HTMLButtonElement>) => {
        if (disabled || loading) {
            e.preventDefault();
            return;
        }
        onClick?.(e);
    };

    return (
        <button
            type={type}
            className={`${baseClass} ${variantClass} ${className}`.trim()}
            style={buttonStyles}
            onClick={handleClick}
            disabled={disabled || loading}
        >
            {loading && (
                <div className="anime-loading" style={{
                    width: '16px',
                    height: '16px',
                    borderWidth: '2px'
                }}></div>
            )}
            {icon && !loading && icon}
            {children}
        </button>
    );
};

