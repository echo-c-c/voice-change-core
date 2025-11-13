from torch import device

from const import EmbedderType
from voice_changer.RVC.embedder.Embedder import Embedder
from voice_changer.RVC.embedder.OnnxContentvec import OnnxContentvec
from voice_changer.RVC.embedder.Whisper import Whisper
from voice_changer.utils.VoiceChangerParams import VoiceChangerParams

# 可选导入fairseq相关模块
try:
    from voice_changer.RVC.embedder.FairseqContentvec import FairseqContentvec
    from voice_changer.RVC.embedder.FairseqHubert import FairseqHubert
    from voice_changer.RVC.embedder.FairseqHubertJp import FairseqHubertJp
    FAIRSEQ_AVAILABLE = True
except ImportError:
    print("[Warning] fairseq not available. Some embedder types will be disabled.")
    FairseqContentvec = None
    FairseqHubert = None
    FairseqHubertJp = None
    FAIRSEQ_AVAILABLE = False


class EmbedderManager:
    currentEmbedder: Embedder | None = None
    params: VoiceChangerParams

    @classmethod
    def initialize(cls, params: VoiceChangerParams):
        cls.params = params

    @classmethod
    def getEmbedder(cls, embederType: EmbedderType, isHalf: bool, dev: device) -> Embedder:
        if cls.currentEmbedder is None:
            print("[Voice Changer] generate new embedder. (no embedder)")
            cls.currentEmbedder = cls.loadEmbedder(embederType, isHalf, dev)
        elif cls.currentEmbedder.matchCondition(embederType) is False:
            print("[Voice Changer] generate new embedder. (not match)")
            cls.currentEmbedder = cls.loadEmbedder(embederType, isHalf, dev)
        else:
            print("[Voice Changer] generate new embedder. (anyway)")
            cls.currentEmbedder = cls.loadEmbedder(embederType, isHalf, dev)

            # cls.currentEmbedder.setDevice(dev)
            # cls.currentEmbedder.setHalf(isHalf)
        return cls.currentEmbedder

    @classmethod
    def loadEmbedder(cls, embederType: EmbedderType, isHalf: bool, dev: device) -> Embedder:
        if embederType == "hubert_base":
            # hubert_base should use 768-dim FairseqHubert, not 256-dim OnnxContentvec
            if not FAIRSEQ_AVAILABLE:
                raise Exception("[Voice Changer] hubert_base requires fairseq. Please install fairseq.")
            file = cls.params.hubert_base
            print(f"[Voice Changer] Loading HuBERT-base (768-dim) from {file}")
            return FairseqHubert().loadModel(file, dev, isHalf)
        elif embederType == "hubert-base-japanese":
            if not FAIRSEQ_AVAILABLE:
                raise Exception("[Voice Changer] fairseq not available. Please use ONNX models or install fairseq.")
            file = cls.params.hubert_base_jp
            return FairseqHubertJp().loadModel(file, dev, isHalf)
        elif embederType == "contentvec":
            try:
                if cls.params.content_vec_500_onnx_on is False:
                    raise Exception("[Voice Changer][Embedder] onnx is off")
                file = cls.params.content_vec_500_onnx
                return OnnxContentvec().loadModel(file, dev)
            except Exception as e:
                print(e)
                if not FAIRSEQ_AVAILABLE:
                    raise Exception("[Voice Changer] fairseq not available. Please use ONNX models or install fairseq.")
                file = cls.params.hubert_base
                return FairseqContentvec().loadModel(file, dev, isHalf)
        elif embederType == "whisper":
            file = cls.params.whisper_tiny
            return Whisper().loadModel(file, dev, isHalf)
        else:
            if not FAIRSEQ_AVAILABLE:
                raise Exception("[Voice Changer] fairseq not available. Please use ONNX models or install fairseq.")
            return FairseqHubert().loadModel(file, dev, isHalf)
