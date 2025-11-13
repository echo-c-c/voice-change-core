import React from "react";
import "../styles/layoutStyles.css";

export type PageType = "voices" | "settings" | "selfcheck";

export interface SidebarLayoutProps {
    currentPage: PageType;
    onPageChange: (page: PageType) => void;
}

interface MenuItem {
    id: PageType;
    icon: string;
    text: string;
}

const menuItems: MenuItem[] = [
    {
        id: "voices",
        icon: "🎤",
        text: "我的声音"
    },
    {
        id: "settings",
        icon: "⚙️",
        text: "设置"
    },
    {
        id: "selfcheck",
        icon: "🩺",
        text: "模型自检"
    }
];

export const SidebarLayout: React.FC<SidebarLayoutProps> = ({ currentPage, onPageChange }) => {
    return (
        <div className="sidebar-layout">
            {menuItems.map((item) => (
                <div
                    key={item.id}
                    className={`sidebar-menu-item ${currentPage === item.id ? "active" : ""}`}
                    onClick={() => onPageChange(item.id)}
                >
                    <span className="icon">{item.icon}</span>
                    <span className="text">{item.text}</span>
                </div>
            ))}
        </div>
    );
};
