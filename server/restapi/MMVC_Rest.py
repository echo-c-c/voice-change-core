import os
import sys

from restapi.mods.trustedorigin import TrustedOriginMiddleware
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from typing import Callable, Optional, Sequence, Literal
from mods.log_control import VoiceChangaerLogger
from voice_changer.VoiceChangerManager import VoiceChangerManager

from restapi.MMVC_Rest_Hello import MMVC_Rest_Hello
from restapi.MMVC_Rest_VoiceChanger import MMVC_Rest_VoiceChanger
from restapi.MMVC_Rest_Fileuploader import MMVC_Rest_Fileuploader
from restapi.MMVC_Rest_Auth import router as auth_router
from restapi.MMVC_Rest_ModelSelfCheck import MMVC_Rest_ModelSelfCheck
from const import MODEL_DIR_STATIC, UPLOAD_DIR, getFrontendPath, TMP_DIR
from voice_changer.utils.VoiceChangerParams import VoiceChangerParams

logger = VoiceChangaerLogger.get_instance().getLogger()


class ValidationErrorLoggingRoute(APIRoute):
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()

        async def custom_route_handler(request: Request) -> Response:
            try:
                return await original_route_handler(request)
            except RequestValidationError as exc:  # type: ignore
                print("Exception", request.url, str(exc))
                body = await request.body()
                detail = {"errors": exc.errors(), "body": body.decode()}
                raise HTTPException(status_code=422, detail=detail)

        return custom_route_handler


class MMVC_Rest:
    _instance = None

    @classmethod
    def get_instance(
        cls,
        voiceChangerManager: VoiceChangerManager,
        voiceChangerParams: VoiceChangerParams,
        allowedOrigins: Optional[Sequence[str]] = None,
        port: Optional[int] = None,
    ):
        if cls._instance is None:
            logger.info("[Voice Changer] MMVC_Rest initializing...")
            app_fastapi = FastAPI()
            app_fastapi.router.route_class = ValidationErrorLoggingRoute
            app_fastapi.add_middleware(
                TrustedOriginMiddleware,
                allowed_origins=allowedOrigins,
                port=port
            )
            
            # ============ 关机端点 ============
            # 采用延时退出，先返回响应，再终止 Python 进程，避免响应丢失。
            from threading import Timer
            async def shutdown_handler(request: Request):  # type: ignore
                # 仅允许本机调用
                try:
                    client_host = request.client.host if request and request.client else ""
                except Exception:
                    client_host = ""
                if client_host not in ("127.0.0.1", "::1", "localhost"):
                    raise HTTPException(status_code=403, detail="Forbidden: shutdown is allowed only from localhost")
                logger.info(f"[Voice Changer] Shutdown requested from {client_host}")
                def _exit():
                    try:
                        import os
                        os._exit(0)
                    except Exception:
                        pass
                Timer(0.2, _exit).start()
                return {"status": "OK", "message": "Server will shutdown"}
            app_fastapi.add_api_route("/shutdown", shutdown_handler, methods=["POST", "GET"])
            
            # ============ 添加授权中间件 ============
            @app_fastapi.middleware("http")
            async def auth_middleware(request: Request, call_next):
                # 跳过静态文件、授权相关API和Voice Changer核心API
                if (request.url.path.startswith("/front") or
                    request.url.path.startswith("/trainer") or
                    request.url.path.startswith("/recorder") or
                    request.url.path.startswith("/tmp") or
                    request.url.path.startswith("/upload_dir") or
                    request.url.path.startswith("/model_dir") or
                    request.url.path.startswith(f"/{voiceChangerParams.model_dir}") or
                    request.url.path.startswith("/api/v1/auth") or  # 跳过用户认证API
                    request.url.path.startswith("/api/v1/system/config") or  # 跳过系统配置API
                    request.url.path.startswith("/info") or  # Voice Changer信息API
                    request.url.path.startswith("/api/v1/models/self-check") or  # 模型自检API
                    request.url.path.startswith("/api/voice-changer") or  # Voice Changer所有API
                    request.url.path.startswith("/api/uploader") or  # 文件上传API
                    request.url.path == "/" or
                    request.url.path.endswith(".html") or
                    request.url.path.endswith(".js") or
                    request.url.path.endswith(".css") or
                    request.url.path.endswith(".svg") or
                    request.url.path.endswith(".png") or
                    request.url.path.endswith(".jpg") or
                    request.url.path.endswith(".wasm") or
                    request.url.path == "/shutdown"  # 允许关机端点直接通过
                ):
                    return await call_next(request)

                # 检查授权状态
                authorized = os.environ.get('VC_AUTHORIZED', '0')
                should_stop = os.environ.get('VC_SHOULD_STOP', '0')

                if authorized != '1' or should_stop == '1':
                    logger.warning(f"Unauthorized API access attempt: {request.url.path}")
                    raise HTTPException(
                        status_code=401,
                        detail="未授权：需要有效的授权码 / Unauthorized: Valid license required"
                    )

                return await call_next(request)

            app_fastapi.mount(
                "/front",
                StaticFiles(directory=f"{getFrontendPath()}", html=True),
                name="static",
            )

            app_fastapi.mount(
                "/trainer",
                StaticFiles(directory=f"{getFrontendPath()}", html=True),
                name="static",
            )

            app_fastapi.mount(
                "/recorder",
                StaticFiles(directory=f"{getFrontendPath()}", html=True),
                name="static",
            )
            app_fastapi.mount("/tmp", StaticFiles(directory=f"{TMP_DIR}"), name="static")
            app_fastapi.mount("/upload_dir", StaticFiles(directory=f"{UPLOAD_DIR}"), name="static")
            try:
                app_fastapi.mount("/model_dir_static", StaticFiles(directory=f"{MODEL_DIR_STATIC}"), name="static")
            except Exception as e:
                print("Locating model_dir_static failed", e)

            if sys.platform.startswith("darwin"):
                p1 = os.path.dirname(sys._MEIPASS)
                p2 = os.path.dirname(p1)
                p3 = os.path.dirname(p2)
                model_dir = os.path.join(p3, voiceChangerParams.model_dir)
                print("mac model_dir:", model_dir)
                app_fastapi.mount(
                    f"/{voiceChangerParams.model_dir}",
                    StaticFiles(directory=model_dir),
                    name="static",
                )
            else:
                app_fastapi.mount(
                    f"/{voiceChangerParams.model_dir}",
                    StaticFiles(directory=voiceChangerParams.model_dir),
                    name="static",
                )

            restHello = MMVC_Rest_Hello()
            app_fastapi.include_router(restHello.router)
            restVoiceChanger = MMVC_Rest_VoiceChanger(voiceChangerManager)
            app_fastapi.include_router(restVoiceChanger.router)
            fileUploader = MMVC_Rest_Fileuploader(voiceChangerManager)
            app_fastapi.include_router(fileUploader.router)
            # 添加用户认证路由
            app_fastapi.include_router(auth_router)
            # 模型自检路由
            modelSelfCheck = MMVC_Rest_ModelSelfCheck(voiceChangerManager)
            app_fastapi.include_router(modelSelfCheck.router)

            cls._instance = app_fastapi
            logger.info("[Voice Changer] MMVC_Rest initializing... done.")
            return cls._instance

        return cls._instance
