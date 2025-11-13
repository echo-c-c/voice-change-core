"""
模型同步管理器
负责在启动时同步本地模型与远程服务器
- 下载新增模型
- 删除已移除的模型
- 验证现有模型完整性
"""
import os
import sys
import json
import hashlib
import shutil
import requests
from typing import Dict, List, Optional
from pathlib import Path


class ModelSyncManager:
    """模型同步管理器"""
    
    def __init__(self, license_server_url: str, machine_id: str, model_dir: str):
        """
        初始化模型同步管理器
        
        Args:
            license_server_url: 授权服务器URL
            machine_id: 机器唯一标识
            model_dir: 本地模型目录
        """
        self.license_server_url = license_server_url.rstrip('/')
        self.machine_id = machine_id
        self.model_dir = model_dir
        self.timeout = (10, 30)  # 连接超时10秒，读取超时30秒
        
        # 确保模型目录存在
        os.makedirs(self.model_dir, exist_ok=True)
    
    def sync_models(self) -> Dict:
        """
        同步模型（主函数）
        
        Returns:
            同步结果统计
        """
        print("\n" + "=" * 70)
        print("Model Synchronization Started")
        print("模型同步开始")
        print("=" * 70)
        
        result = {
            'total_remote': 0,
            'total_local': 0,
            'downloaded': 0,
            'deleted': 0,
            'verified': 0,
            'errors': []
        }
        
        try:
            # 1. 获取远程模型列表
            print("\n[1/5] Fetching remote model list...")
            print("正在获取远程模型列表...")
            remote_models = self._get_remote_models()
            result['total_remote'] = len(remote_models)
            print(f"Found {len(remote_models)} models on server")
            print(f"服务器上找到 {len(remote_models)} 个模型")
            
            # 2. 获取本地模型列表
            print("\n[2/5] Scanning local models...")
            print("正在扫描本地模型...")
            local_models = self._get_local_models()
            result['total_local'] = len(local_models)
            print(f"Found {len(local_models)} models locally")
            print(f"本地找到 {len(local_models)} 个模型")
            
            # 3. 计算差异
            print("\n[3/5] Calculating differences...")
            print("正在计算差异...")
            remote_slots = {m['slot_index']: m for m in remote_models}
            local_slots = set(local_models.keys())
            
            to_download = set(remote_slots.keys()) - local_slots
            to_delete = local_slots - set(remote_slots.keys())
            to_verify = local_slots & set(remote_slots.keys())
            
            print(f"  - To download: {len(to_download)} models")
            print(f"  - To delete: {len(to_delete)} models")
            print(f"  - To verify: {len(to_verify)} models")
            print(f"  - 需要下载: {len(to_download)} 个模型")
            print(f"  - 需要删除: {len(to_delete)} 个模型")
            print(f"  - 需要验证: {len(to_verify)} 个模型")
            
            # 4. 下载新增模型
            if to_download:
                print("\n[4/5] Downloading new models...")
                print("正在下载新增模型...")
                for slot_index in sorted(to_download):
                    try:
                        model = remote_slots[slot_index]
                        print(f"\n  [{result['downloaded']+1}/{len(to_download)}] Downloading slot {slot_index}: {model['name']}")
                        print(f"  正在下载槽位 {slot_index}: {model['name']}")
                        self._download_model(model)
                        result['downloaded'] += 1
                        print(f"  ✓ Downloaded successfully")
                    except Exception as e:
                        error_msg = f"Failed to download slot {slot_index}: {str(e)}"
                        print(f"  ✗ {error_msg}")
                        result['errors'].append(error_msg)
            else:
                print("\n[4/5] No new models to download")
                print("没有需要下载的新模型")
            
            # 5. 验证现有模型
            if to_verify:
                print("\n[5/5] Verifying existing models...")
                print("正在验证现有模型...")
                for slot_index in sorted(to_verify):
                    try:
                        remote_model = remote_slots[slot_index]
                        local_model = local_models[slot_index]
                        
                        # 验证MD5
                        if remote_model.get('md5_hash'):
                            model_path = os.path.join(self.model_dir, str(slot_index), local_model.get('modelFile', ''))
                            if os.path.exists(model_path):
                                local_md5 = self._calculate_file_md5(model_path)
                                if local_md5 != remote_model['md5_hash']:
                                    # MD5不匹配，重新下载
                                    print(f"  Slot {slot_index}: MD5 mismatch, re-downloading...")
                                    print(f"  槽位 {slot_index}: MD5不匹配，重新下载...")
                                    self._delete_local_model(slot_index)
                                    self._download_model(remote_model)
                                    result['downloaded'] += 1
                                else:
                                    result['verified'] += 1
                            else:
                                # 文件不存在，重新下载
                                print(f"  Slot {slot_index}: Model file missing, re-downloading...")
                                print(f"  槽位 {slot_index}: 模型文件缺失，重新下载...")
                                self._download_model(remote_model)
                                result['downloaded'] += 1
                        else:
                            result['verified'] += 1
                    except Exception as e:
                        error_msg = f"Failed to verify slot {slot_index}: {str(e)}"
                        print(f"  ✗ {error_msg}")
                        result['errors'].append(error_msg)
                        
                print(f"  Verified {result['verified']} models")
                print(f"  已验证 {result['verified']} 个模型")
            else:
                print("\n[5/5] No models to verify")
                print("没有需要验证的模型")
            
            # 6. 删除已移除的模型
            if to_delete:
                print("\n[6/5] Deleting removed models...")
                print("正在删除已移除的模型...")
                for slot_index in sorted(to_delete):
                    try:
                        print(f"  Deleting slot {slot_index}...")
                        print(f"  正在删除槽位 {slot_index}...")
                        self._delete_local_model(slot_index)
                        result['deleted'] += 1
                        print(f"  ✓ Deleted successfully")
                    except Exception as e:
                        error_msg = f"Failed to delete slot {slot_index}: {str(e)}"
                        print(f"  ✗ {error_msg}")
                        result['errors'].append(error_msg)
            else:
                print("\n[6/5] No models to delete")
                print("没有需要删除的模型")
            
            # 打印同步结果
            print("\n" + "=" * 70)
            print("Model Synchronization Completed")
            print("模型同步完成")
            print("=" * 70)
            print(f"  - Remote models: {result['total_remote']}")
            print(f"  - Local models (before): {result['total_local']}")
            print(f"  - Downloaded: {result['downloaded']}")
            print(f"  - Verified: {result['verified']}")
            print(f"  - Deleted: {result['deleted']}")
            print(f"  - Errors: {len(result['errors'])}")
            print(f"  - 远程模型: {result['total_remote']}")
            print(f"  - 本地模型（同步前）: {result['total_local']}")
            print(f"  - 已下载: {result['downloaded']}")
            print(f"  - 已验证: {result['verified']}")
            print(f"  - 已删除: {result['deleted']}")
            print(f"  - 错误数: {len(result['errors'])}")
            print("=" * 70 + "\n")
            
            return result
            
        except Exception as e:
            print(f"\n✗ Model synchronization failed: {str(e)}")
            print(f"模型同步失败: {str(e)}")
            result['errors'].append(f"Sync failed: {str(e)}")
            return result
    
    def _get_remote_models(self) -> List[Dict]:
        """获取远程模型列表"""
        try:
            url = f"{self.license_server_url}/api/v1/models/list"
            params = {'machine_id': self.machine_id}
            
            response = requests.get(url, params=params, timeout=self.timeout)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('models', [])
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            raise Exception(f"Failed to get remote models: {str(e)}")
    
    def _get_local_models(self) -> Dict[int, Dict]:
        """获取本地模型列表"""
        local_models = {}
        
        try:
            # 扫描model_dir目录
            if not os.path.exists(self.model_dir):
                return local_models
            
            for item in os.listdir(self.model_dir):
                slot_path = os.path.join(self.model_dir, item)
                
                # 检查是否是数字目录（槽位）
                if os.path.isdir(slot_path) and item.isdigit():
                    slot_index = int(item)
                    
                    # 检查params.json是否存在
                    params_file = os.path.join(slot_path, 'params.json')
                    if os.path.exists(params_file):
                        try:
                            with open(params_file, 'r', encoding='utf-8') as f:
                                params = json.load(f)
                                local_models[slot_index] = params
                        except:
                            pass
            
            return local_models
            
        except Exception as e:
            raise Exception(f"Failed to scan local models: {str(e)}")
    
    def _download_model(self, model: Dict):
        """下载单个模型"""
        slot_index = model['slot_index']
        model_dir = os.path.join(self.model_dir, str(slot_index))
        
        # 创建目录
        os.makedirs(model_dir, exist_ok=True)
        
        try:
            # 1. 下载params.json
            params_url = f"{self.license_server_url}/api/v1/models/params/{slot_index}"
            params_response = requests.get(
                params_url,
                params={'machine_id': self.machine_id},
                timeout=self.timeout
            )
            
            if params_response.status_code == 200:
                params_data = params_response.json()
                params = params_data.get('params', {})
                
                # 保存params.json
                params_file = os.path.join(model_dir, 'params.json')
                with open(params_file, 'w', encoding='utf-8') as f:
                    json.dump(params, f, indent=4, ensure_ascii=False)
            else:
                raise Exception(f"Failed to download params: HTTP {params_response.status_code}")
            
            # 2. 下载模型文件
            model_url = f"{self.license_server_url}/api/v1/models/download/{slot_index}"
            model_response = requests.get(
                model_url,
                params={'machine_id': self.machine_id, 'file_type': 'model'},
                timeout=(30, 300),  # 模型文件可能较大，增加超时时间
                stream=True
            )
            
            if model_response.status_code == 200:
                model_filename = model.get('model_filename', f'model_{slot_index}.onnx')
                model_path = os.path.join(model_dir, model_filename)
                
                # 流式下载（支持大文件）
                file_size = int(model_response.headers.get('content-length', 0))
                downloaded = 0
                
                with open(model_path, 'wb') as f:
                    for chunk in model_response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            # 显示进度
                            if file_size > 0:
                                progress = (downloaded / file_size) * 100
                                print(f"    Progress: {progress:.1f}% ({downloaded}/{file_size} bytes)", end='\r')
                
                print()  # 换行
            else:
                raise Exception(f"Failed to download model file: HTTP {model_response.status_code}")
            
            # 3. 下载缩略图（如果存在）
            if model.get('thumbnail_filename'):
                try:
                    thumbnail_url = f"{self.license_server_url}/api/v1/models/download/{slot_index}"
                    thumbnail_response = requests.get(
                        thumbnail_url,
                        params={'machine_id': self.machine_id, 'file_type': 'thumbnail'},
                        timeout=self.timeout
                    )

                    if thumbnail_response.status_code == 200:
                        thumbnail_path = os.path.join(model_dir, model['thumbnail_filename'])
                        with open(thumbnail_path, 'wb') as f:
                            f.write(thumbnail_response.content)
                except:
                    pass  # 缩略图下载失败不影响模型使用

            # 4. 下载 index 文件（如果存在，用于 RVC 模型特征检索）
            if model.get('index_filename'):
                try:
                    print(f"    Downloading index file: {model['index_filename']}")
                    index_url = f"{self.license_server_url}/api/v1/models/download/{slot_index}"
                    index_response = requests.get(
                        index_url,
                        params={'machine_id': self.machine_id, 'file_type': 'index'},
                        timeout=(30, 180),  # index 文件可能较大，增加超时时间
                        stream=True
                    )

                    if index_response.status_code == 200:
                        index_path = os.path.join(model_dir, model['index_filename'])

                        # 流式下载 index 文件
                        index_file_size = int(index_response.headers.get('content-length', 0))
                        index_downloaded = 0

                        with open(index_path, 'wb') as f:
                            for chunk in index_response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                                    index_downloaded += len(chunk)
                                    # 显示进度
                                    if index_file_size > 0:
                                        progress = (index_downloaded / index_file_size) * 100
                                        print(f"    Index progress: {progress:.1f}% ({index_downloaded}/{index_file_size} bytes)", end='\r')

                        print()  # 换行
                        print(f"    ✓ Index file downloaded: {model['index_filename']}")
                    else:
                        print(f"    ⚠ Index file download failed (HTTP {index_response.status_code})")
                except Exception as e:
                    print(f"    ⚠ Index file download error: {str(e)}")
                    pass  # index 文件下载失败不影响模型基本使用（但可能影响音质）
            
        except Exception as e:
            # 下载失败，清理目录
            if os.path.exists(model_dir):
                shutil.rmtree(model_dir, ignore_errors=True)
            raise Exception(f"Download failed: {str(e)}")
    
    def _delete_local_model(self, slot_index: int):
        """删除本地模型"""
        model_dir = os.path.join(self.model_dir, str(slot_index))
        if os.path.exists(model_dir):
            shutil.rmtree(model_dir)
    
    def _calculate_file_md5(self, file_path: str) -> str:
        """计算文件MD5哈希"""
        md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                md5.update(chunk)
        return md5.hexdigest()


if __name__ == '__main__':
    # 测试模型同步
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python model_sync.py <license_server_url> <machine_id>")
        print("Example: python model_sync.py http://42.194.185.115:8000 abc123")
        sys.exit(1)
    
    server_url = sys.argv[1]
    machine_id = sys.argv[2]
    model_dir = os.path.join(os.path.dirname(__file__), 'model_dir')
    
    sync_manager = ModelSyncManager(server_url, machine_id, model_dir)
    result = sync_manager.sync_models()
    
    print("\nSync Result:")
    print(json.dumps(result, indent=2))

