import torch
import numpy as np
import onnxruntime
from voice_changer.RVC.embedder.Embedder import Embedder
from voice_changer.RVC.deviceManager.DeviceManager import DeviceManager


class OnnxContentvec(Embedder):

    def loadModel(self, file: str, dev: torch.device, gpu: int = 0) -> Embedder:
        super().setProps("contentvec", file, dev, False)  # ONNX always uses float32
        
        # Get ONNX execution providers
        (
            onnxProviders,
            onnxProviderOptions,
        ) = DeviceManager.get_instance().getOnnxExecutionProvider(gpu)
        
        # Create ONNX session
        so = onnxruntime.SessionOptions()
        so.log_severity_level = 3
        self.onnx_session = onnxruntime.InferenceSession(
            file, 
            sess_options=so, 
            providers=onnxProviders, 
            provider_options=onnxProviderOptions
        )
        
        # Get model output shape to determine feature dimension
        output_shape = self.onnx_session.get_outputs()[0].shape
        self.output_dim = output_shape[-1] if len(output_shape) > 0 else 768
        
        print(f"[Voice Changer][OnnxContentvec] Loaded model from {file}")
        print(f"[Voice Changer][OnnxContentvec] Providers: {onnxProviders}")
        print(f"[Voice Changer][OnnxContentvec] Output dimension: {self.output_dim}")
        return self

    def extractFeatures(
        self, feats: torch.Tensor, embOutputLayer=9, useFinalProj=True
    ) -> torch.Tensor:
        # Convert to numpy if needed
        if isinstance(feats, torch.Tensor):
            feats_np = feats.cpu().numpy()
        else:
            feats_np = feats
        
        # Ensure correct shape: (1, seq_len)
        if feats_np.ndim == 1:
            feats_np = np.expand_dims(feats_np, axis=0)
        
        # Run ONNX inference
        try:
            # Try to get input name from ONNX model
            input_name = self.onnx_session.get_inputs()[0].name
            outputs = self.onnx_session.run(None, {input_name: feats_np.astype(np.float32)})
            # The output should be the embeddings
            embeddings = outputs[0]
            
            # Convert back to torch tensor
            result = torch.from_numpy(embeddings).to(self.dev)
            return result
        except Exception as e:
            print(f"[Voice Changer][OnnxContentvec] Error during inference: {e}")
            print(f"[Voice Changer][OnnxContentvec] Input shape: {feats_np.shape}, dtype: {feats_np.dtype}")
            print(f"[Voice Changer][OnnxContentvec] Expected input name: {input_name}")
            raise RuntimeError(f"OnnxContentvec inference failed: {e}")
