import React, { useMemo } from "react";
import { GuiStateProvider } from "./001_GuiStateProvider";
import { Dialogs } from "./900_Dialogs";
import { Dialogs2 } from "./910_Dialogs2";
import { useAuth } from "../../001_provider/002_AuthProvider";
import { MainLayout } from "../../layouts/MainLayout";
import { useAppRoot } from "../../001_provider/001_AppRootProvider";
import { useAppState } from "../../001_provider/001_AppStateProvider";

export const Demo = () => {
    const { authState } = useAuth();
    const { appGuiSettingState } = useAppRoot();
    const { serverSetting } = useAppState();

    // 二次授权验证
    if (!authState.isAuthenticated) {
        return (
            <div style={{
                display: 'flex',
                justifyContent: 'center',
                alignItems: 'center',
                height: '100vh',
                fontSize: '18px',
                flexDirection: 'column',
                gap: '20px'
            }}>
                <div>未授权访问</div>
                <div style={{ fontSize: '14px', color: '#666' }}>
                    请返回登录页面进行授权
                </div>
            </div>
        );
    }

    // 从配置中获取参数
    const configAreaOptions = useMemo(() => {
        const componentSettings = appGuiSettingState.appGuiSetting.front.modelSlotControl;
        if (!componentSettings || componentSettings.length === 0) {
            return { detectors: [], inputChunkNums: [] };
        }

        const configComponent = componentSettings.find(x => x.name === "configArea");
        if (configComponent && configComponent.options) {
            return {
                detectors: configComponent.options.detectors || [],
                inputChunkNums: configComponent.options.inputChunkNums || []
            };
        }

        return { detectors: [], inputChunkNums: [] };
    }, [appGuiSettingState.appGuiSetting.front.modelSlotControl]);

    // 从配置中获取HeaderArea参数
    const headerAreaOptions = useMemo(() => {
        const componentSettings = appGuiSettingState.appGuiSetting.front.modelSlotControl;
        if (!componentSettings || componentSettings.length === 0) {
            return { mainTitle: "Voice Changer", subTitle: "Client" };
        }

        const headerComponent = componentSettings.find(x => x.name === "headerArea");
        if (headerComponent && headerComponent.options) {
            return {
                mainTitle: headerComponent.options.mainTitle || "Voice Changer",
                subTitle: headerComponent.options.subTitle || "Client"
            };
        }

        return { mainTitle: "Voice Changer", subTitle: "Client" };
    }, [appGuiSettingState.appGuiSetting.front.modelSlotControl]);

    return (
        <GuiStateProvider>
            <div className="main-body">
                <Dialogs2 />
                <Dialogs />
                <MainLayout
                    headerProps={headerAreaOptions}
                    detectors={configAreaOptions.detectors}
                    inputChunkNums={configAreaOptions.inputChunkNums}
                />
            </div>
        </GuiStateProvider>
    );
};
