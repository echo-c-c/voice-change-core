import os
from const import EnumInferenceTypes
from dataclasses import asdict
import torch
import onnxruntime
import json

from data.ModelSlot import RVCModelSlot
from voice_changer.VoiceChangerParamsManager import VoiceChangerParamsManager
from voice_changer.utils.LoadModelParams import LoadModelParams
from voice_changer.utils.ModelSlotGenerator import ModelSlotGenerator


class RVCModelSlotGenerator(ModelSlotGenerator):
    @classmethod
    def loadModel(cls, props: LoadModelParams):
        vcparams = VoiceChangerParamsManager.get_instance().params
        slotInfo: RVCModelSlot = RVCModelSlot()

        # 收集上传的文件
        for file in props.files:
            if file.kind == "rvcModel":
                slotInfo.modelFile = file.name
            elif file.kind == "rvcIndex":
                slotInfo.indexFile = file.name

        # 设置默认值
        slotInfo.defaultTune = 0
        slotInfo.defaultIndexRatio = 0
        slotInfo.defaultProtect = 0.5
        slotInfo.isONNX = slotInfo.modelFile.endswith(".onnx")
        slotInfo.name = os.path.splitext(os.path.basename(slotInfo.modelFile))[0]

        # 📊 详细日志：模型信息
        print("="*70)
        print(f"[Voice Changer] Loading Model Slot {props.slot}")
        print(f"[Voice Changer] Model File: {slotInfo.modelFile}")
        print(f"[Voice Changer] Model Name: {slotInfo.name}")
        print(f"[Voice Changer] Model Type: {'ONNX' if slotInfo.isONNX else 'PyTorch'}")

        # 检查模型目录下是否有索引文件（如果用户没有上传）
        if not slotInfo.indexFile:
            model_dir = os.path.join(vcparams.model_dir, str(props.slot))
            if os.path.exists(model_dir):
                # 查找 .index 文件
                index_files = [f for f in os.listdir(model_dir) if f.endswith('.index')]
                if index_files:
                    slotInfo.indexFile = index_files[0]  # 使用找到的第一个索引文件
                    slotInfo.defaultIndexRatio = 0.3  # 设置默认索引比例为 30%
                    print(f"[Voice Changer] ✓ Index File: {slotInfo.indexFile} (auto-detected, ratio: 30%)")
                else:
                    print(f"[Voice Changer] ✗ Index File: Not found")
        else:
            print(f"[Voice Changer] ✓ Index File: {slotInfo.indexFile} (user uploaded, ratio: {slotInfo.defaultIndexRatio*100:.0f}%)")

        # slotInfo.iconFile = "/assets/icons/noimage.png"

        modelPath = os.path.join(vcparams.model_dir, str(props.slot), os.path.basename(slotInfo.modelFile))
        if slotInfo.isONNX:
            slotInfo = cls._setInfoByONNX(modelPath, slotInfo)
        else:
            slotInfo = cls._setInfoByPytorch(modelPath, slotInfo)

        # 🆕 保存完整配置到 params.json（确保下次加载时配置完整）
        cls._saveParamsJson(vcparams.model_dir, props.slot, slotInfo)

        return slotInfo

    @classmethod
    def _saveParamsJson(cls, model_dir_base: str, slot: int, slotInfo: RVCModelSlot):
        """
        保存完整的 params.json
        确保配置包含所有必要字段
        """
        try:
            params_path = os.path.join(model_dir_base, str(slot), 'params.json')
            params_data = asdict(slotInfo)

            with open(params_path, 'w', encoding='utf-8') as f:
                json.dump(params_data, f, indent=4, ensure_ascii=False)

            print(f"[Voice Changer] Saved complete params.json with {len(params_data)} fields")
        except Exception as e:
            print(f"[Voice Changer] Warning: Failed to save params.json: {e}")

    @classmethod
    def _setInfoByPytorch(cls, modelPath: str, slot: RVCModelSlot):
        cpt = torch.load(modelPath, map_location="cpu")
        config_len = len(cpt["config"])
        version = cpt.get("version", "v1")

        slot = RVCModelSlot(**asdict(slot))

        if version == "voras_beta":
            slot.f0 = True if cpt["f0"] == 1 else False
            slot.modelType = EnumInferenceTypes.pyTorchVoRASbeta.value
            slot.embChannels = 768
            slot.embOutputLayer = cpt["embedder_output_layer"] if "embedder_output_layer" in cpt else 9
            slot.useFinalProj = False

            slot.embedder = cpt["embedder_name"]
            if slot.embedder.endswith("768"):
                slot.embedder = slot.embedder[:-3]

            # if slot.embedder == "hubert":
            #     slot.embedder = "hubert"
            # elif slot.embedder == "contentvec":
            #     slot.embedder = "contentvec"
            # elif slot.embedder == "hubert_jp":
            #     slot.embedder = "hubert_jp"
            else:
                raise RuntimeError("[Voice Changer][setInfoByPytorch] unknown embedder")

        elif config_len == 18:
            # Original RVC
            slot.f0 = True if cpt["f0"] == 1 else False
            version = cpt.get("version", "v1")

            # 🔧 修复：从权重形状读取实际的 embChannels（最准确）
            actual_emb_channels = 256  # 默认值
            try:
                if "weight" in cpt:
                    weights = cpt["weight"]
                    # 优先从权重形状读取
                    if "enc_p.emb_phone.weight" in weights:
                        actual_emb_channels = weights["enc_p.emb_phone.weight"].shape[1]
                        print(f"[Voice Changer] ✓ Detected embChannels: {actual_emb_channels} (from enc_p.emb_phone.weight)")
                    elif "emb_phone.weight" in weights:
                        actual_emb_channels = weights["emb_phone.weight"].shape[1]
                        print(f"[Voice Changer] ✓ Detected embChannels: {actual_emb_channels} (from emb_phone.weight)")
                    else:
                        # 备选：从 config[4] 读取（hidden_channels）
                        actual_emb_channels = cpt["config"][4] if len(cpt["config"]) > 4 else 256
                        print(f"[Voice Changer] ✓ Detected embChannels: {actual_emb_channels} (from config[4])")
                else:
                    # 备选：从 config[4] 读取
                    actual_emb_channels = cpt["config"][4] if len(cpt["config"]) > 4 else 256
                    print(f"[Voice Changer] ✓ Detected embChannels: {actual_emb_channels} (from config[4])")
            except Exception as e:
                print(f"[Voice Changer] ⚠ Warning: Failed to read embChannels, using default 256: {e}")
                actual_emb_channels = 256

            if version is None or version == "v1":
                slot.modelType = EnumInferenceTypes.pyTorchRVC.value if slot.f0 else EnumInferenceTypes.pyTorchRVCNono.value
                slot.embChannels = 256
                slot.embOutputLayer = 9
                slot.useFinalProj = True
                slot.embedder = "hubert_base"
                print("[Voice Changer] Official Model(pyTorch) : v1 (256-dim, ContentVec-style)")
                print(f"[Voice Changer]   → embOutputLayer: 9, useFinalProj: True")
            else:
                # v2 模型：根据实际 embChannels 配置参数
                slot.modelType = EnumInferenceTypes.pyTorchRVCv2.value if slot.f0 else EnumInferenceTypes.pyTorchRVCv2Nono.value
                slot.embChannels = actual_emb_channels

                # 根据 embChannels 自动配置其他参数
                if slot.embChannels == 256:
                    # v2 模型使用 v1 风格特征（256维）
                    slot.embOutputLayer = 9
                    slot.useFinalProj = True
                    print("[Voice Changer] Official Model(pyTorch) : v2 with 256-dim features (ContentVec)")
                    print(f"[Voice Changer]   → embOutputLayer: 9, useFinalProj: True")
                else:
                    # v2 模型使用标准 v2 特征（768维）
                    slot.embOutputLayer = 12
                    slot.useFinalProj = False
                    print("[Voice Changer] Official Model(pyTorch) : v2 with 768-dim features (HuBERT-base)")
                    print(f"[Voice Changer]   → embOutputLayer: 12, useFinalProj: False")

                slot.embedder = "hubert_base"

        else:
            # DDPN RVC
            slot.f0 = True if cpt["f0"] == 1 else False
            slot.modelType = EnumInferenceTypes.pyTorchWebUI.value if slot.f0 else EnumInferenceTypes.pyTorchWebUINono.value
            slot.embChannels = cpt["config"][17]
            slot.embOutputLayer = cpt["embedder_output_layer"] if "embedder_output_layer" in cpt else 9
            if slot.embChannels == 256:
                slot.useFinalProj = True
            else:
                slot.useFinalProj = False

            # DDPNモデルの情報を表示
            if slot.embChannels == 256 and slot.embOutputLayer == 9 and slot.useFinalProj is True:
                print("[Voice Changer] DDPN Model(pyTorch) : Official v1 like")
            elif slot.embChannels == 768 and slot.embOutputLayer == 12 and slot.useFinalProj is False:
                print("[Voice Changer] DDPN Model(pyTorch): Official v2 like")
            else:
                print(f"[Voice Changer] DDPN Model(pyTorch): ch:{slot.embChannels}, L:{slot.embOutputLayer}, FP:{slot.useFinalProj}")

            slot.embedder = cpt["embedder_name"]
            if slot.embedder.endswith("768"):
                slot.embedder = slot.embedder[:-3]

            if "speaker_info" in cpt.keys():
                for k, v in cpt["speaker_info"].items():
                    slot.speakers[int(k)] = str(v)

        slot.samplingRate = cpt["config"][-1]
        print(f"[Voice Changer] Sampling Rate: {slot.samplingRate} Hz")
        print("="*70)

        del cpt

        return slot

    @classmethod
    def _setInfoByONNX(cls, modelPath: str, slot: RVCModelSlot):
        tmp_onnx_session = onnxruntime.InferenceSession(modelPath, providers=["CPUExecutionProvider"])
        modelmeta = tmp_onnx_session.get_modelmeta()
        try:
            slot = RVCModelSlot(**asdict(slot))
            metadata = json.loads(modelmeta.custom_metadata_map["metadata"])

            # slot.modelType = metadata["modelType"]
            slot.embChannels = metadata["embChannels"]

            slot.embOutputLayer = metadata["embOutputLayer"] if "embOutputLayer" in metadata else 9
            slot.useFinalProj = metadata["useFinalProj"] if "useFinalProj" in metadata else True if slot.embChannels == 256 else False

            if slot.embChannels == 256:
                slot.useFinalProj = True
            else:
                slot.useFinalProj = False

            # ONNXモデルの情報を表示
            if slot.embChannels == 256 and slot.embOutputLayer == 9 and slot.useFinalProj is True:
                print("[Voice Changer] ONNX Model: Official v1 like")
            elif slot.embChannels == 768 and slot.embOutputLayer == 12 and slot.useFinalProj is False:
                print("[Voice Changer] ONNX Model: Official v2 like")
            else:
                print(f"[Voice Changer] ONNX Model: ch:{slot.embChannels}, L:{slot.embOutputLayer}, FP:{slot.useFinalProj}")

            if "embedder" not in metadata:
                slot.embedder = "hubert_base"
            else:
                slot.embedder = metadata["embedder"]

            slot.f0 = metadata["f0"]
            slot.modelType = EnumInferenceTypes.onnxRVC.value if slot.f0 else EnumInferenceTypes.onnxRVCNono.value
            slot.samplingRate = metadata["samplingRate"]
            slot.deprecated = False

            if slot.embChannels == 256:
                if metadata["version"] == "2.1":
                    slot.version = "v1.1"  # 1.1はclipをonnx内部で実施. realtimeをdisable
                else:
                    slot.version = "v1"
            elif metadata["version"] == "2":
                slot.version = "v2"
            elif metadata["version"] == "2.1":  # 2.1はclipをonnx内部で実施. realtimeをdisable
                slot.version = "v2.1"
            elif metadata["version"] == "2.2":  # 2.1と同じ
                slot.version = "v2.2"
        except Exception as e:
            slot.modelType = EnumInferenceTypes.onnxRVC.value
            slot.embChannels = 256
            slot.embedder = "hubert_base"
            slot.f0 = True
            slot.samplingRate = 48000
            slot.deprecated = True

            print("[Voice Changer] setInfoByONNX", e)
            print("[Voice Changer] ############## !!!! CAUTION !!!! ####################")
            print("[Voice Changer] This onnxfie is depricated. Please regenerate onnxfile.")
            print("[Voice Changer] ############## !!!! CAUTION !!!! ####################")

        del tmp_onnx_session
        return slot
