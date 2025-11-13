/**
 * AnimeInput - 动漫风格输入框组件
 */
import React, { CSSProperties, ReactNode } from 'react';
import '../../styles/animeStyles.css';

export interface AnimeInputProps {
    value: string | number;
    onChange: (value: string) => void;
    type?: 'text' | 'password' | 'email' | 'number' | 'tel' | 'url';
    placeholder?: string;
    disabled?: boolean;
    readOnly?: boolean;
    required?: boolean;
    label?: string;
    error?: string;
    helperText?: string;
    icon?: ReactNode;
    fullWidth?: boolean;
    className?: string;
    style?: CSSProperties;
    maxLength?: number;
    min?: number;
    max?: number;
    step?: number;
}

export const AnimeInput: React.FC<AnimeInputProps> = ({
    value,
    onChange,
    type = 'text',
    placeholder = '',
    disabled = false,
    readOnly = false,
    required = false,
    label,
    error,
    helperText,
    icon,
    fullWidth = false,
    className = '',
    style = {},
    maxLength,
    min,
    max,
    step
}) => {
    const containerStyles: CSSProperties = {
        width: fullWidth ? '100%' : 'auto',
        marginBottom: 'var(--spacing-md)',
        ...style
    };

    const inputStyles: CSSProperties = {
        paddingLeft: icon ? 'calc(var(--spacing-md) * 2 + 24px)' : 'var(--spacing-md)',
        borderColor: error ? 'var(--color-error)' : undefined
    };

    return (
        <div style={containerStyles} className={className}>
            {/* Label */}
            {label && (
                <label style={{
                    display: 'block',
                    marginBottom: 'var(--spacing-sm)',
                    color: 'var(--color-text-primary)',
                    fontWeight: 'var(--weight-medium)',
                    fontSize: 'var(--font-sm)'
                }}>
                    {label}
                    {required && (
                        <span style={{
                            color: 'var(--color-error)',
                            marginLeft: 'var(--spacing-xs)'
                        }}>
                            *
                        </span>
                    )}
                </label>
            )}

            {/* Input Container */}
            <div style={{ position: 'relative' }}>
                {/* Icon */}
                {icon && (
                    <div style={{
                        position: 'absolute',
                        left: 'var(--spacing-md)',
                        top: '50%',
                        transform: 'translateY(-50%)',
                        color: 'var(--color-text-secondary)',
                        fontSize: 'var(--font-lg)',
                        pointerEvents: 'none',
                        zIndex: 1
                    }}>
                        {icon}
                    </div>
                )}

                {/* Input */}
                <input
                    type={type}
                    value={value}
                    onChange={(e) => onChange(e.target.value)}
                    placeholder={placeholder}
                    disabled={disabled}
                    readOnly={readOnly}
                    required={required}
                    maxLength={maxLength}
                    min={min}
                    max={max}
                    step={step}
                    className="anime-input"
                    style={inputStyles}
                />
            </div>

            {/* Error Message */}
            {error && (
                <div style={{
                    marginTop: 'var(--spacing-xs)',
                    color: 'var(--color-error)',
                    fontSize: 'var(--font-xs)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 'var(--spacing-xs)'
                }}>
                    <span>⚠️</span>
                    <span>{error}</span>
                </div>
            )}

            {/* Helper Text */}
            {helperText && !error && (
                <div style={{
                    marginTop: 'var(--spacing-xs)',
                    color: 'var(--color-text-light)',
                    fontSize: 'var(--font-xs)'
                }}>
                    {helperText}
                </div>
            )}
        </div>
    );
};

