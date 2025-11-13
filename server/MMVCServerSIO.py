import sys

from distutils.util import strtobool
from datetime import datetime
import socket
import platform
import os
import argparse
import webbrowser
import time
from Exceptions import WeightDownladException
from downloader.SampleDownloader import downloadInitialSamples
from downloader.WeightDownloader import downloadWeight
from voice_changer.VoiceChangerParamsManager import VoiceChangerParamsManager

from voice_changer.utils.VoiceChangerParams import VoiceChangerParams

import uvicorn
from mods.ssl import create_self_signed_cert
from voice_changer.VoiceChangerManager import VoiceChangerManager
from sio.MMVC_SocketIOApp import MMVC_SocketIOApp
from restapi.MMVC_Rest import MMVC_Rest
from const import (
    SSL_KEY_DIR,
)
import subprocess
import multiprocessing as mp
import threading

from mods.log_control import VoiceChangaerLogger


if __name__ == "__main__":
    VoiceChangaerLogger.get_instance().initialize(initialize=True)
else:
    VoiceChangaerLogger.get_instance().initialize(initialize=False)


logger = VoiceChangaerLogger.get_instance().getLogger()
logger.debug(f"---------------- Booting PHASE :{__name__} -----------------")


def setupArgParser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--logLevel", type=str, default="error", help="Log level info|critical|error. (default: error)")
    parser.add_argument("-p", type=int, default=18888, help="port")
    parser.add_argument("--https", type=strtobool, default=False, help="use https")
    parser.add_argument("--test_connect", type=str, default="8.8.8.8", help="test connect to detect ip in https mode. default 8.8.8.8")
    parser.add_argument("--httpsKey", type=str, default="ssl.key", help="path for the key of https")
    parser.add_argument("--httpsCert", type=str, default="ssl.cert", help="path for the cert of https")
    parser.add_argument("--httpsSelfSigned", type=strtobool, default=True, help="generate self-signed certificate")

    parser.add_argument("--model_dir", type=str, default="model_dir", help="path to model files")
    parser.add_argument("--sample_mode", type=str, default="production", help="rvc_sample_mode")

    parser.add_argument("--content_vec_500", type=str, default="pretrain/checkpoint_best_legacy_500.pt", help="path to content_vec_500 model(pytorch)")
    parser.add_argument("--content_vec_500_onnx", type=str, default="pretrain/content_vec_500.onnx", help="path to content_vec_500 model(onnx)")
    parser.add_argument("--content_vec_500_onnx_on", type=strtobool, default=True, help="use or not onnx for  content_vec_500")
    parser.add_argument("--hubert_base", type=str, default="pretrain/hubert_base.pt", help="path to hubert_base model(pytorch)")
    parser.add_argument("--hubert_base_jp", type=str, default="pretrain/rinna_hubert_base_jp.pt", help="path to hubert_base_jp model(pytorch)")
    parser.add_argument("--hubert_soft", type=str, default="pretrain/hubert/hubert-soft-0d54a1f4.pt", help="path to hubert_soft model(pytorch)")
    parser.add_argument("--whisper_tiny", type=str, default="pretrain/whisper_tiny.pt", help="path to hubert_soft model(pytorch)")
    parser.add_argument("--nsf_hifigan", type=str, default="pretrain/nsf_hifigan/model", help="path to nsf_hifigan model(pytorch)")
    parser.add_argument("--crepe_onnx_full", type=str, default="pretrain/crepe_onnx_full.onnx", help="path to crepe_onnx_full")
    parser.add_argument("--crepe_onnx_tiny", type=str, default="pretrain/crepe_onnx_tiny.onnx", help="path to crepe_onnx_tiny")
    parser.add_argument("--rmvpe", type=str, default="pretrain/rmvpe.pt", help="path to rmvpe")
    parser.add_argument("--rmvpe_onnx", type=str, default="pretrain/rmvpe.onnx", help="path to rmvpe onnx")

    parser.add_argument("--host", type=str, default='127.0.0.1', help="IP address of the network interface to listen for HTTP connections. Specify 0.0.0.0 to listen on all interfaces.")
    parser.add_argument("--allowed-origins", action='append', default=[], help="List of URLs to allow connection from, i.e. https://example.com. Allows http(s)://127.0.0.1:{port} and http(s)://localhost:{port} by default.")

    return parser


