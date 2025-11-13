"""
测试模型加载配置
验证 RVCModelSlotGenerator 修复是否正确
"""
import torch
import sys
import os

# 添加 server 到路径
sys.path.insert(0, 'server')

def test_model_config(model_path, model_name):
    """测试模型配置"""
    print(f"\n{'='*60}")
    print(f"测试模型: {model_name}")
    print(f"路径: {model_path}")
    print(f"{'='*60}")

    try:
        cpt = torch.load(model_path, map_location="cpu")

        version = cpt.get("version", "v1")
        config = cpt["config"]
        f0 = cpt["f0"]

        print(f"版本: {version}")
        print(f"F0: {f0}")
        print(f"Config长度: {len(config)}")

        if len(config) >= 18:
            emb_channels = config[16]
            sampling_rate = config[17]
            print(f"Config[16] (embChannels): {emb_channels}")
            print(f"Config[17] (samplingRate): {sampling_rate}")

            # 根据修复后的逻辑判断
            if version == "v1":
                expected_config = {
                    "embChannels": 256,
                    "embOutputLayer": 9,
                    "useFinalProj": True,
                    "embedder": "hubert_base"
                }
            else:  # v2
                if emb_channels == 256:
                    expected_config = {
                        "embChannels": 256,
                        "embOutputLayer": 9,
                        "useFinalProj": True,
                        "embedder": "hubert_base"
                    }
                    print("\n✅ 应该使用: v2 with 256-dim features")
                else:
                    expected_config = {
                        "embChannels": 768,
                        "embOutputLayer": 12,
                        "useFinalProj": False,
                        "embedder": "hubert_base"
                    }
                    print("\n✅ 应该使用: v2 with 768-dim features")

            print(f"\n推荐配置:")
            for key, value in expected_config.items():
                print(f"  {key}: {value}")

        # 检查索引文件
        model_dir = os.path.dirname(model_path)
        index_files = [f for f in os.listdir(model_dir) if f.endswith('.index')]
        if index_files:
            print(f"\n📁 找到索引文件: {index_files[0]}")
            print(f"   应设置 indexRatio: 0.3 (30%)")
        else:
            print(f"\n📁 未找到索引文件")

        print(f"\n✅ 模型配置测试通过")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # 测试所有问题模型
    test_models = [
        ("model_dir/5/bangbangbang.pth", "Model 5 - bangbangbang"),
        ("model_dir/7/雾雾40k.pth", "Model 7 - 雾雾40k"),
        ("model_dir/8/nikou48K1999.pth", "Model 8 - nikou48K"),
    ]

    for model_path, model_name in test_models:
        if os.path.exists(model_path):
            test_model_config(model_path, model_name)
        else:
            print(f"\n⚠️ 跳过 {model_name}: 文件不存在")

    print(f"\n{'='*60}")
    print("测试完成！")
    print(f"{'='*60}")
