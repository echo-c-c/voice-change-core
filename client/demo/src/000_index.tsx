import * as React from "react";
import { createRoot } from "react-dom/client";
import { library } from "@fortawesome/fontawesome-svg-core";
import { fas } from "@fortawesome/free-solid-svg-icons";
import { far } from "@fortawesome/free-regular-svg-icons";
import { fab } from "@fortawesome/free-brands-svg-icons";
import { ErrorInfo, useEffect, useMemo, useState } from "react";

import "./css/App.css";
import ErrorBoundary from "./001_provider/900_ErrorBoundary";
import { AppStateProvider } from "./001_provider/001_AppStateProvider";
import { AppRootProvider, useAppRoot } from "./001_provider/001_AppRootProvider";
import { AuthProvider, useAuth } from "./001_provider/002_AuthProvider";
import { useIndexedDB } from "@dannadori/voice-changer-client-js";
import { Demo } from "./components/demo/010_Demo";
import { useMessageBuilder } from "./hooks/useMessageBuilder";
import { removeDB as webDBRemove } from "@dannadori/voice-changer-js";
import { AuthFlow } from "./components/auth/AuthFlow";

library.add(fas, far, fab);

const container = document.getElementById("app")!;
const root = createRoot(container);

const App = () => {
    const { appGuiSettingState } = useAppRoot();
    const front = useMemo(() => {
        if (appGuiSettingState.appGuiSetting.type == "demo") {
            return <Demo></Demo>;
        } else {
            return <>unknown gui type. {appGuiSettingState.appGuiSetting.type}</>;
        }
    }, [appGuiSettingState.appGuiSetting.type]);

    return <>{front}</>;
};

const AppStateWrapper = () => {
    const { appGuiSettingState, getGUISetting } = useAppRoot();
    const { authState, checkAuth } = useAuth();
    const messageBuilderState = useMessageBuilder();
    const [authChecked, setAuthChecked] = useState(false);
    

    useMemo(() => {
        messageBuilderState.setMessage(__filename, "Problem", "\u5E94\u7528\u7A0B\u5E8F\u9047\u5230\u95EE\u9898");
        messageBuilderState.setMessage(__filename, "Problem-sub1", "\u6E05\u9664\u5E94\u7528\u7BA1\u7406\u7684\u4FE1\u606F\u53EF\u80FD\u4F1A\u6062\u590D");
        messageBuilderState.setMessage(__filename, "Problem-sub2", "\u70B9\u51FB\u4E0B\u9762\u7684\u6309\u94AE\u6765\u6E05\u9664\u4FE1\u606F");
        messageBuilderState.setMessage(__filename, "Problem-action1", "\u521D\u59CB\u5316\u5E94\u7528\u5E76\u6E05\u7406\u7F13\u5B58");
        messageBuilderState.setMessage(__filename, "Problem-action2", "\u4E0D\u521D\u59CB\u5316\u76F4\u63A5\u91CD\u65B0\u52A0\u8F7D");
    }, []);

    // エラーバウンダリー設定
    const [error, setError] = useState<{ error: Error; errorInfo: ErrorInfo | null; reason: any }>();
    const { removeDB } = useIndexedDB({ clientType: null });

    const errorComponent = useMemo(() => {
        const errorName = error?.error.name || "no error name";
        const errorMessage = error?.error.message || "no error message";
        const errorInfos = (error?.errorInfo?.componentStack || "no error stack").split("\n");
        const reasonMessage = (error?.reason || "no reason").toString();
        const reasonStack = (error?.reason?.stack || "no stack").split("\n") as string[];

        const onClearCacheClicked = async () => {
            await removeDB();
            await webDBRemove();
            location.reload();
        };
        const onReloadClicked = () => {
            location.reload();
        };
        return (
            <div className="error-container">
                <div className="top-error-message">{messageBuilderState.getMessage(__filename, "Problem")}</div>
                <div className="top-error-description">
                    <p> {messageBuilderState.getMessage(__filename, "Problem-sub1")}</p>
                    <p> {messageBuilderState.getMessage(__filename, "Problem-sub2")}</p>
                    <p>
                        <button onClick={onClearCacheClicked}>{messageBuilderState.getMessage(__filename, "Problem-action1")}</button>
                    </p>
                    <p>
                        <button onClick={onReloadClicked}>{messageBuilderState.getMessage(__filename, "Problem-action2")}</button>
                    </p>
                </div>
                <div className="error-detail">
                    <div className="error-name">{errorName}</div>
                    <div className="error-message">{errorMessage}</div>
                    <div className="error-info-container">
                        {errorInfos.map((x) => {
                            return (
                                <div className="error-info-line" key={x}>
                                    {x}
                                </div>
                            );
                        })}
                    </div>
                </div>
                <div className="error-detail">
                    <div className="error-name">{reasonMessage}</div>
                    <div className="error-message"></div>
                    <div className="error-info-container">
                        {reasonStack.map((x) => {
                            return (
                                <div className="error-info-line" key={x}>
                                    {x}
                                </div>
                            );
                        })}
                    </div>
                </div>
            </div>
        );
    }, [error]);

    const updateError = (error: Error, errorInfo: React.ErrorInfo | null, reason: any) => {
        setError({ error, errorInfo, reason });
    };

    useEffect(() => {
        const loadDefaultModelType = async () => {
            getGUISetting();
        };
        loadDefaultModelType();
    }, []);

    // ����ʱ�����Ȩ
    useEffect(() => {
        const initAuth = async () => {
            await checkAuth();
            setAuthChecked(true);
        };
        initAuth();
    }, []);

    // 等待GUI设置加载
    if (!appGuiSettingState.guiSettingLoaded) {
        return <div style={{ 
            display: 'flex', 
            justifyContent: 'center', 
            alignItems: 'center', 
            height: '100vh',
            fontSize: '18px'
        }}>������...</div>;
    }

    // �ȴ���Ȩ���
    if (!authChecked) {
        return <div style={{ 
            display: 'flex', 
            justifyContent: 'center', 
            alignItems: 'center', 
            height: '100vh',
            fontSize: '18px'
        }}>���ڼ����Ȩ...</div>;
    }

    // δ��Ȩ����ʾ��֤���̣���¼/ע��/�󶨣�
    if (!authState.isAuthenticated) {
        return <AuthFlow onAuthComplete={async () => {
            await checkAuth();
        }} />;
    }

    // 授权通过，显示主应用
    return (
        <ErrorBoundary fallback={errorComponent} onError={updateError}>
            <AppStateProvider>
                <App></App>
            </AppStateProvider>
        </ErrorBoundary>
    );
};

root.render(
    <AppRootProvider>
        <AuthProvider>
            <AppStateWrapper></AppStateWrapper>
        </AuthProvider>
    </AppRootProvider>,
);

