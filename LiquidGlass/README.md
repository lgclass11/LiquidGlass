# Win11 LiquidClass · 项目包

一个静态官网 + 本地启动器 + 自动编译配置的完整工程。

## 目录结构

```
LiquidGlass/
├─ index.html                  # 官网主体（反馈/开发端/安装向导/冲突检测）
├─ 启动器.bat                  # ★ Windows 双击即用，起本地服务并开浏览器
├─ 一键构建.bat                # ★ 双击打包成 exe（自动装依赖）
├─ scripts/
│  ├─ launcher.py              # 启动器源码（本地 HTTP + 自启 + 自检）
│  └─ build.py                 # PyInstaller 打包脚本
├─ launcher/
│  ├─ make_icon.py             # 图标生成器
│  └─ icon.ico                 # 图标（已生成）
├─ .github/workflows/build.yml # GitHub Actions 自动编译
└─ README.md
```

## 三种用法

### 1. 只想看网页 → 双击 `启动器.bat`

不需要 Python，不需要联网。它会在 127.0.0.1 随机端口起个只读服务，
并自动打开浏览器。**关掉黑窗口就停止服务。**

### 2. 想打包成 exe → 双击 `一键构建.bat`

需要装 Python 3.9+（安装时勾选 *Add Python to PATH*）。
脚本会自动装 PyInstaller 并调用 `scripts/build.py`，
产物在 `dist/Win11 LiquidClass.exe`，约 10-15 MB，单文件绿色版。

自检命令：
```bat
"dist\Win11 LiquidClass.exe" --health
```
开机自启：
```bat
"dist\Win11 LiquidClass.exe" --autostart on
"dist\Win11 LiquidClass.exe" --autostart off
```

### 3. 想让 GitHub 自动编译 → 推代码

1. GitHub 新建仓库 `LiquidGlass`，选 **Public**（私有仓库 Actions 要计费）
2. 仓库页 → *uploading an existing file* → 把**整个文件夹**拖进去 → Commit
3. 顶部 **Actions** → 启用 workflows → 选 *Build Windows EXE* → **Run workflow**
4. 跑完（2-5 分钟）→ 页面拉到底 **Artifacts** → 下载 zip，里面就是 exe

打 tag 时会自动发 Release：
```bash
git tag v1.1.0 && git push --tags
```

## 接上用户反馈（2 分钟）

打开 `index.html`，找到第 ~300 行：
```js
var FORMSPREE = '';        // ← 填这里
```
填你的 Formspree 地址，两种写法都行：
```js
var FORMSPREE = 'https://formspree.io/f/xxxxwxyz';   // 表单 ID 写法
var FORMSPREE = 'https://formspree.io/你的QQ号@qq.com'; // 邮箱直连，免注册
```
填完保存 → 用手机打开网页真提交一条 → 去邮箱点确认信 → 通了。

未配置时：反馈只存本机浏览器，提示「已存本机（远程未配置）」，不会报错。

## 改开发端密码

```js
var DEV_PWD = '0000';
```

## 接上下载直链

Release 发布后，在 `index.html` 的 `<script>` 开头加一行：
```js
var RELEASE_URL = 'https://github.com/你的用户名/LiquidGlass/releases/latest/download/Win11.LiquidClass.exe';
```
「立即下载」按钮就真了。

## 注意事项

- 安装向导里的进度条是**界面演示**，不写硬盘。真安装靠 `SystemOptimizer_setup.exe`
- 反馈存在用户各自设备的浏览器里；不接远程服务就无法跨设备汇总
- Formspree 免费版每月 50 条，超出进 Over Limit 文件夹，不丢
- 开机自启只支持 Windows，写的是 `HKCU\...\Run`，卸载删键值即可
