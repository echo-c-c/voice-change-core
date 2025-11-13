import React from "react";
import { useAppState } from "../001_provider/001_AppStateProvider";
import { useGuiState } from "./demo/001_GuiStateProvider";
import "../styles/modernTheme.css";

export const FloatingControlPanel: React.FC = () => {
    const { serverSetting, start, stop, initialized } = useAppState();
    const guiState = useGuiState();

    // 如果尚未初始化，则不渲染控件以避免空指针
    if (!initialized) {
        return null;
    }

    const isStarted = guiState.isConverting;
    const isPassThrough = serverSetting.serverSetting.passThrough;

    const handleToggleStart = async () => {
        if (serverSetting.serverSetting.enableServerAudio == 0) {
            // 客户端音频模式
            if (isStarted) {
                guiState.setIsConverting(false);
                await stop();
            } else {
                guiState.setIsConverting(true);
                await start();
            }
        } else {
            // 服务器音频模式
            if (isStarted) {
                guiState.setIsConverting(false);
                serverSetting.updateServerSettings({ ...serverSetting.serverSetting, serverAudioStated: 0 });
            } else {
                guiState.setIsConverting(true);
                serverSetting.updateServerSettings({ ...serverSetting.serverSetting, serverAudioStated: 1 });
            }
        }
    };

    const handleTogglePassThrough = async () => {
        serverSetting.updateServerSettings({ ...serverSetting.serverSetting, passThrough: !isPassThrough });
    };

    return (
        <div
            style={{
                position: "fixed",
                right: "24px",
                bottom: "24px",
                zIndex: 2147483647,
                background: "#2D2D2D",
                border: "1px solid #3A3A3A",
                borderRadius: "8px",
                padding: "16px",
                boxShadow: "0 4px 12px rgba(0, 0, 0, 0.5)",
                minWidth: "200px",
                animation: "fadeIn 200ms ease-out"
            }}
        >
            {/* 标题 */}
            <div
                style={{
                    fontSize: "16px",
                    fontWeight: "600",
                    color: "#E5E5E5",
                    marginBottom: "16px",
                    paddingBottom: "12px",
                    borderBottom: "1px solid #3A3A3A",
                    display: "flex",
                    alignItems: "center",
                    gap: "8px"
                }}
            >
                <span>🎛️</span>
                <span>快速控制</span>
            </div>

            {/* 控制按钮区 */}
            <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
                {/* 启动/停止按钮 */}
                <button
                    onClick={handleToggleStart}
                    className={`vc-btn ${isStarted ? "vc-btn-danger" : "vc-btn-primary"}`}
                    style={{
                        width: "100%",
                        padding: "12px 16px",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        gap: "8px"
                    }}
                >
                    <span style={{ fontSize: "18px" }}>{isStarted ? "⏸️" : "▶️"}</span>
                    <span>{isStarted ? "停止" : "启动"}</span>
                </button>

                {/* 直出按钮 */}
                <button
                    onClick={handleTogglePassThrough}
                    className={`vc-btn ${isPassThrough ? "vc-btn-success" : "vc-btn-secondary"}`}
                    style={{
                        width: "100%",
                        padding: "12px 16px",
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        gap: "8px"
                    }}
                >
                    <span style={{ fontSize: "18px" }}>🔊</span>
                    <span>{isPassThrough ? "直出已开启" : "开启直出"}</span>
                </button>
            </div>

            {/* 状态指示 */}
            <div
                style={{
                    marginTop: "16px",
                    paddingTop: "12px",
                    borderTop: "1px solid #3A3A3A",
                    fontSize: "12px",
                    color: "#A0A0A0",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    gap: "6px"
                }}
            >
                <div
                    style={{
                        width: "8px",
                        height: "8px",
                        borderRadius: "50%",
                        background: isStarted ? "#10B981" : "#606060",
                        boxShadow: isStarted ? "0 0 8px rgba(16, 185, 129, 0.6)" : "none",
                        animation: isStarted ? "pulse 2s ease-in-out infinite" : "none"
                    }}
                />
                <span>{isStarted ? "运行中" : "已停止"}</span>
            </div>
        </div>
    );
};
