from torch import device
from voice_changer.RVC.embedder.Embedder import Embedder
try:
    from voice_changer.RVC.embedder.FairseqHubert import FairseqHubert
except ImportError:
    # 临时绕过fairseq依赖问题
    FairseqHubert = None


if FairseqHubert is not None:
    class FairseqContentvec(FairseqHubert):
        def loadModel(self, file: str, dev: device, isHalf: bool = True) -> Embedder:
            super().loadModel(file, dev, isHalf)
            super().setProps("contentvec", file, dev, isHalf)
            return self
else:
    # 临时绕过fairseq依赖问题
    class FairseqContentvec(Embedder):
        def loadModel(self, file: str, dev: device, isHalf: bool = True) -> Embedder:
            print("Warning: fairseq not available, using dummy model")
            self.model = None
            return self
