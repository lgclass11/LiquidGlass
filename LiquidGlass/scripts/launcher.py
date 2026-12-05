"""
LiquidGlass 启动器
- 在随机空闲端口起一个只读本地 HTTP 服务
- 自动打开默认浏览器加载 index.html
- 支持 --autostart 注册/取消开机自启
- 支持 --health 做一次自检后退出
"""
import os
import re
import sys
import json
import time
import socket
import argparse
import threading
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler

APP_NAME = "Win11 LiquidClass"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
ROOT = os.path.dirname(os.path.abspath(os.path.join(__file__, "..")))


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def base_dir() -> str:
    """打包后资源在 _MEIPASS，开发时在项目根目录"""
    if hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return ROOT


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockno() if False else s.getsockname()[1]


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=base_dir(), **kwargs)

    def log_message(self, fmt, *args):  # 静音
        pass


def serve_once(port: int) -> HTTPServer:
    httpd = HTTPServer(("127.0.0.1", port), Handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def health() -> int:
    page = os.path.join(base_dir(), "index.html")
    if not os.path.exists(page):
        log("[X] 找不到 index.html")
        return 1
    with open(page, encoding="utf-8") as f:
        html = f.read()
    checks = {
        "index.html 体积": f"{len(html) // 1024} KB",
        "开发端入口": "openDev" in html,
        "留言反馈": "submitFB" in html,
        "安装向导": "startInstall" in html,
        "冲突检测": "runConf" in html,
        "远程上报": "FORMSPREE" in html,
    }
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    return 0


def set_autostart(enable: bool) -> int:
    if os.name != "nt":
        log("[!] 仅 Windows 支持开机自启")
        return 1
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                            winreg.KEY_SET_VALUE) as k:
            if enable:
                exe = os.path.abspath(sys.argv[0])
                winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, f'"{exe}"')
                log(f"[OK] 已加入开机自启: {exe}")
            else:
                try:
                    winreg.DeleteValue(k, APP_NAME)
                    log("[OK] 已取消开机自启")
                except FileNotFoundError:
                    log("[-] 本来就没注册自启")
        return 0
    except Exception as e:
        log(f"[X] 注册表操作失败: {e}")
        return 1


def run_gui() -> int:
    page = os.path.join(base_dir(), "index.html")
    if not os.path.exists(page):
        log("[X] 找不到 index.html，无法启动")
        return 1

    port = free_port()
    serve_once(port)
    url = f"http://127.0.0.1:{port}/index.html"
    log(f"[OK] 本地服务已起: {url}")
    log("[*] 浏览器打开中，关闭本窗口即退出服务")
    webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        log("[-] 已退出")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(prog=APP_NAME)
    ap.add_argument("--health", action="store_true", help="自检后退出")
    ap.add_argument("--autostart", choices=["on", "off"], help="开机自启开关")
    args = ap.parse_args()

    if args.health:
        return health()
    if args.autostart:
        return set_autostart(args.autostart == "on")
    return run_gui()


if __name__ == "__main__":
    raise SystemExit(main())
