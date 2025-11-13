import React, { useMemo, useState } from "react";
import { useAppState } from "../../../001_provider/001_AppStateProvider";
import { useGuiState } from "../001_GuiStateProvider";
import { AUDIO_ELEMENT_FOR_SAMPLING_INPUT, AUDIO_ELEMENT_FOR_SAMPLING_OUTPUT } from "../../../const";
import { AnimeSelect, AnimeSelectOption } from "../../common/AnimeSelect";

export type RecorderAreaProps = {};

export const RecorderArea = (_props: RecorderAreaProps) => {
    const { serverSetting, webEdition } = useAppState();
    const { audioOutputForAnalyzer, setAudioOutputForAnalyzer, outputAudioDeviceInfo } = useGuiState();
    const [serverIORecording, setServerIORecording] = useState<boolean>(false);

    const serverIORecorderRow = useMemo(() => {
        if (webEdition) {
            return <> </>;
        }
        const onServerIORecordStartClicked = async () => {
            setServerIORecording(true);
            await serverSetting.updateServerSettings({ ...serverSetting.serverSetting, recordIO: 1 });
        };
        const onServerIORecordStopClicked = async () => {
            setServerIORecording(false);
            await serverSetting.updateServerSettings({ ...serverSetting.serverSetting, recordIO: 0 });

            // set wav (input)
            const wavInput = document.getElementById(AUDIO_ELEMENT_FOR_SAMPLING_INPUT) as HTMLAudioElement;
            wavInput.src = "/tmp/in.wav?" + new Date().getTime();
            wavInput.controls = true;
            try {
                // @ts-ignore
                wavInput.setSinkId(audioOutputForAnalyzer);
            } catch (e) {
                console.log(e);
            }

            // set wav (output)
            const wavOutput = document.getElementById(AUDIO_ELEMENT_FOR_SAMPLING_OUTPUT) as HTMLAudioElement;
            wavOutput.src = "/tmp/out.wav?" + new Date().getTime();
            wavOutput.controls = true;
            try {
                // @ts-ignore
                wavOutput.setSinkId(audioOutputForAnalyzer);
            } catch (e) {
                console.log(e);
            }
        };

        const startClassName = serverIORecording ? "vc-btn vc-btn-secondary" : "vc-btn vc-btn-primary";
        const stopClassName = serverIORecording ? "vc-btn vc-btn-danger" : "vc-btn vc-btn-secondary";
        return (
            <>
                <div className="config-sub-area-control">
                    <div className="config-sub-area-control-title-long">服务器IO分析器</div>
                </div>

                <div className="config-sub-area-control left-padding-1">
                    <div className="config-sub-area-control-title">SIO录制</div>
                    <div className="config-sub-area-control-field">
                        <div className="config-sub-area-buttons">
                            <div onClick={onServerIORecordStartClicked} className={startClassName} role="button">▶ 开始</div>
                            <div onClick={onServerIORecordStopClicked} className={stopClassName} role="button">■ 停止</div>
                        </div>
                    </div>
                </div>

                <div className="config-sub-area-control left-padding-1">
                    <div className="config-sub-area-control-title">输出</div>
                    <div className="config-sub-area-control-field">
                        <div className="config-sub-area-control-field-auido-io">
                            <AnimeSelect
                                value={audioOutputForAnalyzer}
                                options={outputAudioDeviceInfo.filter(x=>x.deviceId!="none").map(x=>({ value: x.deviceId, label: x.label })) as AnimeSelectOption[]}
                                onChange={(v) => {
                                    const val = String(v);
                                    setAudioOutputForAnalyzer(val);
                                    const wavInput = document.getElementById(AUDIO_ELEMENT_FOR_SAMPLING_INPUT) as HTMLAudioElement;
                                    const wavOutput = document.getElementById(AUDIO_ELEMENT_FOR_SAMPLING_OUTPUT) as HTMLAudioElement;
                                    try {
                                        //@ts-ignore
                                        wavInput.setSinkId(val);
                                        //@ts-ignore
                                        wavOutput.setSinkId(val);
                                    } catch (e) {
                                        console.log(e);
                                    }
                                }}
                                fullWidth
                            />
                        </div>
                    </div>
                </div>

                <div className="config-sub-area-control left-padding-1">
                    <div className="config-sub-area-control-title">in</div>
                    <div className="config-sub-area-control-field">
                        <div className="config-sub-area-control-field-wav-file">
                            <div className="config-sub-area-control-field-wav-file-audio-container">
                                <audio className="config-sub-area-control-field-wav-file-audio" id={AUDIO_ELEMENT_FOR_SAMPLING_INPUT} controls></audio>
                            </div>
                        </div>
                    </div>
                </div>
                <div className="config-sub-area-control left-padding-1">
                    <div className="config-sub-area-control-title">out</div>
                    <div className="config-sub-area-control-field">
                        <div className="config-sub-area-control-field-wav-file">
                            <div className="config-sub-area-control-field-wav-file-audio-container">
                                <audio className="config-sub-area-control-field-wav-file-audio" id={AUDIO_ELEMENT_FOR_SAMPLING_OUTPUT} controls></audio>
                            </div>
                        </div>
                    </div>
                </div>
            </>
        );
    }, [serverIORecording, audioOutputForAnalyzer, outputAudioDeviceInfo, serverSetting.updateServerSettings]);

    return <div className="config-sub-area">{serverIORecorderRow}</div>;
};
