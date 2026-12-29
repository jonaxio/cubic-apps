# chiikawa 桌面宠物

**简体中文**　·　[English](README.md)

[返回应用目录](../README.zh-CN.md) · [↓ 下载 v1.5.0](dist/chiikawa-sd.zip?raw=true) · [SHA-256 清单](dist/manifest.json) · [开发指南](docs/development.md)

选一位伙伴住进 HoloCubic。乌萨奇端碗吃饭，小八弹吉他，吉伊吃点心。右上角显示设备当地时间。桌宠离线运行，所有动作均无音效。

| 乌萨奇 | 小八 | 吉伊 |
| :---: | :---: | :---: |
| ![Usagi](preview/zh-CN/clips/usagi-meal.gif) | ![Hachiware](preview/zh-CN/clips/hachiware-guitar.gif) | ![Chiikawa](preview/zh-CN/clips/chiikawa-feed.gif) |

## 安装与使用

1. 将 [chiikawa-sd.zip](dist/chiikawa-sd.zip?raw=true) 解压到 SD 卡根目录，确认入口为 `/apps/chiikawa/main.lua`。
2. 在 Launcher 重新扫描，打开 **chiikawa**。默认伙伴是乌萨奇，挥手约 3 秒后会展示专属动作。
3. 放置 60 秒，三位伙伴会一起表演 12 秒，随后回到原来的伙伴。按 Home 退出。

![三位伙伴合演](preview/zh-CN/stills/hachiware-party.png)

## 在手机或电脑上设置

保持桌宠运行，用浏览器打开设备控制面板，进入 chiikawa 的 **应用页面**。也可以把 `http://设备IP/chiikawa/` 中的占位文字换成设备地址。退出桌宠后页面服务随之关闭。

**切换到中文**　打开网页顶部的 **Page and pet language**，选择 **简体中文**，再点击 **保存设置**。网页即时切换，保存后桌宠同步切换，重启仍然有效。只改语言不会打断动作。

| 设置 | 默认值 | 可选范围或效果 |
| --- | --- | --- |
| 网页和桌宠语言 | English | English / 简体中文 |
| 伙伴 | 乌萨奇 | 乌萨奇、小八、吉伊 |
| 安静模式 | 关闭 | 暂停随机动作和合演，手动互动后继续休息 |
| 底部文字栏 | 开启 | 关闭后隐藏文字和背景栏，保留时钟和当前动作 |
| 专属动作间隔 | 30 秒 | 15–120 秒 |
| 自动合演 | 开启 | 关闭后仅在手动邀请时合演 |
| 相聚等待 | 60 秒 | 30–600 秒 |
| 合演时长 | 12 秒 | 5–30 秒 |

点击 **保存设置** 后立即生效并写入 SD 卡。想直接看动作，可以点击 **表演专属动作**、**马上一起玩** 或 **贴贴**，无需保存。安静模式下无法发起合演。时钟显示 `--:--` 表示暂时无法读取设备时间。

[手机设置页](preview/zh-CN/settings-mobile.png) · [桌面设置页](preview/zh-CN/settings-desktop.png) · [关闭文字栏的效果](preview/zh-CN/stills/hachiware-no-caption.png)

## 升级与预览

更新时请完整覆盖运行文件，包括 `assets/`，保留 `settings.txt`、`pet.txt` 和 `quiet.txt`。应用优先使用有效的 `settings.txt`，也能读取旧版配置。

下载仓库后，用浏览器打开 [preview/index.html](preview/index.html#zh-CN) 可切换三位伙伴和 30 个动作场景。预览只在浏览器内播放，不会控制设备。

## 验证与素材

v1.4.0 的设备网页设置、互动、时间显示与重启恢复已通过联调。v1.5.0 的语言切换已通过桌面和浏览器测试，尚未真机验证。物理屏幕观感、手势映射和实际帧率尚未真机验证。

本应用为非官方同人创作，与 Chiikawa 权利方无关联。中文字体使用 Noto Sans CJK 子集，详见[字体许可证](package/font/OFL-NotoSansCJK.txt)。
