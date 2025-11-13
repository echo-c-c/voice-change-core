import React, { useMemo } from "react";
import { useGuiState } from "../001_GuiStateProvider";
import { useAppState } from "../../../001_provider/001_AppStateProvider";

export type MoreActionAreaProps = {};

export const MoreActionArea = (_props: MoreActionAreaProps) => {
    // 根据产品要求：移除“更多操作”区块（仅UI层隐藏，不改业务逻辑）
    return <></>;
};
