from __future__ import annotations

"""
模型自检 REST 接口
- 启动后台自检任务（可选自动修复 params.json 的 ONNX/模型类型不一致）
- 查询自检进度与结果
"""
import os
import json
import threading
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from mods.log_control import VoiceChangaerLogger
from voice_changer.VoiceChangerManager import VoiceChangerManager
from const import EnumInferenceTypes

logger = VoiceChangaerLogger.get_instance().getLogger()


class SelfCheckStartRequest(BaseModel):
    applyFix: bool = True


class _SelfCheckState:
    def __init__(self) -> None:
        self.running: bool = False
        self.total: int = 0
        self.processed: int = 0
        self.results: List[Dict[str, Any]] = []
        self._lock = threading.Lock()

    def to_dict(self) -> Dict[str, Any]:
        with self._lock:
            percent = int(self.processed * 100 / self.total) if self.total > 0 else 0
            return {
                "running": self.running,
                "total": self.total,
                "processed": self.processed,
                "percent": percent,
                "results": None if self.running else self.results,
            }


class MMVC_Rest_ModelSelfCheck:
    def __init__(self, voiceChangerManager: VoiceChangerManager) -> None:
        self.router = APIRouter()
        self.vc_manager = voiceChangerManager
        self._state = _SelfCheckState()

        @self.router.post("/api/v1/models/self-check/start")
        def start_self_check(req: SelfCheckStartRequest) -> Dict[str, Any]:
            if self._state.running:
                return {"success": False, "message": "自检任务已在运行中"}
            threading.Thread(target=self._run_check, args=(req.applyFix,), daemon=True).start()
            return {"success": True, "message": "自检任务已启动"}

        @self.router.get("/api/v1/models/self-check/status")
        def get_self_check_status() -> Dict[str, Any]:
            return {"success": True, "data": self._state.to_dict()}

    # 实际自检逻辑
    def _run_check(self, apply_fix: bool) -> None:
        model_dir = self.vc_manager.params.model_dir
        try:
            with self._state._lock:
                self._state.running = True
                self._state.results = []
                # 识别模型槽目录（数字命名且含params.json）
                slots = []
                if os.path.isdir(model_dir):
                    for name in sorted(os.listdir(model_dir)):
                        slot_path = os.path.join(model_dir, name)
                        if os.path.isdir(slot_path) and name.isdigit() and os.path.isfile(
                            os.path.join(slot_path, "params.json")
                        ):
                            slots.append((int(name), slot_path))
                self._state.total = len(slots)
                self._state.processed = 0

            for slot_index, slot_path in slots:
                result: Dict[str, Any] = {
                    "slot": slot_index,
                    "name": None,
                    "modelFile": None,
                    "issues": [],
                    "fixed": False,
                    "status": "ok",
                }

                try:
                    params_file = os.path.join(slot_path, "params.json")
                    with open(params_file, "r", encoding="utf-8") as f:
                        params = json.load(f)
                    result["name"] = params.get("name")
                    model_file = params.get("modelFile") or ""
                    result["modelFile"] = model_file

                    # 基础校验
                    if not model_file:
                        result["issues"].append("缺少 modelFile 字段")
                        result["status"] = "error"
                    else:
                        abs_model = os.path.join(slot_path, os.path.basename(model_file))
                        if not os.path.isfile(abs_model):
                            result["issues"].append("模型文件不存在")
                            result["status"] = "error"

                        ext = os.path.splitext(model_file)[1].lower()
                        is_onnx_file = ext == ".onnx"
                        isONNX = bool(params.get("isONNX", False))
                        f0 = bool(params.get("f0", True))
                        modelType = params.get("modelType")

                        # 一致性检测：扩展名 vs params
                        expected_type = (
                            EnumInferenceTypes.onnxRVC.value if f0 else EnumInferenceTypes.onnxRVCNono.value
                        )
                        if is_onnx_file and (not isONNX or modelType not in (expected_type,)):
                            result["issues"].append("ONNX模型但参数未标记为ONNX/类型不匹配")
                            if apply_fix:
                                params["isONNX"] = True
                                params["modelType"] = expected_type
                                with open(params_file, "w", encoding="utf-8") as f:
                                    json.dump(params, f, indent=4, ensure_ascii=False)
                                result["fixed"] = True

                        # 采样率修复：samplingRate <= 0 时，根据文件名推断
                        sampling_rate = int(params.get("samplingRate", -1))
                        if sampling_rate <= 0 and model_file:
                            base = os.path.basename(model_file).lower()
                            guessed_sr: Optional[int] = None
                            if "48k" in base or "_48k" in base:
                                guessed_sr = 48000
                            elif "44.1k" in base or "44k" in base or "_44k" in base:
                                guessed_sr = 44100
                            elif "32k" in base or "_32k" in base:
                                guessed_sr = 32000
                            elif "40k" in base or "_40k" in base:
                                guessed_sr = 40000
                            if guessed_sr is None:
                                guessed_sr = 40000
                            result["issues"].append(f"采样率未设置，推断为 {guessed_sr}")
                            if apply_fix:
                                params["samplingRate"] = guessed_sr
                                with open(params_file, "w", encoding="utf-8") as f:
                                    json.dump(params, f, indent=4, ensure_ascii=False)
                                result["fixed"] = True

                        # 可选深度验证：尝试加载ONNX，并探测期望维度（不影响总体结果）
                        if is_onnx_file and os.path.isfile(abs_model):
                            try:
                                import onnxruntime as ort  # type: ignore

                                providers = []
                                try:
                                    providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]
                                    sess = ort.InferenceSession(abs_model, providers=providers)
                                except Exception:
                                    providers = ["CPUExecutionProvider"]
                                    sess = ort.InferenceSession(abs_model, providers=providers)

                                # 读取期望特征维度
                                exp_dim = None
                                try:
                                    for inp in sess.get_inputs():
                                        if inp.name == "feats":
                                            shp = inp.shape
                                            if isinstance(shp, (list, tuple)) and len(shp) >= 3:
                                                exp_dim = shp[-1]
                                            break
                                    if exp_dim is None:
                                        shp0 = sess.get_inputs()[0].shape
                                        if isinstance(shp0, (list, tuple)) and len(shp0) >= 3:
                                            exp_dim = shp0[-1]
                                except Exception:
                                    exp_dim = None

                                # 若与当前配置不符，按典型规则修复
                                if isinstance(exp_dim, int) and exp_dim in (256, 768):
                                    typical_layer = 9 if exp_dim == 256 else 12
                                    typical_fp = True if exp_dim == 256 else False
                                    if (params.get("embOutputLayer") != typical_layer) or (params.get("useFinalProj") != typical_fp) or (params.get("embChannels") != exp_dim):
                                        result["issues"].append(f"模型期望维度为 {exp_dim}，与当前参数不一致")
                                        if apply_fix:
                                            params["embOutputLayer"] = typical_layer
                                            params["useFinalProj"] = typical_fp
                                            params["embChannels"] = exp_dim
                                            with open(params_file, "w", encoding="utf-8") as f:
                                                json.dump(params, f, indent=4, ensure_ascii=False)
                                            result["fixed"] = True
                            except Exception as e:  # pragma: no cover
                                result["issues"].append(f"ONNX加载失败: {e}")
                                result["status"] = "warning"

                except Exception as e:
                    result["issues"].append(f"读取/校验失败: {e}")
                    result["status"] = "error"

                with self._state._lock:
                    self._state.results.append(result)
                    self._state.processed += 1

        finally:
            with self._state._lock:
                self._state.running = False
