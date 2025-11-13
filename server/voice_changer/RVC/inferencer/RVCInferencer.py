import torch
from const import EnumInferenceTypes

from voice_changer.RVC.deviceManager.DeviceManager import DeviceManager
from voice_changer.RVC.inferencer.Inferencer import Inferencer
from .rvc_models.infer_pack.models import SynthesizerTrnMs256NSFsid, SynthesizerTrnMs768NSFsid


class RVCInferencer(Inferencer):
    def loadModel(self, file: str, gpu: int):
        self.setProps(EnumInferenceTypes.pyTorchRVC, file, True, gpu)

        dev = DeviceManager.get_instance().getDevice(gpu)
        isHalf = DeviceManager.get_instance().halfPrecisionAvailable(gpu)

        cpt = torch.load(file, map_location="cpu")

        # 自动检测模型维度（256维或768维）
        # 通过检查 enc_p.emb_phone.weight 的形状来判断
        emb_phone_weight_shape = None
        if "weight" in cpt and "enc_p.emb_phone.weight" in cpt["weight"]:
            emb_phone_weight_shape = cpt["weight"]["enc_p.emb_phone.weight"].shape
            print(f"[RVC Inferencer] Detected emb_phone weight shape: {emb_phone_weight_shape}")

        # 根据权重形状选择正确的Synthesizer类
        # 768维: [192, 768], 256维: [192, 256]
        if emb_phone_weight_shape is not None and emb_phone_weight_shape[-1] == 768:
            print("[RVC Inferencer] Using SynthesizerTrnMs768NSFsid (768-dim)")
            model = SynthesizerTrnMs768NSFsid(*cpt["config"], is_half=isHalf)
        else:
            print("[RVC Inferencer] Using SynthesizerTrnMs256NSFsid (256-dim)")
            model = SynthesizerTrnMs256NSFsid(*cpt["config"], is_half=isHalf)

        model.eval()
        model.load_state_dict(cpt["weight"], strict=False)

        model = model.to(dev)
        if isHalf:
            model = model.half()

        self.model = model
        return self

    def infer(
        self,
        feats: torch.Tensor,
        pitch_length: torch.Tensor,
        pitch: torch.Tensor,
        pitchf: torch.Tensor,
        sid: torch.Tensor,
        convert_length: int | None,
    ) -> torch.Tensor:
        res = self.model.infer(feats, pitch_length, pitch, pitchf, sid, convert_length=convert_length)
        res = res[0][0, 0].to(dtype=torch.float32)
        res = torch.clip(res, -1.0, 1.0)
        return res        