def printMessage(message, level=0):
    pf = platform.system()
    if pf == "Windows":
        if level == 0:
            message = f"{message}"
        elif level == 1:
            message = f"    {message}"
        elif level == 2:
            message = f"    {message}"
        else:
            message = f"    {message}"
    else:
        if level == 0:
            message = f"\033[17m{message}\033[0m"
        elif level == 1:
            message = f"\033[34m    {message}\033[0m"
        elif level == 2:
            message = f"\033[32m    {message}\033[0m"
        else:
            message = f"\033[47m    {message}\033[0m"
    logger.info(message)


parser = setupArgParser()
args, unknown = parser.parse_known_args()
voiceChangerParams = VoiceChangerParams(
    model_dir=args.model_dir,
    content_vec_500=args.content_vec_500,
    content_vec_500_onnx=args.content_vec_500_onnx,
    content_vec_500_onnx_on=args.content_vec_500_onnx_on,
    hubert_base=args.hubert_base,
    hubert_base_jp=args.hubert_base_jp,
    hubert_soft=args.hubert_soft,
    nsf_hifigan=args.nsf_hifigan,
    crepe_onnx_full=args.crepe_onnx_full,
    crepe_onnx_tiny=args.crepe_onnx_tiny,
    rmvpe=args.rmvpe,
    rmvpe_onnx=args.rmvpe_onnx,
    sample_mode=args.sample_mode,
    whisper_tiny=args.whisper_tiny,
)
vcparams = VoiceChangerParamsManager.get_instance()
vcparams.setParams(voiceChangerParams)

printMessage(f"Booting PHASE :{__name__}", level=2)

HOST = args.host
PORT = args.p


def localServer(logLevel: str = "critical", key_path: str | None = None, cert_path: str | None = None):
    try:
        # 为了支持 Web 端优雅关机，默认关闭 uvicorn 的自动重载（否则子进程退出会被监视进程立即拉起）。
        RELOAD = True
        try:
            RELOAD = True if os.environ.get("VC_RELOAD", "0") == "1" else False
        except Exception:
            RELOAD = False
        uvicorn.run(
            f"{os.path.basename(__file__)[:-3]}:app_socketio",
            host=HOST,
            port=int(PORT),
            reload=RELOAD,
            ssl_keyfile=key_path,
            ssl_certfile=cert_path,
            log_level=logLevel,
        )
    except Exception as e:
        logger.error(f"[Voice Changer] Web Server Launch Exception, {e}")


if __name__ == "MMVCServerSIO":
    mp.freeze_support()

    voiceChangerManager = VoiceChangerManager.get_instance(voiceChangerParams)
    app_fastapi = MMVC_Rest.get_instance(voiceChangerManager, voiceChangerParams, args.allowed_origins, PORT)
    app_socketio = MMVC_SocketIOApp.get_instance(app_fastapi, voiceChangerManager, args.allowed_origins, PORT)


if __name__ == "__mp_main__":
    # printMessage("サーバプロセスを起動しています。", level=2)
    printMessage("The server process is starting up.", level=2)

