import React, { useEffect, useMemo, useState } from "react";
import { useAppState } from "../001_provider/001_AppStateProvider";
import { useGuiState } from "../components/demo/001_GuiStateProvider";
import { useMessageBuilder } from "../hooks/useMessageBuilder";
import { OnnxExporterInfo } from "@dannadori/voice-changer-client-js";
import { useAppRoot } from "../001_provider/001_AppRootProvider";
import "../styles/layoutStyles.css";

// 导入所有配置子组件
import { TuningArea } from "../components/demo/components2/101-1_TuningArea";
import { IndexArea } from "../components/demo/components2/101-2_IndexArea";
import { SpeakerArea } from "../components/demo/components2/101-3_SpeakerArea";
import { F0FactorArea } from "../components/demo/components2/101-4_F0FactorArea";
import { SoVitsSVC40SettingArea } from "../components/demo/components2/101-5_so-vits-svc40SettingArea";
import { DDSPSVC30SettingArea } from "../components/demo/components2/101-6_ddsp-svc30SettingArea";
import { DiffusionSVCSettingArea } from "../components/demo/components2/101-7_diffusion-svcSettingArea";
import { WebEditionSettingArea } from "../components/demo/components2/101-8_web-editionSettingArea";
import { QualityArea } from "../components/demo/components2/102-1_QualityArea";
import { ConvertArea } from "../components/demo/components2/102-2_ConvertArea";
import { DeviceArea } from "../components/demo/components2/102-3_DeviceArea";
import { RecorderArea } from "../components/demo/components2/102-4_RecorderArea";
import { MoreActionArea } from "../components/demo/components2/102-5_MoreActionArea";

export interface SettingsPageProps {
    detectors: string[];
    inputChunkNums: number[];
}

