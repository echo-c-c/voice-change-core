/**
 * AnimeSelect - 自定义下拉选择组件
 * 使用深蓝/紫色主题
 */
import React, { CSSProperties, ReactNode, useState, useRef, useEffect } from 'react';
import '../../styles/animeSelectStyles.css';

export interface AnimeSelectOption {
    value: string | number;
    label: string;
    disabled?: boolean;
}

export interface AnimeSelectProps {
    value: string | number;
    options: AnimeSelectOption[];
    onChange: (value: string | number) => void;
    placeholder?: string;
    disabled?: boolean;
    label?: string;
    error?: string;
    helperText?: string;
    fullWidth?: boolean;
    className?: string;
    style?: CSSProperties;
}

export const AnimeSelect: React.FC<AnimeSelectProps> = ({
    value,
    options,
    onChange,
    placeholder = '请选择',
    disabled = false,
    label,
    error,
    helperText,
    fullWidth = false,
    className = '',
    style = {}
}) => {
    const [isOpen, setIsOpen] = useState(false);
    const [highlightedIndex, setHighlightedIndex] = useState(-1);
    const containerRef = useRef<HTMLDivElement>(null);
    const optionsRef = useRef<HTMLDivElement>(null);

    // 获取当前选中项的label
    const selectedOption = options.find(opt => opt.value === value);
    const displayText = selectedOption ? selectedOption.label : placeholder;

    // 点击外部关闭下拉框
    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
                setIsOpen(false);
                setHighlightedIndex(-1);
            }
        };

        if (isOpen) {
            document.addEventListener('mousedown', handleClickOutside);
        }

        return () => {
            document.removeEventListener('mousedown', handleClickOutside);
        };
    }, [isOpen]);

    // 键盘导航
    useEffect(() => {
        const handleKeyDown = (event: KeyboardEvent) => {
            if (!isOpen) return;

            const availableOptions = options.filter(opt => !opt.disabled);
            const currentIndex = highlightedIndex === -1
                ? availableOptions.findIndex(opt => opt.value === value)
                : highlightedIndex;

            switch (event.key) {
                case 'ArrowDown':
                    event.preventDefault();
                    const nextIndex = currentIndex < availableOptions.length - 1 ? currentIndex + 1 : 0;
                    setHighlightedIndex(nextIndex);
                    scrollToOption(nextIndex);
                    break;

                case 'ArrowUp':
                    event.preventDefault();
                    const prevIndex = currentIndex > 0 ? currentIndex - 1 : availableOptions.length - 1;
                    setHighlightedIndex(prevIndex);
                    scrollToOption(prevIndex);
                    break;

                case 'Enter':
                    event.preventDefault();
                    if (highlightedIndex >= 0 && highlightedIndex < availableOptions.length) {
                        handleOptionClick(availableOptions[highlightedIndex].value);
                    }
                    break;

                case 'Escape':
                    event.preventDefault();
                    setIsOpen(false);
                    setHighlightedIndex(-1);
                    break;
            }
        };

        if (isOpen) {
            document.addEventListener('keydown', handleKeyDown);
        }

        return () => {
            document.removeEventListener('keydown', handleKeyDown);
        };
    }, [isOpen, highlightedIndex, options, value]);

    // 滚动到高亮选项
    const scrollToOption = (index: number) => {
        if (optionsRef.current) {
            const optionElements = optionsRef.current.querySelectorAll('.anime-select-option');
            const targetOption = optionElements[index] as HTMLElement;
            if (targetOption) {
                targetOption.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
            }
        }
    };

    // 切换下拉框
    const handleToggle = () => {
        if (disabled) return;
        setIsOpen(!isOpen);
        if (!isOpen) {
            // 打开时高亮当前选中项
            const currentIndex = options.findIndex(opt => opt.value === value);
            setHighlightedIndex(currentIndex);
        } else {
            setHighlightedIndex(-1);
        }
    };

    // 选择选项
    const handleOptionClick = (optionValue: string | number) => {
        onChange(optionValue);
        setIsOpen(false);
        setHighlightedIndex(-1);
    };

    // 容器样式
    const containerStyles: CSSProperties = {
        width: fullWidth ? '100%' : 'auto',
        ...style
    };

    return (
        <div
            ref={containerRef}
            style={containerStyles}
            className={`anime-select-container ${className}`}
        >
            {/* Label */}
            {label && (
                <label className="anime-select-label">
                    {label}
                </label>
            )}

            {/* Select Control */}
            <div
                className={`anime-select-control ${isOpen ? 'anime-select-control-open' : ''} ${disabled ? 'anime-select-control-disabled' : ''} ${error ? 'anime-select-control-error' : ''}`}
                onClick={handleToggle}
            >
                <div className="anime-select-value">
                    {displayText}
                </div>
                <div className={`anime-select-arrow ${isOpen ? 'anime-select-arrow-open' : ''}`}>
                    <svg width="12" height="8" viewBox="0 0 12 8" fill="currentColor">
                        <path d="M1 1L6 6L11 1" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                </div>
            </div>

            {/* Options Dropdown */}
            {isOpen && !disabled && (
                <div ref={optionsRef} className="anime-select-dropdown">
                    {options.map((option, index) => {
                        const isSelected = option.value === value;
                        const isHighlighted = index === highlightedIndex;
                        const isDisabled = option.disabled || false;

                        return (
                            <div
                                key={option.value}
                                className={`anime-select-option
                                    ${isSelected ? 'anime-select-option-selected' : ''}
                                    ${isHighlighted ? 'anime-select-option-highlighted' : ''}
                                    ${isDisabled ? 'anime-select-option-disabled' : ''}
                                `}
                                onClick={() => !isDisabled && handleOptionClick(option.value)}
                                onMouseEnter={() => !isDisabled && setHighlightedIndex(index)}
                            >
                                {option.label}
                            </div>
                        );
                    })}
                </div>
            )}

            {/* Error Message */}
            {error && (
                <div className="anime-select-error">
                    <span>⚠️</span>
                    <span>{error}</span>
                </div>
            )}

            {/* Helper Text */}
            {helperText && !error && (
                <div className="anime-select-helper">
                    {helperText}
                </div>
            )}
        </div>
    );
};
