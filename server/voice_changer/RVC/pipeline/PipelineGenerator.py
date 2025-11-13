import os
import traceback
import faiss
from Exceptions import PipelineCreateException
from data.ModelSlot import RVCModelSlot

from voice_changer.RVC.deviceManager.DeviceManager import DeviceManager
from voice_changer.RVC.embedder.EmbedderManager import EmbedderManager
from voice_changer.RVC.inferencer.InferencerManager import InferencerManager
from const import EnumInferenceTypes
from voice_changer.RVC.pipeline.Pipeline import Pipeline
from voice_changer.RVC.pitchExtractor.PitchExtractorManager import PitchExtractorManager
from voice_changer.utils.VoiceChangerParams import VoiceChangerParams


def createPipeline(params: VoiceChangerParams, modelSlot: RVCModelSlot, gpu: int, f0Detector: str):
    dev = DeviceManager.get_instance().getDevice(gpu)
    half = DeviceManager.get_instance().halfPrecisionAvailable(gpu)

    # Inferencer 生成
    try:
        modelPath = os.path.join(
            params.model_dir, str(modelSlot.slotIndex), os.path.basename(modelSlot.modelFile)
        )

        # 基于文件后缀与slot配置，鲁棒选择推理器类型，避免onnx被当作pyTorch加载
        ext = os.path.splitext(modelPath)[1].lower()
        effective_type = modelSlot.modelType
        # 如果是onnx文件或标记了isONNX，则强制选择onnx推理器
        if ext == ".onnx" or getattr(modelSlot, "isONNX", False):
            effective_type = (
                EnumInferenceTypes.onnxRVC
                if getattr(modelSlot, "f0", True)
                else EnumInferenceTypes.onnxRVCNono
            )

        inferencer = InferencerManager.getInferencer(
            effective_type, modelPath, gpu, getattr(modelSlot, "version", None)
        )
    except Exception as e:
        print("[Voice Changer] exception! loading inferencer", e)
        traceback.print_exc()
        raise PipelineCreateException("[Voice Changer] exception! loading inferencer")

    # 如果是ONNX推理器，探测模型期望特征维度，自动调整 embOutputLayer/useFinalProj/embChannels
    try:
        from voice_changer.RVC.inferencer.OnnxRVCInferencer import OnnxRVCInferencer
        from voice_changer.RVC.inferencer.OnnxRVCInferencerNono import OnnxRVCInferencerNono
        if isinstance(inferencer, (OnnxRVCInferencer, OnnxRVCInferencerNono)):
            expected = getattr(inferencer, "expected_feat_dim", None)
            if isinstance(expected, int) and expected in (256, 768):
                # 典型映射：256 -> (L9, final_proj=True), 768 -> (L12, final_proj=False)
                if expected == 256:
                    if (getattr(modelSlot, "embOutputLayer", 9) != 9) or (getattr(modelSlot, "useFinalProj", True) is not True):
                        print(f"[Voice Changer] Adjust embedder config to 256-d for slot {modelSlot.slotIndex}")
                    modelSlot.embOutputLayer = 9
                    modelSlot.useFinalProj = True
                    modelSlot.embChannels = 256
                else:  # 768
                    if (getattr(modelSlot, "embOutputLayer", 9) != 12) or (getattr(modelSlot, "useFinalProj", True) is not False):
                        print(f"[Voice Changer] Adjust embedder config to 768-d for slot {modelSlot.slotIndex}")
                    modelSlot.embOutputLayer = 12
                    modelSlot.useFinalProj = False
                    modelSlot.embChannels = 768
    except Exception as e:
        print("[Voice Changer] Failed to align embedder dim to ONNX model:", e)

    # 采样率修正：若槽位未设置有效 samplingRate，则基于文件名进行推断
    try:
        if getattr(modelSlot, "samplingRate", -1) is None or int(getattr(modelSlot, "samplingRate", -1)) <= 0:
            base = os.path.basename(modelSlot.modelFile).lower()
            guessed_sr = None
            if "48k" in base or "_48k" in base:
                guessed_sr = 48000
            elif "44.1k" in base or "44k" in base or "_44k" in base:
                guessed_sr = 44100
            elif "32k" in base or "_32k" in base:
                guessed_sr = 32000
            elif "40k" in base or "_40k" in base:
                guessed_sr = 40000
            # fallback（常见模型为40k）
            if guessed_sr is None:
                guessed_sr = 40000
            if getattr(modelSlot, "samplingRate", -1) != guessed_sr:
                print(f"[Voice Changer] Set samplingRate to {guessed_sr} for slot {modelSlot.slotIndex}")
            modelSlot.samplingRate = guessed_sr
    except Exception as e:
        print("[Voice Changer] Failed to infer samplingRate:", e)

    # Embedder 生成
    try:
        embedder = EmbedderManager.getEmbedder(
            modelSlot.embedder,
            # emmbedderFilename,
            half,
            dev,
        )
    except Exception as e:
        print("[Voice Changer] exception! loading embedder", e, dev)
        traceback.print_exc()
        raise PipelineCreateException("[Voice Changer] exception! loading embedder")

    # pitchExtractor
    pitchExtractor = PitchExtractorManager.getPitchExtractor(f0Detector, gpu)

    # index, feature
    indexPath = os.path.join(params.model_dir, str(modelSlot.slotIndex), os.path.basename(modelSlot.indexFile))
    index = _loadIndex(indexPath)

    pipeline = Pipeline(
        embedder,
        inferencer,
        pitchExtractor,
        index,
        modelSlot.samplingRate,
        dev,
        half,
    )

    return pipeline


def _loadIndex(indexPath: str):
    # Indexのロード
    print("[Voice Changer] Loading index...")
    # ファイル指定があってもファイルがない場合はNone
    if os.path.exists(indexPath) is not True or os.path.isfile(indexPath) is not True:
        print("[Voice Changer] Index file is not found")
        return None

    try:
        print("Try loading...", indexPath)
        index = faiss.read_index(indexPath)
    except: # NOQA
        print("[Voice Changer] load index failed. Use no index.")
        traceback.print_exc()
        return None

    return index