if __name__ == "__main__":
    mp.freeze_support()

    logger.debug(args)

    printMessage(f"PYTHON:{sys.version}", level=2)
    
    # ============ 授权检查 ============
    printMessage("=" * 70, level=1)
    printMessage("Voice Changer Authorization Check", level=2)
    printMessage("Voice Changer 授权检查", level=2)
    printMessage("=" * 70, level=1)
    
    try:
        from license_checker import LicenseChecker
        
        # 从环境变量读取授权服务器地址，默认使用远程服务器
        license_server_url = os.environ.get('LICENSE_SERVER_URL', 'http://42.194.185.115:8000')
        
        printMessage(f"License server URL: {license_server_url}", level=2)
        printMessage(f"授权服务器地址: {license_server_url}", level=2)
        
        # 创建授权检查器（带重试和超时配置）
        checker = LicenseChecker(
            license_server_url=license_server_url,
            connect_timeout=10,   # 连接超时10秒
            read_timeout=30,      # 读取超时30秒
            max_retries=3,        # 最大重试3次
            retry_backoff=1.0,    # 指数退避基数1秒
            check_interval=3600   # 定期检查间隔1小时
        )
        
        # 测试授权服务器连接
        printMessage("Testing connection to license server...", level=2)
        printMessage("正在测试授权服务器连接...", level=2)
        
        if not checker.test_connection():
            printMessage("WARNING: Cannot connect to license server!", level=2)
            printMessage("警告：无法连接到授权服务器！", level=2)
            printMessage("Please check:", level=2)
            printMessage("请检查：", level=2)
            printMessage(f"  1. License server is running: {license_server_url}", level=2)
            printMessage(f"  1. 授权服务器是否运行: {license_server_url}", level=2)
            printMessage(f"  2. Network connectivity", level=2)
            printMessage(f"  2. 网络连接是否正常", level=2)
            printMessage(f"  3. Firewall settings", level=2)
            printMessage(f"  3. 防火墙设置", level=2)
            printMessage("", level=2)
            printMessage("Proceeding without authorization check (not recommended for production)", level=2)
            printMessage("继续启动（不推荐在生产环境使用）...", level=2)
            os.environ['VC_AUTHORIZED'] = '0'
        else:
            # 检查授权状态
            printMessage("Checking authorization status...", level=2)
            printMessage("正在检查授权状态...", level=2)
            
            if not checker.check_authorization():
                printMessage("Authorization required. Opening authorization page...", level=2)
                printMessage("需要授权。正在打开授权页面...", level=2)
                
                # 打开授权页面
                checker.open_auth_page()
                
                # 等待用户激活授权（最多5分钟）
                printMessage("Waiting for authorization (timeout: 300s)...", level=2)
                printMessage("等待授权激活（超时时间：300秒）...", level=2)
                
                if not checker.wait_for_authorization(timeout=300):
                    printMessage("Authorization failed or timeout. Exiting...", level=2)
                    printMessage("授权失败或超时。退出中...", level=2)
                    sys.exit(1)
            
            # 授权成功
            printMessage("Authorization verified successfully!", level=2)
            printMessage("授权验证成功！", level=2)
            
            # 显示授权信息
            licenses = checker.get_license_info()
            if licenses:
                printMessage(f"Active licenses: {len(licenses)}", level=2)
                printMessage(f"活跃授权数：{len(licenses)}", level=2)
                for lic in licenses:
                    if lic.get('expires_at'):
                        printMessage(f"  - {lic['license_key']}: expires at {lic['expires_at']}", level=2)
                    else:
                        printMessage(f"  - {lic['license_key']}: permanent", level=2)
            
            # 启动定期检查（每小时）
            checker.start_periodic_check()
            printMessage("Periodic authorization check started (interval: 1 hour)", level=2)
            printMessage("定期授权检查已启动（间隔：1小时）", level=2)
            
            # 设置全局授权标志
            os.environ['VC_AUTHORIZED'] = '1'
        
        printMessage("=" * 70, level=1)
        printMessage("Authorization check completed.", level=2)
        printMessage("授权检查完成。", level=2)
        printMessage("=" * 70, level=1)
        
        # ============ 模型同步 ============
        if os.environ['VC_AUTHORIZED'] == '1':
            printMessage("=" * 70, level=1)
            printMessage("Model Synchronization", level=2)
            printMessage("模型同步", level=2)
            printMessage("=" * 70, level=1)
            
            try:
                from model_sync import ModelSyncManager
                
                sync_manager = ModelSyncManager(
                    license_server_url=license_server_url,
                    machine_id=checker.machine_id,
                    model_dir=voiceChangerParams.model_dir
                )
                
                sync_result = sync_manager.sync_models()
                
                printMessage("=" * 70, level=1)
                printMessage(f"Model sync completed:", level=2)
                printMessage(f"  Downloaded: {sync_result['downloaded']}", level=2)
                printMessage(f"  Verified: {sync_result['verified']}", level=2)
                printMessage(f"  Deleted: {sync_result['deleted']}", level=2)
                if sync_result['errors']:
                    printMessage(f"  Errors: {len(sync_result['errors'])}", level=2)
                printMessage("=" * 70, level=1)
                
            except ImportError as e:
                printMessage(f"Warning: Model sync module not available: {e}", level=2)
                printMessage(f"警告：模型同步模块不可用：{e}", level=2)
                printMessage("Continuing without model sync...", level=2)
            except Exception as e:
                printMessage(f"Model sync error: {e}", level=2)
                printMessage(f"模型同步错误：{e}", level=2)
                printMessage("Continuing with existing models...", level=2)
                printMessage("继续使用现有模型...", level=2)
        
        printMessage("=" * 70, level=1)
        printMessage("Starting Voice Changer...", level=2)
        printMessage("正在启动Voice Changer...", level=2)
        printMessage("=" * 70, level=1)
        
    except ImportError as e:
        printMessage(f"Warning: License checker not available: {e}", level=2)
        printMessage(f"警告：授权检查器不可用：{e}", level=2)
        printMessage("Running without authorization check...", level=2)
        printMessage("在没有授权检查的情况下运行...", level=2)
        os.environ['VC_AUTHORIZED'] = '0'
    except Exception as e:
        printMessage(f"Authorization check error: {e}", level=2)
        printMessage(f"授权检查错误：{e}", level=2)
        printMessage("Running without authorization check...", level=2)
        printMessage("在没有授权检查的情况下运行...", level=2)
        os.environ['VC_AUTHORIZED'] = '0'
    
    # ============ Voice Changer启动 ============
    # printMessage("Voice Changerを起動しています。", level=2)
    printMessage("Activating the Voice Changer.", level=2)
    printMessage("正在激活Voice Changer...", level=2)
    # ダウンロード(Weight)
    try:
        downloadWeight(voiceChangerParams)
    except WeightDownladException:
        # printMessage("RVC用のモデルファイルのダウンロードに失敗しました。", level=2)
        printMessage("failed to download weight for rvc", level=2)

    # ダウンロード(Sample)
    try:
        downloadInitialSamples(args.sample_mode, args.model_dir)
    except Exception as e:
        printMessage(f"[Voice Changer] loading sample failed {e}", level=2)

    # PORT = args.p

    if os.getenv("EX_PORT"):
        EX_PORT = os.environ["EX_PORT"]
        printMessage(f"External_Port:{EX_PORT} Internal_Port:{PORT}", level=1)
    else:
        printMessage(f"Internal_Port:{PORT}", level=1)

    if os.getenv("EX_IP"):
        EX_IP = os.environ["EX_IP"]
        printMessage(f"External_IP:{EX_IP}", level=1)

    # HTTPS key/cert作成
    if args.https and args.httpsSelfSigned == 1:
        # HTTPS(おれおれ証明書生成)
        os.makedirs(SSL_KEY_DIR, exist_ok=True)
        key_base_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        keyname = f"{key_base_name}.key"
        certname = f"{key_base_name}.cert"
        create_self_signed_cert(
            certname,
            keyname,
            certargs={
                "Country": "JP",
                "State": "Tokyo",
                "City": "Chuo-ku",
                "Organization": "F",
                "Org. Unit": "F",
            },
            cert_dir=SSL_KEY_DIR,
        )
        key_path = os.path.join(SSL_KEY_DIR, keyname)
        cert_path = os.path.join(SSL_KEY_DIR, certname)
        printMessage(f"protocol: HTTPS(self-signed), key:{key_path}, cert:{cert_path}", level=1)

    elif args.https and args.httpsSelfSigned == 0:
        # HTTPS
        key_path = args.httpsKey
        cert_path = args.httpsCert
        printMessage(f"protocol: HTTPS, key:{key_path}, cert:{cert_path}", level=1)
    else:
        # HTTP
        printMessage("protocol: HTTP", level=1)
    printMessage("-- ---- -- ", level=1)

    # アドレス表示
    printMessage("Please open the following URL in your browser.", level=2)
    # printMessage("ブラウザで次のURLを開いてください.", level=2)
    if args.https == 1:
        printMessage("https://<IP>:<PORT>/", level=1)
    else:
        printMessage("http://<IP>:<PORT>/", level=1)

    # printMessage("多くの場合は次のいずれかのURLにアクセスすると起動します。", level=2)
    printMessage("In many cases, it will launch when you access any of the following URLs.", level=2)
    if "EX_PORT" in locals() and "EX_IP" in locals():  # シェルスクリプト経由起動(docker)
        if args.https == 1:
            printMessage(f"https://localhost:{EX_PORT}/", level=1)
            for ip in EX_IP.strip().split(" "):
                printMessage(f"https://{ip}:{EX_PORT}/", level=1)
        else:
            printMessage(f"http://localhost:{EX_PORT}/", level=1)
    else:  # 直接python起動
        if args.https == 1:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect((args.test_connect, 80))
            hostname = s.getsockname()[0]
            printMessage(f"https://localhost:{PORT}/", level=1)
            printMessage(f"https://{hostname}:{PORT}/", level=1)
        else:
            printMessage(f"http://localhost:{PORT}/", level=1)

    # サーバ起動
    if args.https:
        # HTTPS サーバ起動
        try:
            # 延迟打开浏览器，确保服务器已启动
            def open_browser_delayed():
                time.sleep(2)  # 等待服务器启动
                url = f"https://localhost:{PORT}/"
                try:
                    webbrowser.open(url)
                    printMessage(f"Browser opened: {url}", level=2)
                except Exception as e:
                    logger.error(f"[Voice Changer] Failed to open browser: {e}")
                    printMessage(f"Please manually open: {url}", level=1)
            
            browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
            browser_thread.start()
            
            localServer(args.logLevel, key_path, cert_path)
        except Exception as e:
            logger.error(f"[Voice Changer] Web Server(https) Launch Exception, {e}")

    else:
        p = mp.Process(name="p", target=localServer, args=(args.logLevel,))
        p.start()
        
        # 延迟打开浏览器，确保服务器已启动
        def open_browser_delayed():
            time.sleep(2)  # 等待服务器启动
            url = f"http://localhost:{PORT}/"
            try:
                webbrowser.open(url)
                printMessage(f"Browser opened: {url}", level=2)
                logger.info(f"[Voice Changer] Browser opened: {url}")
            except Exception as e:
                logger.error(f"[Voice Changer] Failed to open browser: {e}")
                printMessage(f"Please manually open: {url}", level=1)
                printMessage(f"浏览器打开失败，请手动访问: {url}", level=1)
        
        browser_thread = threading.Thread(target=open_browser_delayed, daemon=True)
        browser_thread.start()
        
        # 保持主进程运行
        try:
            p.join()
            logger.info("Shutting down server...")
            printMessage("Shutting down server...", level=1)
        except KeyboardInterrupt:
            logger.info("Shutting down server...")
            printMessage("Shutting down server...", level=1)
            p.terminate()
            p.join()
