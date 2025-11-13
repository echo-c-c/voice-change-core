"""
启动状态管理器
用于追踪授权检查和模型同步的状态
前端可以通过API查询当前状态
"""
from typing import Dict, Optional, Callable
from datetime import datetime
import threading


class StartupStatus:
    """启动状态管理器（单例）"""

    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        # 授权状态
        self.auth_status = "pending"  # pending, checking, passed, failed
        self.auth_message = ""
        self.auth_error = None
        self.is_authorized = False
        self.licenses = []

        # 模型同步状态
        self.model_sync_status = "pending"  # pending, syncing, completed, failed
        self.model_sync_message = ""
        self.model_sync_error = None
        self.model_sync_progress = {
            'total_remote': 0,
            'total_local': 0,
            'downloaded': 0,
            'verified': 0,
            'deleted': 0,
            'current_operation': '',
            'current_file': '',
            'current_progress': 0,  # 当前文件下载进度 (0-100)
        }

        # 整体状态
        self.server_ready = False
        self.startup_time = datetime.now()

        # 状态变更回调
        self._callbacks = []

    @classmethod
    def get_instance(cls):
        """获取单例实例"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def add_callback(self, callback: Callable):
        """添加状态变更回调"""
        self._callbacks.append(callback)

    def _notify_callbacks(self):
        """通知所有回调"""
        for callback in self._callbacks:
            try:
                callback(self.get_status())
            except Exception as e:
                print(f"Error in status callback: {e}")

    # ============ 授权状态管理 ============

    def set_auth_checking(self):
        """设置授权检查中"""
        self.auth_status = "checking"
        self.auth_message = "正在检查授权..."
        self._notify_callbacks()

    def set_auth_passed(self, licenses: list):
        """设置授权通过"""
        self.auth_status = "passed"
        self.is_authorized = True
        self.licenses = licenses
        self.auth_message = f"授权验证成功，活跃授权数：{len(licenses)}"
        self.auth_error = None
        self._notify_callbacks()

    def set_auth_failed(self, error: str):
        """设置授权失败"""
        self.auth_status = "failed"
        self.is_authorized = False
        self.auth_message = "授权验证失败"
        self.auth_error = error
        self._notify_callbacks()

    # ============ 模型同步状态管理 ============

    def set_model_sync_syncing(self, message: str = ""):
        """设置模型同步中"""
        self.model_sync_status = "syncing"
        self.model_sync_message = message or "正在同步模型..."
        self._notify_callbacks()

    def set_model_sync_completed(self, result: Dict):
        """设置模型同步完成"""
        self.model_sync_status = "completed"
        self.model_sync_message = f"模型同步完成：已下载 {result.get('downloaded', 0)} 个，已验证 {result.get('verified', 0)} 个"
        self.model_sync_error = None

        # 更新进度信息
        self.model_sync_progress.update({
            'total_remote': result.get('total_remote', 0),
            'total_local': result.get('total_local', 0),
            'downloaded': result.get('downloaded', 0),
            'verified': result.get('verified', 0),
            'deleted': result.get('deleted', 0),
            'current_operation': 'completed',
            'current_file': '',
            'current_progress': 100,
        })

        self._notify_callbacks()

    def set_model_sync_failed(self, error: str):
        """设置模型同步失败"""
        self.model_sync_status = "failed"
        self.model_sync_message = "模型同步失败"
        self.model_sync_error = error
        self._notify_callbacks()

    def update_model_sync_progress(
        self,
        operation: str = "",
        file_name: str = "",
        progress: int = 0,
        **kwargs
    ):
        """
        更新模型同步进度

        Args:
            operation: 当前操作 (如: "downloading", "verifying")
            file_name: 当前文件名
            progress: 当前进度 (0-100)
            **kwargs: 其他进度信息
        """
        if operation:
            self.model_sync_progress['current_operation'] = operation
        if file_name:
            self.model_sync_progress['current_file'] = file_name
        if progress >= 0:
            self.model_sync_progress['current_progress'] = progress

        # 更新其他字段
        for key, value in kwargs.items():
            if key in self.model_sync_progress:
                self.model_sync_progress[key] = value

        self._notify_callbacks()

    # ============ 整体状态管理 ============

    def set_server_ready(self):
        """设置服务器就绪"""
        self.server_ready = True
        self._notify_callbacks()

    def is_ready(self) -> bool:
        """检查服务器是否完全就绪"""
        return (
            self.server_ready and
            self.auth_status in ["passed", "failed"] and  # 授权检查完成（无论成功失败）
            self.model_sync_status in ["completed", "failed"]  # 模型同步完成（无论成功失败）
        )

    def get_status(self) -> Dict:
        """获取完整状态"""
        return {
            # 整体状态
            'server_ready': self.server_ready,
            'is_ready': self.is_ready(),
            'startup_time': self.startup_time.isoformat(),

            # 授权状态
            'auth': {
                'status': self.auth_status,
                'message': self.auth_message,
                'error': self.auth_error,
                'is_authorized': self.is_authorized,
                'licenses_count': len(self.licenses),
                'licenses': self.licenses,
            },

            # 模型同步状态
            'model_sync': {
                'status': self.model_sync_status,
                'message': self.model_sync_message,
                'error': self.model_sync_error,
                'progress': self.model_sync_progress.copy(),
            }
        }


# 全局单例实例
startup_status = StartupStatus.get_instance()
