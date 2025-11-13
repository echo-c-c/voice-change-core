#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断 RVC 模型的真实维度
"""

import torch
import json
import sys
import io

# 设置 stdout 为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def diagnose_model(model_path):
    """诊断模型的真实结构和维度"""
    print(f"[INFO] 正在加载模型: {model_path}")

    try:
        # 加载模型
        checkpoint = torch.load(model_path, map_location='cpu')

        print("\n" + "="*60)
        print("[KEYS] 模型顶层键:")
        print("="*60)
        for key in checkpoint.keys():
            print(f"  - {key}")

        # 检查权重
        if 'weight' in checkpoint:
            weights = checkpoint['weight']
            print("\n" + "="*60)
            print("[WEIGHTS] 权重层详情:")
            print("="*60)

            # 关键层：emb_phone（可能在不同位置）
            emb_phone_key = None
            if 'emb_phone.weight' in weights:
                emb_phone_key = 'emb_phone.weight'
            elif 'enc_p.emb_phone.weight' in weights:
                emb_phone_key = 'enc_p.emb_phone.weight'

            if emb_phone_key:
                emb_phone_shape = weights[emb_phone_key].shape
                print(f"  [OK] {emb_phone_key}: {emb_phone_shape}")
                print(f"       -> embChannels = {emb_phone_shape[1]} (第二维)")
            else:
                print("  [ERROR] 未找到 emb_phone.weight 或 enc_p.emb_phone.weight")

            # 其他关键层
            key_layers = ['emb_pitch.weight', 'enc_p.emb_g.weight', 'enc_p.emb_pitch.weight']
            for layer in key_layers:
                if layer in weights:
                    print(f"  [OK] {layer}: {weights[layer].shape}")

        # 检查 config
        if 'config' in checkpoint:
            config = checkpoint['config']
            print("\n" + "="*60)
            print("[CONFIG] Config 数组:")
            print("="*60)
            for i, val in enumerate(config):
                print(f"  config[{i:2d}] = {val}")

            print("\n" + "="*60)
            print("[PARSE] 关键配置解析:")
            print("="*60)
            print(f"  config[-1] (采样率): {config[-1]}")
            if len(config) > 4:
                print(f"  config[4] (hidden_channels): {config[4]}")
            if len(config) > 16:
                print(f"  config[16] (gin_channels): {config[16]}")

        # 检查其他信息
        if 'version' in checkpoint:
            print(f"\n[VERSION] 模型版本: {checkpoint['version']}")

        if 'sr' in checkpoint:
            print(f"[SR] 采样率: {checkpoint['sr']}")

        if 'f0' in checkpoint:
            print(f"[F0] F0: {checkpoint['f0']}")

        # 推断维度
        print("\n" + "="*60)
        print("[RESULT] 维度判断:")
        print("="*60)

        emb_dim = None

        # 方法1: 从权重形状读取（最准确）
        if 'weight' in checkpoint:
            weights = checkpoint['weight']
            if 'enc_p.emb_phone.weight' in weights:
                emb_dim = weights['enc_p.emb_phone.weight'].shape[1]
                print(f"  [OK] 从 enc_p.emb_phone.weight 读取: {emb_dim} 维")
            elif 'emb_phone.weight' in weights:
                emb_dim = weights['emb_phone.weight'].shape[1]
                print(f"  [OK] 从 emb_phone.weight 读取: {emb_dim} 维")

        # 方法2: 从 config[4] 读取（备选）
        if emb_dim is None and 'config' in checkpoint and len(checkpoint['config']) > 4:
            emb_dim = checkpoint['config'][4]
            print(f"  [OK] 从 config[4] 读取: {emb_dim} 维")

        if emb_dim:
            if emb_dim == 256:
                print(f"\n  [结论] 这是一个 256 维模型 (ContentVec)")
                print(f"       - embChannels: 256")
                print(f"       - embOutputLayer: 9")
                print(f"       - useFinalProj: true")
                print(f"       - embedder: contentvec")
            elif emb_dim == 768:
                print(f"\n  [结论] 这是一个 768 维模型 (HuBERT-base)")
                print(f"       - embChannels: 768")
                print(f"       - embOutputLayer: 12")
                print(f"       - useFinalProj: false")
                print(f"       - embedder: hubert_base")
            else:
                print(f"\n  [WARN] 未知维度: {emb_dim}")

            return emb_dim
        else:
            print("  [ERROR] 无法判断维度")
            return None

    except Exception as e:
        print(f"[ERROR] 错误: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python diagnose_model.py <模型路径>")
        sys.exit(1)

    model_path = sys.argv[1]
    diagnose_model(model_path)
