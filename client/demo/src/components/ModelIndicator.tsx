import React, { useEffect, useMemo } from "react";
import { useAppState } from "../001_provider/001_AppStateProvider";
import { useAppRoot } from "../001_provider/001_AppRootProvider";
import "../styles/layoutStyles.css";

export const ModelIndicator: React.FC = () => {
    const { serverSetting, volume, bufferingTime, performance, webInfoState, webEdition } = useAppState();
    const { appGuiSettingState } = useAppRoot();

    // 获取当前选中的模型
    const selected = useMemo(() => {
        if (webEdition) {
            return webInfoState.webModelslot;
        }

        if (serverSetting.serverSetting.modelSlotIndex == undefined) {
            return null;
        } else if (serverSetting.serverSetting.modelSlotIndex == "Beatrice-JVS") {
            const beatriceJVS = serverSetting.serverSetting.modelSlots.find((v) => v.slotIndex == "Beatrice-JVS");
            return beatriceJVS || null;
        } else {
            return serverSetting.serverSetting.modelSlots[serverSetting.serverSetting.modelSlotIndex] || null;
        }
    }, [serverSetting.serverSetting.modelSlotIndex, serverSetting.serverSetting.modelSlots, webEdition, webInfoState.webModelslot]);

    // 更新实时状态显示
    useEffect(() => {
        const volElem = document.getElementById("indicator-vol");
        const bufElem = document.getElementById("indicator-buf");
        const resElem = document.getElementById("indicator-res");

        if (!volElem || !bufElem || !resElem) {
            return;
        }

        volElem.innerText = volume.toFixed(2);
        bufElem.innerText = bufferingTime.toString();

        if (webEdition) {
            resElem.innerText = webInfoState.responseTimeInfo.responseTime.toString() ?? "0";
        } else {
            resElem.innerText = performance.responseTime.toString();
        }
    }, [volume, bufferingTime, performance, webInfoState.responseTimeInfo, webEdition]);

    // 如果没有选中模型，不显示指示器
    if (!selected) {
        return null;
    }

    // 获取模型图标
    const getModelIcon = () => {
        if (webEdition) {
            return selected.iconFile;
        }

        const modelDir =
            serverSetting.serverSetting.modelSlotIndex == "Beatrice-JVS"
                ? "model_dir_static"
                : serverSetting.serverSetting.voiceChangerParams.model_dir;

        if (selected.iconFile && selected.iconFile.length > 0) {
            return `${modelDir}/${selected.slotIndex}/${selected.iconFile.split(/[\/\\]/).pop()}`;
        }

        return "./assets/icons/human.png";
    };

    const icon = getModelIcon();

    return (
        <div className="model-indicator">
            <img
                src={icon}
                alt={selected.name}
                className="model-avatar"
            />
            <div className="model-info">
                <div className="model-name" title={selected.name}>
                    {selected.name}
                </div>
                <div className="model-type">{selected.voiceChangerType}</div>
                <div className="model-status">
                    <span>
                        vol: <span id="indicator-vol">0.00</span>
                    </span>
                    <span>
                        buf: <span id="indicator-buf">0</span>ms
                    </span>
                    <span>
                        res: <span id="indicator-res">0</span>ms
                    </span>
                </div>
            </div>
        </div>
    );
};
