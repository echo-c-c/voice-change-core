/**
 * Anime Theme Configuration
 * 动漫风格主题配置 - 适合二次元和游戏玩家
 */

export const animeTheme = {
    colors: {
        // 主色 - 粉色系渐变
        primary: {
            light: '#FFA8C5',
            main: '#FF6B9D',
            dark: '#FF4081',
            gradient: 'linear-gradient(135deg, #FF6B9D 0%, #FFA8C5 100%)',
        },
        // 副色 - 蓝紫色渐变
        secondary: {
            light: '#A855F7',
            main: '#C471F5',
            dark: '#9333EA',
            gradient: 'linear-gradient(135deg, #C471F5 0%, #A855F7 100%)',
        },
        // 强调色 - 天蓝色
        accent: {
            light: '#7DD3FC',
            main: '#4FC3F7',
            dark: '#0EA5E9',
            gradient: 'linear-gradient(135deg, #4FC3F7 0%, #7DD3FC 100%)',
        },
        // 背景色
        background: {
            main: '#FFF5F7',
            secondary: '#F0F4FF',
            gradient: 'linear-gradient(135deg, #FFF5F7 0%, #F0F4FF 100%)',
            overlay: 'rgba(255, 255, 255, 0.9)',
        },
        // 卡片色
        card: {
            main: 'rgba(255, 255, 255, 0.85)',
            hover: 'rgba(255, 255, 255, 0.95)',
            gradient: 'linear-gradient(135deg, rgba(255, 255, 255, 0.85) 0%, rgba(255, 255, 255, 0.95) 100%)',
        },
        // 文字色
        text: {
            primary: '#2D3748',
            secondary: '#718096',
            light: '#A0AEC0',
            white: '#FFFFFF',
        },
        // 成功/错误/警告色
        status: {
            success: '#10B981',
            error: '#EF4444',
            warning: '#F59E0B',
            info: '#3B82F6',
        },
        // 阴影
        shadow: {
            small: '0 2px 8px rgba(255, 107, 157, 0.15)',
            medium: '0 4px 16px rgba(255, 107, 157, 0.2)',
            large: '0 8px 32px rgba(255, 107, 157, 0.25)',
            glow: '0 0 20px rgba(255, 107, 157, 0.4)',
        },
    },
    
    spacing: {
        xs: '4px',
        sm: '8px',
        md: '16px',
        lg: '24px',
        xl: '32px',
        xxl: '48px',
    },
    
    borderRadius: {
        sm: '8px',
        md: '12px',
        lg: '16px',
        xl: '20px',
        full: '9999px',
    },
    
    fontSize: {
        xs: '12px',
        sm: '14px',
        md: '16px',
        lg: '18px',
        xl: '20px',
        xxl: '24px',
        huge: '32px',
    },
    
    fontWeight: {
        light: 300,
        normal: 400,
        medium: 500,
        semibold: 600,
        bold: 700,
    },
    
    transitions: {
        fast: '150ms ease-in-out',
        normal: '300ms ease-in-out',
        slow: '500ms ease-in-out',
    },
    
    zIndex: {
        dropdown: 1000,
        sticky: 1020,
        fixed: 1030,
        modalBackdrop: 1040,
        modal: 1050,
        popover: 1060,
        tooltip: 1070,
    },
    
    breakpoints: {
        mobile: '640px',
        tablet: '768px',
        desktop: '1024px',
        wide: '1280px',
    },
};

export type AnimeTheme = typeof animeTheme;

// CSS变量生成函数
export const generateCSSVariables = (): string => {
    return `
        /* Colors - Primary */
        --color-primary-light: ${animeTheme.colors.primary.light};
        --color-primary-main: ${animeTheme.colors.primary.main};
        --color-primary-dark: ${animeTheme.colors.primary.dark};
        --gradient-primary: ${animeTheme.colors.primary.gradient};
        
        /* Colors - Secondary */
        --color-secondary-light: ${animeTheme.colors.secondary.light};
        --color-secondary-main: ${animeTheme.colors.secondary.main};
        --color-secondary-dark: ${animeTheme.colors.secondary.dark};
        --gradient-secondary: ${animeTheme.colors.secondary.gradient};
        
        /* Colors - Accent */
        --color-accent-light: ${animeTheme.colors.accent.light};
        --color-accent-main: ${animeTheme.colors.accent.main};
        --color-accent-dark: ${animeTheme.colors.accent.dark};
        --gradient-accent: ${animeTheme.colors.accent.gradient};
        
        /* Background */
        --color-bg-main: ${animeTheme.colors.background.main};
        --color-bg-secondary: ${animeTheme.colors.background.secondary};
        --gradient-bg: ${animeTheme.colors.background.gradient};
        --color-bg-overlay: ${animeTheme.colors.background.overlay};
        
        /* Card */
        --color-card-main: ${animeTheme.colors.card.main};
        --color-card-hover: ${animeTheme.colors.card.hover};
        --gradient-card: ${animeTheme.colors.card.gradient};
        
        /* Text */
        --color-text-primary: ${animeTheme.colors.text.primary};
        --color-text-secondary: ${animeTheme.colors.text.secondary};
        --color-text-light: ${animeTheme.colors.text.light};
        --color-text-white: ${animeTheme.colors.text.white};
        
        /* Status */
        --color-success: ${animeTheme.colors.status.success};
        --color-error: ${animeTheme.colors.status.error};
        --color-warning: ${animeTheme.colors.status.warning};
        --color-info: ${animeTheme.colors.status.info};
        
        /* Shadows */
        --shadow-small: ${animeTheme.colors.shadow.small};
        --shadow-medium: ${animeTheme.colors.shadow.medium};
        --shadow-large: ${animeTheme.colors.shadow.large};
        --shadow-glow: ${animeTheme.colors.shadow.glow};
        
        /* Spacing */
        --spacing-xs: ${animeTheme.spacing.xs};
        --spacing-sm: ${animeTheme.spacing.sm};
        --spacing-md: ${animeTheme.spacing.md};
        --spacing-lg: ${animeTheme.spacing.lg};
        --spacing-xl: ${animeTheme.spacing.xl};
        --spacing-xxl: ${animeTheme.spacing.xxl};
        
        /* Border Radius */
        --radius-sm: ${animeTheme.borderRadius.sm};
        --radius-md: ${animeTheme.borderRadius.md};
        --radius-lg: ${animeTheme.borderRadius.lg};
        --radius-xl: ${animeTheme.borderRadius.xl};
        --radius-full: ${animeTheme.borderRadius.full};
        
        /* Font Size */
        --font-xs: ${animeTheme.fontSize.xs};
        --font-sm: ${animeTheme.fontSize.sm};
        --font-md: ${animeTheme.fontSize.md};
        --font-lg: ${animeTheme.fontSize.lg};
        --font-xl: ${animeTheme.fontSize.xl};
        --font-xxl: ${animeTheme.fontSize.xxl};
        --font-huge: ${animeTheme.fontSize.huge};
        
        /* Font Weight */
        --weight-light: ${animeTheme.fontWeight.light};
        --weight-normal: ${animeTheme.fontWeight.normal};
        --weight-medium: ${animeTheme.fontWeight.medium};
        --weight-semibold: ${animeTheme.fontWeight.semibold};
        --weight-bold: ${animeTheme.fontWeight.bold};
        
        /* Transitions */
        --transition-fast: ${animeTheme.transitions.fast};
        --transition-normal: ${animeTheme.transitions.normal};
        --transition-slow: ${animeTheme.transitions.slow};
    `;
};

export default animeTheme;

