"""
LiquidGlass 打包脚本
用法:  python scripts/build.py
产物:  dist/Win11 LiquidClass.exe
依赖:  pip install pyinstaller
"""
import os
import sys
import shutil
import subprocess

APP_NAME = "Win11 LiquidClass"
ENTRY = os.path.join("scripts", "launcher.py")
ICON = os.path.join("launcher", "icon.ico")


def main() -> int:
    if not os.path.exists(ENTRY):
        print(f"[X] 找不到入口文件: {ENTRY}")
        return 1

    icon_arg = f"--icon={ICON}" if os.path.exists(ICON) else ""
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--onefile", "--windowed",
        "--name", APP_NAME,
        "--add-data", f"index.html{os.pathsep}.",
        "--hidden-import", "webbrowser",
        "--hidden-import", "http.server",
        "--hidden-import", "socketserver",
    ]
    if icon_arg:
        cmd.append(icon_arg)
    cmd.append(ENTRY)

    print("[*] 开始打包:", " ".join(cmd))
    ret = subprocess.run(cmd).returncode
    if ret != 0:
        print("[X] 打包失败")
        return ret

    exe = os.path.join("dist", f"{APP_NAME}.exe")
    if os.path.exists(exe):
        size = os.path.getsize(exe) / 1024 / 1024
        print(f"[OK] 生成成功: {exe}  ({size:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
