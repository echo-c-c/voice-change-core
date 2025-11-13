import React, { useState } from "react";
import { HeaderArea, HeaderAreaProps } from "../components/demo/components2/001_HeaderArea";
import { SidebarLayout, PageType } from "./SidebarLayout";
import { MyVoicesPage } from "../pages/MyVoicesPage";
import { SettingsPage } from "../pages/SettingsPage";
import { ModelSelfCheckPage } from "../pages/ModelSelfCheckPage";
import { ModelIndicator } from "../components/ModelIndicator";
import { FloatingControlPanel } from "../components/FloatingControlPanel";
import { useGuiState } from "../components/demo/001_GuiStateProvider";
import "../styles/layoutStyles.css";

export interface MainLayoutProps {
    headerProps: HeaderAreaProps;
    detectors: string[];
    inputChunkNums: number[];
}

export const MainLayout: React.FC<MainLayoutProps> = ({ headerProps, detectors, inputChunkNums }) => {
    // 使用GuiState管理当前页面
    const guiState = useGuiState();
    const currentPage = guiState.currentPage || "voices";

    const handlePageChange = (page: PageType) => {
        guiState.setCurrentPage(page);
    };

    return (
        <div className="main-layout">
            {/* 顶部 HeaderArea */}
            <HeaderArea {...headerProps} />

            {/* 主内容区 */}
            <div className="main-content-wrapper">
                {/* 左侧边栏 */}
                <SidebarLayout currentPage={currentPage} onPageChange={handlePageChange} />

                {/* 中间内容区域 */}
                <div className="content-area">
                    {currentPage === "voices" && <MyVoicesPage />}
                    {currentPage === "settings" && (
                        <SettingsPage detectors={detectors} inputChunkNums={inputChunkNums} />
                    )}
                    {currentPage === "selfcheck" && <ModelSelfCheckPage />}
                </div>
            </div>

            {/* 左下角模型指示器 */}
            <ModelIndicator />

            {/* 右下角快速控制（全局挂载，最高层） */}
            <FloatingControlPanel />
        </div>
    );
};