export const SettingsPage: React.FC<SettingsPageProps> = ({ detectors, inputChunkNums }) => {
    const { appGuiSettingState } = useAppRoot();
    const { serverSetting, initializedRef, setting, setVoiceChangerClientSetting, start, stop, webInfoState } =
        useAppState();
    const guiState = useGuiState();
    const messageBuilderState = useMessageBuilder();
    const webEdition = appGuiSettingState.edition.indexOf("web") >= 0;
    const { beatriceJVSSpeakerId } = useGuiState();

    useMemo(() => {
        messageBuilderState.setMessage(__filename, "export_to_onnx", "导出ONNX");
        messageBuilderState.setMessage(__filename, "save_default", "保存设置");
        messageBuilderState.setMessage(__filename, "alert_onnx", "变声进行中无法导出ONNX");
        messageBuilderState.setMessage(__filename, "audioControl", "音频控制");
        messageBuilderState.setMessage(__filename, "voiceAdjust", "音色调整");
        messageBuilderState.setMessage(__filename, "qualityControl", "质量控制");
        messageBuilderState.setMessage(__filename, "convertSettings", "转换设置");
        messageBuilderState.setMessage(__filename, "deviceSettings", "设备设置");
        messageBuilderState.setMessage(__filename, "recorder", "录音");
        messageBuilderState.setMessage(__filename, "moreActions", "更多操作");
    }, []);

    const selected = useMemo(() => {
        if (webEdition) {
            return webInfoState.webModelslot;
        }
        if (serverSetting.serverSetting.modelSlotIndex == undefined) {
            return;
        } else if (serverSetting.serverSetting.modelSlotIndex == "Beatrice-JVS") {
            const beatriceJVS = serverSetting.serverSetting.modelSlots.find((v) => v.slotIndex == "Beatrice-JVS");
            return beatriceJVS;
        } else {
            return serverSetting.serverSetting.modelSlots[serverSetting.serverSetting.modelSlotIndex];
        }
    }, [serverSetting.serverSetting.modelSlotIndex, serverSetting.serverSetting.modelSlots, webEdition]);

    const [startWithAudioContextCreate, setStartWithAudioContextCreate] = useState<boolean>(false);
    useEffect(() => {
        if (!startWithAudioContextCreate) {
            return;
        }
        guiState.setIsConverting(true);
        start();
    }, [startWithAudioContextCreate]);

    // Start/Stop 控制
    const startControl = useMemo(() => {
        const onStartClicked = async () => {
            if (serverSetting.serverSetting.enableServerAudio == 0) {
                if (!initializedRef.current) {
                    while (true) {
                        await new Promise<void>((resolve) => {
                            setTimeout(resolve, 500);
                        });
                        if (initializedRef.current) {
                            break;
                        }
                    }
                    setStartWithAudioContextCreate(true);
                } else {
                    guiState.setIsConverting(true);
                    await start();
                }
            } else {
                serverSetting.updateServerSettings({ ...serverSetting.serverSetting, serverAudioStated: 1 });
                guiState.setIsConverting(true);
            }
        };
        const onStopClicked = async () => {
            if (serverSetting.serverSetting.enableServerAudio == 0) {
                guiState.setIsConverting(false);
                await stop();
            } else {
                guiState.setIsConverting(false);
                serverSetting.updateServerSettings({ ...serverSetting.serverSetting, serverAudioStated: 0 });
            }
        };
        const onPassThroughClicked = async () => {
            if (serverSetting.serverSetting.passThrough == false) {
                if (setting.voiceChangerClientSetting.passThroughConfirmationSkip) {
                    serverSetting.updateServerSettings({ ...serverSetting.serverSetting, passThrough: true });
                    guiState.stateControls.showEnablePassThroughDialogCheckbox.updateState(false);
                } else {
                    guiState.stateControls.showEnablePassThroughDialogCheckbox.updateState(true);
                }
            } else {
                serverSetting.updateServerSettings({ ...serverSetting.serverSetting, passThrough: false });
            }
        };
        const startClassName = guiState.isConverting
            ? "character-area-control-button-active"
            : "character-area-control-button-stanby";
        const stopClassName = guiState.isConverting
            ? "character-area-control-button-stanby"
            : "character-area-control-button-active";
        const passThruClassName =
            serverSetting.serverSetting.passThrough == false
                ? "character-area-control-passthru-button-stanby"
                : "character-area-control-passthru-button-active blinking";

        if (webEdition && webInfoState.webModelLoadingState != "ready") {
            if (webInfoState.webModelLoadingState == "none" || webInfoState.webModelLoadingState == "loading") {
                return (
                    <div className="character-area-control">
                        <div className="character-area-control-title">wait...</div>
                        <div className="character-area-control-field">
                            <div className="character-area-text blink">{webInfoState.webModelLoadingState}..</div>
                            <div className="character-area-text">
                                pre:{Math.floor(webInfoState.progressLoadPreprocess * 100)}%, model:{" "}
                                {Math.floor(webInfoState.progressLoadVCModel * 100)}%
                            </div>
                        </div>
                    </div>
                );
            } else if (webInfoState.webModelLoadingState == "warmup") {
                return (
                    <div className="character-area-control">
                        <div className="character-area-control-title">wait...</div>
                        <div className="character-area-control-field">
                            <div className="character-area-text blink">{webInfoState.webModelLoadingState}..</div>
                            <div className="character-area-text">
                                warm up:{Math.floor(webInfoState.progressWarmup * 100)}%
                            </div>
                        </div>
                    </div>
                );
            } else {
                throw new Error("invalid webModelLoadingState");
            }
        } else {
            if (webEdition) {
                return (
                    <div className="character-area-control">
                        <div className="character-area-control-buttons">
                            <div onClick={onStartClicked} className={startClassName}>
                                启动
                            </div>
                            <div onClick={onStopClicked} className={stopClassName}>
                                停止
                            </div>
                        </div>
                    </div>
                );
            } else {
                return (
                    <div className="character-area-control">
                        <div className="character-area-control-buttons">
                            <div onClick={onStartClicked} className={startClassName}>
                                启动
                            </div>
                            <div onClick={onStopClicked} className={stopClassName}>
                                停止
                            </div>

                            <div onClick={onPassThroughClicked} className={passThruClassName}>
                                直通
                            </div>
                        </div>
            {/* 鎮诞蹇€熸帶鍒?*/}
        </div>
    );
}
        }
    }, [
        guiState.isConverting,
        start,
        stop,
        serverSetting.serverSetting,
        serverSetting.updateServerSettings,
        webInfoState.progressLoadPreprocess,
        webInfoState.progressLoadVCModel,
        webInfoState.progressWarmup,
        webInfoState.webModelLoadingState,
    ]);

    // 增益控制
    const gainControl = useMemo(() => {
        const currentInputGain =
            serverSetting.serverSetting.enableServerAudio == 0
                ? setting.voiceChangerClientSetting.inputGain
                : serverSetting.serverSetting.serverInputAudioGain;
        const inputValueUpdatedAction =
            serverSetting.serverSetting.enableServerAudio == 0
                ? async (val: number) => {
                      await setVoiceChangerClientSetting({ ...setting.voiceChangerClientSetting, inputGain: val });
                  }
                : async (val: number) => {
                      await serverSetting.updateServerSettings({
                          ...serverSetting.serverSetting,
                          serverInputAudioGain: val,
                      });
                  };

        const currentOutputGain =
            serverSetting.serverSetting.enableServerAudio == 0
                ? setting.voiceChangerClientSetting.outputGain
                : serverSetting.serverSetting.serverOutputAudioGain;
        const outputValueUpdatedAction =
            serverSetting.serverSetting.enableServerAudio == 0
                ? async (val: number) => {
                      await setVoiceChangerClientSetting({ ...setting.voiceChangerClientSetting, outputGain: val });
                  }
                : async (val: number) => {
                      await serverSetting.updateServerSettings({
                          ...serverSetting.serverSetting,
                          serverOutputAudioGain: val,
                      });
                  };

        return (
            <div className="character-area-control">
                <div className="character-area-control-title">增益</div>
                <div className="character-area-control-field">
                    <div className="character-area-slider-control">
                        <span className="character-area-slider-control-kind">in</span>
                        <span className="character-area-slider-control-slider">
                            <input
                                type="range"
                                min="0.1"
                                max="10.0"
                                step="0.1"
                                value={currentInputGain}
                                onChange={(e) => {
                                    inputValueUpdatedAction(Number(e.target.value));
                                }}
                            ></input>
                        </span>
                        <span className="character-area-slider-control-val">{currentInputGain}</span>
                    </div>

                    <div className="character-area-slider-control">
                        <span className="character-area-slider-control-kind">out</span>
                        <span className="character-area-slider-control-slider">
                            <input
                                type="range"
                                min="0.1"
                                max="10.0"
                                step="0.1"
                                value={currentOutputGain}
                                onChange={(e) => {
                                    outputValueUpdatedAction(Number(e.target.value));
                                }}
                            ></input>
                        </span>
                        <span className="character-area-slider-control-val">{currentOutputGain}</span>
                    </div>
                </div>
            </div>
        );
    }, [serverSetting.serverSetting, setting, setVoiceChangerClientSetting, serverSetting.updateServerSettings]);

    // 模型操作按钮
    const modelSlotControl = useMemo(() => {
        if (!selected) {
            return <></>;
        }
        if (webEdition) {
            return <></>;
        }
        const onUpdateDefaultClicked = async () => {
            await serverSetting.updateModelDefault();
        };

        const onnxExportButtonAction = async () => {
            if (guiState.isConverting) {
                alert(messageBuilderState.getMessage(__filename, "alert_onnx"));
                return;
            }

            document.getElementById("dialog")?.classList.add("dialog-container-show");
            guiState.stateControls.showWaitingCheckbox.updateState(true);
            const res = (await serverSetting.getOnnx()) as OnnxExporterInfo;
            const a = document.createElement("a");
            a.href = res.path;
            a.download = res.filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            guiState.stateControls.showWaitingCheckbox.updateState(false);
        };

        const exportOnnx =
            selected.voiceChangerType == "RVC" && selected.modelFile.endsWith("pth") ? (
                <div className="character-area-button vc-btn vc-btn-primary" onClick={onnxExportButtonAction}>
                    {messageBuilderState.getMessage(__filename, "export_to_onnx")}
                </div>
            ) : (
                <></>
            );
        return (
            <div className="character-area-control">
                <div className="character-area-control-title"></div>
                <div className="character-area-control-field">
                    <div className="character-area-buttons">
                        <div className="character-area-button" onClick={onUpdateDefaultClicked}>
                            {messageBuilderState.getMessage(__filename, "save_default")}
                        </div>
                        {exportOnnx}
                    </div>
                </div>
            </div>
        );
    }, [selected, serverSetting.getOnnx, serverSetting.updateModelDefault, guiState.isConverting]);

	return (
		<div className="page-container">
			{/* 页面头部 */}
			<div className="page-header">
				<h2>设置</h2>
			</div>

			{/* 音频控制 */}
			<div className="setting-section">
				<div className="setting-section-title">
					<span className="icon">🎵</span>
					{messageBuilderState.getMessage(__filename, "audioControl")}
				</div>
				{startControl}
				{gainControl}
			</div>

			{/* 音色调整 */}
			<div className="setting-section">
				<div className="setting-section-title">
					<span className="icon">🎤</span>
					{messageBuilderState.getMessage(__filename, "voiceAdjust")}
				</div>
				<TuningArea />
				<IndexArea />
				<SpeakerArea />
				<F0FactorArea />
				<SoVitsSVC40SettingArea />
				<DDSPSVC30SettingArea />
				<DiffusionSVCSettingArea />
				<WebEditionSettingArea />
				{modelSlotControl}
			</div>

			{/* 质量控制 */}
			<div className="setting-section">
				<div className="setting-section-title">
					<span className="icon">⚙️</span>
					{messageBuilderState.getMessage(__filename, "qualityControl")}
				</div>
				<QualityArea detectors={detectors} />
			</div>

			{/* 转换设置 */}
			<div className="setting-section">
				<div className="setting-section-title">
					<span className="icon">🔄</span>
					{messageBuilderState.getMessage(__filename, "convertSettings")}
				</div>
				<ConvertArea inputChunkNums={inputChunkNums} />
			</div>

			{/* 设备设置 */}
			<div className="setting-section">
				<div className="setting-section-title">
					<span className="icon">🖥️</span>
					{messageBuilderState.getMessage(__filename, "deviceSettings")}
				</div>
				<DeviceArea />
			</div>

			{/* 录音 */}
			<div className="setting-section">
				<div className="setting-section-title">
					<span className="icon">🎙️</span>
					{messageBuilderState.getMessage(__filename, "recorder")}
				</div>
				<RecorderArea />
			</div>

		
		</div>
	);
};



