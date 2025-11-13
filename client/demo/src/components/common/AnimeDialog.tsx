/**
 * AnimeDialog - 动漫风格对话框组件
 */
import React, { CSSProperties, ReactNode, useEffect } from 'react';
import '../../styles/animeStyles.css';
import { AnimeButton } from './AnimeButton';

export interface AnimeDialogProps {
    open: boolean;
    onClose: () => void;
    title?: string;
    children: ReactNode;
    actions?: ReactNode;
    maxWidth?: 'small' | 'medium' | 'large' | 'fullscreen';
    showCloseButton?: boolean;
    closeOnOverlayClick?: boolean;
    closeOnEscape?: boolean;
    className?: string;
    style?: CSSProperties;
}

export const AnimeDialog: React.FC<AnimeDialogProps> = ({
    open,
    onClose,
    title,
    children,
    actions,
    maxWidth = 'medium',
    showCloseButton = true,
    closeOnOverlayClick = true,
    closeOnEscape = true,
    className = '',
    style = {}
}) => {
    // ESC键关闭
    useEffect(() => {
        if (!open || !closeOnEscape) return;

        const handleEscape = (e: KeyboardEvent) => {
            if (e.key === 'Escape') {
                onClose();
            }
        };

        document.addEventListener('keydown', handleEscape);
        return () => document.removeEventListener('keydown', handleEscape);
    }, [open, closeOnEscape, onClose]);

    // 阻止body滚动
    useEffect(() => {
        if (open) {
            document.body.style.overflow = 'hidden';
        } else {
            document.body.style.overflow = '';
        }

        return () => {
            document.body.style.overflow = '';
        };
    }, [open]);

    if (!open) return null;

    // 最大宽度
    const maxWidthStyles: CSSProperties = {
        small: { maxWidth: '400px' },
        medium: { maxWidth: '600px' },
        large: { maxWidth: '900px' },
        fullscreen: { maxWidth: '95vw', minHeight: '95vh' }
    }[maxWidth];

    // Overlay点击处理
    const handleOverlayClick = (e: React.MouseEvent<HTMLDivElement>) => {
        if (e.target === e.currentTarget && closeOnOverlayClick) {
            onClose();
        }
    };

    return (
        <div 
            style={{
                position: 'fixed',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                backgroundColor: 'rgba(0, 0, 0, 0.5)',
                backdropFilter: 'blur(4px)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 9999,
                padding: 'var(--spacing-lg)',
                animation: 'fadeIn 0.3s ease-out'
            }}
            onClick={handleOverlayClick}
        >
            <div 
                className={`anime-card ${className}`}
                style={{
                    position: 'relative',
                    width: '100%',
                    ...maxWidthStyles,
                    maxHeight: '90vh',
                    overflow: 'hidden',
                    display: 'flex',
                    flexDirection: 'column',
                    animation: 'scaleIn 0.3s ease-out',
                    padding: 0,
                    ...style
                }}
            >
                {/* Header */}
                {(title || showCloseButton) && (
                    <div style={{
                        padding: 'var(--spacing-lg)',
                        borderBottom: '1px solid var(--color-bg-secondary)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        background: 'var(--gradient-primary)',
                        color: 'var(--color-text-white)'
                    }}>
                        {title && (
                            <h2 style={{
                                margin: 0,
                                fontSize: 'var(--font-xl)',
                                fontWeight: 'var(--weight-bold)'
                            }}>
                                {title}
                            </h2>
                        )}
                        
                        {showCloseButton && (
                            <button
                                onClick={onClose}
                                style={{
                                    background: 'rgba(255, 255, 255, 0.2)',
                                    border: 'none',
                                    width: '32px',
                                    height: '32px',
                                    borderRadius: '50%',
                                    cursor: 'pointer',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    fontSize: 'var(--font-lg)',
                                    color: 'var(--color-text-white)',
                                    transition: 'all var(--transition-normal)',
                                    marginLeft: 'auto'
                                }}
                                onMouseEnter={(e) => {
                                    e.currentTarget.style.background = 'rgba(255, 255, 255, 0.3)';
                                    e.currentTarget.style.transform = 'rotate(90deg)';
                                }}
                                onMouseLeave={(e) => {
                                    e.currentTarget.style.background = 'rgba(255, 255, 255, 0.2)';
                                    e.currentTarget.style.transform = 'rotate(0deg)';
                                }}
                            >
                                ×
                            </button>
                        )}
                    </div>
                )}

                {/* Content */}
                <div style={{
                    padding: 'var(--spacing-lg)',
                    overflowY: 'auto',
                    flex: 1
                }}>
                    {children}
                </div>

                {/* Actions */}
                {actions && (
                    <div style={{
                        padding: 'var(--spacing-lg)',
                        borderTop: '1px solid var(--color-bg-secondary)',
                        display: 'flex',
                        gap: 'var(--spacing-md)',
                        justifyContent: 'flex-end'
                    }}>
                        {actions}
                    </div>
                )}
            </div>
        </div>
    );
};

/**
 * useAnimeDialog Hook - 便捷使用对话框
 */
export const useAnimeDialog = () => {
    const [open, setOpen] = React.useState(false);

    const openDialog = () => setOpen(true);
    const closeDialog = () => setOpen(false);
    const toggleDialog = () => setOpen(prev => !prev);

    return {
        open,
        openDialog,
        closeDialog,
        toggleDialog
    };
};

