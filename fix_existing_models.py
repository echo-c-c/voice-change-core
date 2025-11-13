#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复已有模型的 params.json 配置文件
修正 embChannels 维度识别错误的问题

问题：之前从 config[16] (gin_channels) 错误读取维度
正确：应从权重形状或 config[4] (hidden_channels) 读取
"""

import os
import json
import torch
import sys
import io

# Windows 编码修复
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

MODEL_DIR_BASE = "model_dir"

def get_model_dimension(model_path):
    """
    从模型文件读取正确的 embChannels 维度

    返回: (emb_channels, sampling_rate, f0)
    """
    try:
        # 加载模型（不使用 weights_only 避免警告）
        cpt = torch.load(model_path, map_location='cpu')

        emb_channels = 256  # 默认值

        # 方法1: 从权重形状读取（最准确）
        if "weight" in cpt:
            weights = cpt["weight"]
            if "enc_p.emb_phone.weight" in weights:
                emb_channels = weights["enc_p.emb_phone.weight"].shape[1]
            elif "emb_phone.weight" in weights:
                emb_channels = weights["emb_phone.weight"].shape[1]
            else:
                # 方法2: 从 config[4] 读取（备选）
                if "config" in cpt and len(cpt["config"]) > 4:
                    emb_channels = cpt["config"][4]
        else:
            # 方法2: 从 config[4] 读取
            if "config" in cpt and len(cpt["config"]) > 4:
                emb_channels = cpt["config"][4]

        # 读取采样率和 F0
        sampling_rate = cpt.get("config", [40000])[-1] if "config" in cpt else 40000
        f0 = True if cpt.get("f0", 1) == 1 else False

        del cpt

        return emb_channels, sampling_rate, f0

    except Exception as e:
        print(f"    [ERROR] Failed to read model: {e}")
        return None, None, None

def fix_model_params(model_slot):
    """
    修复单个模型的 params.json 配置

    返回: (status, message)
      status: "FIXED", "SKIP", "ERROR"
    """
    model_dir = os.path.join(MODEL_DIR_BASE, str(model_slot))
    params_path = os.path.join(model_dir, "params.json")

    # 检查目录是否存在
    if not os.path.exists(model_dir):
        return "SKIP", "directory not found"

    # 检查 params.json 是否存在
    if not os.path.exists(params_path):
        return "SKIP", "params.json not found"

    # 读取现有配置
    try:
        with open(params_path, 'r', encoding='utf-8') as f:
            params = json.load(f)
    except Exception as e:
        return "ERROR", f"failed to read params.json: {e}"

    # 检查是否是 ONNX 模型
    model_file = params.get("modelFile", "")
    if model_file.endswith(".onnx"):
        # ONNX 模型配置通常正确，跳过
        return "SKIP", "ONNX model (already correct)"

    # 检查是否是 PyTorch 模型
    if not model_file.endswith(".pth"):
        return "SKIP", f"unknown model type: {model_file}"

    # 读取实际模型文件
    model_path = os.path.join(model_dir, model_file)
    if not os.path.exists(model_path):
        return "ERROR", f"model file not found: {model_file}"

    # 获取真实维度
    emb_channels, sampling_rate, f0 = get_model_dimension(model_path)
    if emb_channels is None:
        return "ERROR", "failed to read model dimension"

    # 检查是否需要修复
    current_emb = params.get("embChannels", 0)
    if current_emb == emb_channels:
        # 维度正确，但可能缺少其他字段
        needs_fix = False
        for field in ["embOutputLayer", "useFinalProj", "embedder", "f0", "samplingRate"]:
            if field not in params:
                needs_fix = True
                break

        if not needs_fix:
            return "SKIP", "already correct"

    # 修复配置
    old_emb = params.get("embChannels", "unknown")

    # 更新维度相关配置
    params["embChannels"] = emb_channels
    params["f0"] = f0
    params["samplingRate"] = sampling_rate

    # 根据维度配置其他参数
    if emb_channels == 256:
        params["embOutputLayer"] = 9
        params["useFinalProj"] = True
        params["embedder"] = "contentvec"
        dim_desc = "256-dim (ContentVec)"
    elif emb_channels == 768:
        params["embOutputLayer"] = 12
        params["useFinalProj"] = False
        params["embedder"] = "hubert_base"
        dim_desc = "768-dim (HuBERT-base)"
    else:
        # 未知维度，使用保守配置
        params["embOutputLayer"] = 12
        params["useFinalProj"] = False
        params["embedder"] = "hubert_base"
        dim_desc = f"{emb_channels}-dim (unknown)"

    # 检查索引文件
    if "indexFile" not in params or not params["indexFile"]:
        # 查找目录下的 .index 文件
        index_files = [f for f in os.listdir(model_dir) if f.endswith('.index')]
        if index_files:
            params["indexFile"] = index_files[0]
            params["defaultIndexRatio"] = 0.3
        else:
            params["indexFile"] = ""
            params["defaultIndexRatio"] = 0
    else:
        # 有索引文件，确保有默认比例
        if "defaultIndexRatio" not in params:
            params["defaultIndexRatio"] = 0.3

    # 确保有默认调音值
    if "defaultTune" not in params:
        params["defaultTune"] = 0
    if "defaultProtect" not in params:
        params["defaultProtect"] = 0.5

    # 保存修复后的配置
    try:
        with open(params_path, 'w', encoding='utf-8') as f:
            json.dump(params, f, indent=4, ensure_ascii=False)
    except Exception as e:
        return "ERROR", f"failed to save params.json: {e}"

    return "FIXED", f"{old_emb} -> {dim_desc}"

def main():
    """主函数：扫描并修复所有模型"""
    print("="*60)
    print("修复已有模型的 params.json 配置")
    print("="*60)
    print()

    # 检查 model_dir 是否存在
    if not os.path.exists(MODEL_DIR_BASE):
        print(f"[ERROR] Model directory not found: {MODEL_DIR_BASE}")
        return

    # 扫描所有模型槽位
    model_slots = []
    for item in os.listdir(MODEL_DIR_BASE):
        item_path = os.path.join(MODEL_DIR_BASE, item)
        if os.path.isdir(item_path) and item.isdigit():
            model_slots.append(int(item))

    model_slots.sort()

    if not model_slots:
        print("[WARN] No model slots found in model_dir/")
        return

    print(f"Found {len(model_slots)} model slot(s): {model_slots}")
    print()

    # 统计结果
    fixed_count = 0
    skip_count = 0
    error_count = 0

    # 逐个处理
    for slot in model_slots:
        print(f"Model {slot}:", end=" ")
        status, message = fix_model_params(slot)

        if status == "FIXED":
            print(f"[FIXED] {message}")
            fixed_count += 1
        elif status == "SKIP":
            print(f"[SKIP] {message}")
            skip_count += 1
        elif status == "ERROR":
            print(f"[ERROR] {message}")
            error_count += 1

    # 输出总结
    print()
    print("="*60)
    print("修复完成")
    print("="*60)
    print(f"  - Fixed: {fixed_count}")
    print(f"  - Skipped: {skip_count}")
    print(f"  - Errors: {error_count}")
    print()

    if fixed_count > 0:
        print("[INFO] 请重启服务器以应用修复")

if __name__ == "__main__":
    main()
