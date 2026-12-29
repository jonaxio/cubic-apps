# 小小鱼缸 · Little Ocean

**简体中文**　·　[English](README.md)

[返回应用目录](../README.zh-CN.md) · [↓ 下载 v2.1.0](dist/aquarium-sd.zip?raw=true) · [SHA-256 清单](dist/manifest.json) · [开发指南](docs/development.md)

把 HoloCubic 放在桌上，看黄吊、小丑鱼、蓝吊和水母在珊瑚礁间游动。启动后自动播放，无需联网或操作，全程静音。按 Home 退出。

| 珊瑚礁日常 | 鲨鱼来访 |
| :---: | :---: |
| ![Reef](preview/reef.gif) | ![Shark](preview/shark.gif) |

## 安装与观看

1. 将 [aquarium-sd.zip](dist/aquarium-sd.zip?raw=true) 解压到 SD 卡根目录，确认入口为 `/apps/aquarium/main.lua`。
2. 在 Launcher 重新扫描并打开 **小小鱼缸 / Little Ocean**。更新时覆盖同名文件即可，旧版单鱼 GIF 可以保留。
3. 等待约 38 秒，第一条鲨鱼会游入画面，约 20 秒后离开。之后每隔约 76–108 秒再次出现。

想提前看看两段海景，可以下载仓库后在浏览器中打开 [preview/index.html](preview/index.html)。页面直接播放安装包里的动画，每段 32 秒。

## 日志与降级

`/apps/aquarium/startup.log` 由设备每次启动刷新，不进入安装包。正常应显示 `Little Ocean 2.1.0` 和 `mode=ready`。

| 状态 | 含义 |
| --- | --- |
| `starting` | 正在打开场景或等待布局刷新 |
| `ready` | 解码器启动，图片尺寸检查通过，场景调度运行 |
| `static` | 动画不可用，尝试显示静态海景；`detail` 说明原因 |
| `error` | 静态图也无法使用，或延后尺寸检查失败 |

如果出现 `static` 或 `error`，先检查日志的 `detail`。确认 `assets/` 下有 `reef.gif`、`shark.gif` 和 `poster.jpg`。也可以将 SD 卡接到电脑，在仓库根目录运行只读检查，将最后一个参数换成卡的挂载路径。

```sh
python3 aquarium/tools/check_install.py /path/to/SD_CARD
```

## 兼容性

固件 1.208 已验证启动、片段切换、画面快照和七个运行文件回读。物理屏幕观感、实际帧率和长时间温升尚未真机验证。关于 GIF 路径、单解码器和延迟尺寸检查，见[固件排查记录](diagnostics/README.md)。
