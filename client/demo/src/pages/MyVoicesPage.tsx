import React, { useMemo, useEffect } from 'react';
import { useAppState } from "../001_provider/001_AppStateProvider";
import { useGuiState } from "../components/demo/001_GuiStateProvider";
import { useMessageBuilder } from "../hooks/useMessageBuilder";
import "../styles/layoutStyles.css";

export const MyVoicesPage: React.FC = () => {
    const { serverSetting, getInfo, webEdition } = useAppState();
    const guiState = useGuiState();
    const messageBuilderState = useMessageBuilder();
    useMemo(() => {
        messageBuilderState.setMessage(__filename, "edit", "\u7F16\u8F91");
        messageBuilderState.setMessage(__filename, "myVoices", "\u6211\u7684\u58F0\u97F3");
        messageBuilderState.setMessage(__filename, "uploadModel", "\u4E0A\u4F20\u6A21\u578B");
        messageBuilderState.setMessage(__filename, "noModels", "\u6682\u65E0\u6A21\u578B");
        messageBuilderState.setMessage(__filename, "noModelsDesc", "\u8BF7\u5148\u4E0A\u4F20\u6A21\u578B\u540E\u518D\u5F00\u59CB\u4F7F\u7528");
    }, []);

    useEffect(() => {
        getInfo();
    }, []);

    // render model tiles
    const modelTiles = useMemo(() => {
        if (!serverSetting.serverSetting.modelSlots) {
            return [] as JSX.Element[];
        }

        const modelSlots = serverSetting.serverSetting.modelSlots;

        return modelSlots
            .map((x, index) => {
                if (!x.modelFile || x.modelFile.length == 0) {
                    return null;
                }

                const tileContainerClass =
                    x.slotIndex == serverSetting.serverSetting.modelSlotIndex
                        ? "model-slot-tile-container-selected"
                        : "model-slot-tile-container";

                const name = x.name.length > 8 ? x.name.substring(0, 7) + "..." : x.name;

                const modelDir =
                    x.slotIndex == "Beatrice-JVS"
                        ? "model_dir_static"
                        : serverSetting.serverSetting.voiceChangerParams.model_dir;
                const icon =
                    x.iconFile.length > 0
                        ? modelDir + "/" + x.slotIndex + "/" + x.iconFile.split(/[\/\\]/).pop()
                        : "./assets/icons/human.png";

                const iconElem =
                    x.iconFile.length > 0 ? (
                        <>
                            <img className="model-slot-tile-icon" src={icon} alt={x.name} />
                            <div className="model-slot-tile-vctype">{x.voiceChangerType}</div>
                        </>
                    ) : (
                        <>
                            <div className="model-slot-tile-icon-no-entry">无图片</div>
                            <div className="model-slot-tile-vctype">{x.voiceChangerType}</div>
                        </>
                    );

                const clickAction = async () => {
                    // @ts-ignore
                    const dummyModelSlotIndex = Math.floor(Date.now() / 1000) * 1000 + x.slotIndex;
                    await serverSetting.updateServerSettings({
                        ...serverSetting.serverSetting,
                        modelSlotIndex: dummyModelSlotIndex,
                    });
                    setTimeout(() => {
                        getInfo();
                    }, 1000 * 2);
                };

                return (
                    <div key={index} className={tileContainerClass} onClick={clickAction}>
                        <div className="model-slot-tile-icon-div">{iconElem}</div>
                        <div className="model-slot-tile-dscription">{name}</div>
                    </div>
                );
            })
            .filter((x) => x != null) as JSX.Element[];
    }, [serverSetting.serverSetting.modelSlots, serverSetting.serverSetting.modelSlotIndex]);

    // open model manager dialog
    const onModelSlotEditClicked = () => {
        guiState.stateControls.showModelSlotManagerCheckbox.updateState(true);
    };

    // Web edition does not show this page
    if (webEdition) {
        return (
            <div className="page-container">
                <div className="empty-state">
                    <div className="empty-icon">[MIC]</div>
                    <div className="empty-title">Web\u7248\u672C</div>
                    <div className="empty-description">Web\u7248\u672C\u6A21\u578B\u5DF2\u9884\u52A0\u8F7D\uFF0C\u65E0\u9700\u7BA1\u7406</div>
                </div>
            </div>
        );
    }

    return (
        <div className="page-container">
            {/* header */}
            <div className="page-header">
                <h2>{messageBuilderState.getMessage(__filename, "myVoices")}</h2>
                <div className="actions">
                    <div className="model-slot-button modern-button" onClick={onModelSlotEditClicked}>
                        {messageBuilderState.getMessage(__filename, "edit")}
                    </div>
                </div>
            </div>

            {/* model grid */}
            {modelTiles.length > 0 ? (
                <div className="model-grid">{modelTiles}</div>
            ) : (
                <div className="empty-state">
                    <div className="empty-icon">📦</div>
                    <div className="empty-title">{messageBuilderState.getMessage(__filename, "noModels")}</div>
                    <div className="empty-description">
                        {messageBuilderState.getMessage(__filename, "noModelsDesc")}
                    </div>
                    <div className="modern-button" onClick={onModelSlotEditClicked} style={{ marginTop: "20px" }}>
                        {messageBuilderState.getMessage(__filename, "uploadModel")}
                    </div>
                </div>
            )}
        </div>
    );
};



