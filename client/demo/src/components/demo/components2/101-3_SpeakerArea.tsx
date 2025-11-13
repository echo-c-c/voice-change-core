import React, { useMemo } from "react";
import { useAppState } from "../../../001_provider/001_AppStateProvider";
import { AnimeSelect, AnimeSelectOption } from "../../common/AnimeSelect";

export type SpeakerAreaProps = {};

export const SpeakerArea = (_props: SpeakerAreaProps) => {
    const { serverSetting } = useAppState();

    const selected = useMemo(() => {
        if (serverSetting.serverSetting.modelSlotIndex == undefined) {
            return;
        } else if (serverSetting.serverSetting.modelSlotIndex == "Beatrice-JVS") {
            const beatriceJVS = serverSetting.serverSetting.modelSlots.find((v) => v.slotIndex == "Beatrice-JVS");
            return beatriceJVS;
        } else {
            return serverSetting.serverSetting.modelSlots[serverSetting.serverSetting.modelSlotIndex];
        }
    }, [serverSetting.serverSetting.modelSlotIndex, serverSetting.serverSetting.modelSlots]);

    const srcArea = useMemo(() => {
        if (!selected) {
            return <></>;
        }

        if (selected.voiceChangerType != "MMVCv13" && selected.voiceChangerType != "MMVCv15") {
            return <></>;
        }
        const options: AnimeSelectOption[] = Object.keys(selected.speakers).map((key) => {
            const val = selected.speakers[Number(key)];
            return { value: Number(key), label: `${val}[${key}]` };
        });

        const srcSpeakerValueUpdatedAction = async (val: number) => {
            await serverSetting.updateServerSettings({ ...serverSetting.serverSetting, srcId: val });
        };

        return (
            <div className="character-area-control">
                <div className="character-area-control-title">音色：</div>
                <div className="character-area-control-field">
                    <div className="character-area-slider-control">
                        <span className="character-area-slider-control-kind">src</span>
                        <span className="character-area-slider-control-slider" style={{ width: "100%" }}>
                            <AnimeSelect
                                value={serverSetting.serverSetting.srcId}
                                options={options}
                                onChange={(v) => srcSpeakerValueUpdatedAction(Number(v))}
                                fullWidth
                            />
                        </span>
                    </div>
                </div>
            </div>
        );
    }, [serverSetting.serverSetting, serverSetting.updateServerSettings, selected]);

    const dstArea = useMemo(() => {
        if (!selected) {
            return <></>;
        }
        if (selected.slotIndex == "Beatrice-JVS") {
            return; // beatrice JVS は変換先話者をグラフから選択するので、ここでは表示しない
        }

        const options: AnimeSelectOption[] = Object.keys(selected.speakers).map((key) => {
            const val = selected.speakers[Number(key)];
            return { value: Number(key), label: `${val}[${key}]` };
        });

        const srcSpeakerValueUpdatedAction = async (val: number) => {
            await serverSetting.updateServerSettings({ ...serverSetting.serverSetting, dstId: val });
        };

        return (
            <div className="character-area-control">
                <div className="character-area-control-title">{selected.voiceChangerType == "DDSP-SVC" || selected.voiceChangerType == "so-vits-svc-40" || selected.voiceChangerType == "RVC" ? "Voice:" : ""}</div>
                <div className="character-area-control-field">
                    <div className="character-area-slider-control">
                        <span className="character-area-slider-control-kind">{selected.voiceChangerType == "MMVCv13" || selected.voiceChangerType == "MMVCv15" ? "dst" : ""}</span>
                        <span className="character-area-slider-control-slider" style={{ width: "100%" }}>
                            <AnimeSelect
                                value={serverSetting.serverSetting.dstId}
                                options={options}
                                onChange={(v) => srcSpeakerValueUpdatedAction(Number(v))}
                                fullWidth
                            />
                        </span>
                    </div>
                </div>
            </div>
        );
    }, [serverSetting.serverSetting, serverSetting.updateServerSettings, selected]);

    return (
        <>
            {srcArea}
            {dstArea}
        </>
    );
};
