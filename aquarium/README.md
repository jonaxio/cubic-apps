# 小小鱼缸 · Little Ocean v2.1.0

写实素材制作的海水水族馆：水母、黄吊、小丑鱼、蓝吊、远景小鱼，以及偶尔游过的鲨鱼。离线自动播放，Home 保持固件默认退出行为。

![日常海景与鲨鱼](preview/featured.png)

[动态预览](preview/index.html) · [SD 安装包](dist/aquarium-sd.zip) · [文件清单与 SHA-256](dist/manifest.json)

## 这次修复

已在用户设备 `192.168.18.1`、固件 **1.208** 复现并处理加载问题：

- 同一水母 GIF 使用 `S:/apps/aquarium/...` 时始终为 `0×0`，改成 `/sd/apps/aquarium/...` 后正常。GIF 绑定的路径规则不能从 `lv_img_set_src` 推断。
- 多 GIF 实例方案仍出现加载停顿和文件访问失败：一次跟踪在第九个 GIF 停住，减少实例后仍不可靠。尚未取得固件底层调用栈，不能把它精确归因于某个内存或句柄限制。
- v2.1.0 改用**单个完整海景 GIF 解码器**，与设备自带 GIF Player 的使用方式一致。鱼群、水母和背景在电脑上预合成；设备只在日常/鲨鱼片段边界换源，始终复用一个对象。
- 保留异步尺寸检查、`startup.log`、静态海景降级、退出和重载清理。文件预检查在打开 GIF 前完成，不在动画帧中读写日志或打开更多素材。

这次已完成**设备启动、片段切换、画面快照与安装文件回读验证**，并部署正式包。记录见 [diagnostics/README.md](diagnostics/README.md)，部署清单见 [device-deployment.json](diagnostics/device-deployment.json)。物理屏幕的光学观感、实际帧率和长时间温升仍未现场确认；不能据此保证和真实海洋无法区分。

## 画面与操作

日常和鲨鱼片段各 32 秒、320×240、320 帧，编码间隔 100 ms。两段使用相同的周期鱼群运动和调色板，在安静画面处衔接。首次鲨鱼约启动后 38 秒进入，游过约 20 秒；后续两次可见鲨鱼之间的安静间隔约 76–108 秒。10 fps 是素材编码参数，不是设备实测帧率。

黄吊替代原来的淡水金鱼；三条远景小鱼合成一组，保持画面中的数量。素材来自内置 imagegen，包括 [黄吊母版](artwork/yellow-key.png) 与[提示词](artwork/yellow-prompt.md)。这是合成的二维动画；背景和珊瑚静止，GIF 的 256 色也会影响渐变与细节，并非真实海洋录像。没有额外按键、手势、音效或联网内容。

## 安装与更新

把 [ZIP](dist/aquarium-sd.zip) 解压到 **SD 卡根目录**，完整覆盖 `/apps/aquarium/`。设备挂载后为 `/sd/apps/aquarium/`，不能多套 `package/`。重新扫描后打开 Little Ocean。保留用户文件；无需清空整个目录。

当前包仅含 7 个运行文件：`app.info`、`main.lua`、`main.png`、`info.html`，以及 `assets/reef.gif`、`assets/shark.gif`、`assets/poster.jpg`。旧版单鱼 GIF 不再使用，覆盖更新时留在卡上也不影响运行。ZIP 约 1.41 MiB，具体字节数见清单。

已有 DevTools 服务和设备 HTTP 接口时，也可从本仓库更新（只操作此 App 的清单文件，更新前保存被覆盖文件的本地备份）：

```sh
python3 aquarium/tools/device.py --host 192.168.18.1 deploy
python3 aquarium/tools/device.py --host 192.168.18.1 verify
python3 aquarium/tools/device.py --host 192.168.18.1 restart
```

`deploy` 停止当前前台应用，上传并回读文件，重新扫描后启动鱼缸。它不会更新固件或系统设置。`verify` 只读。也可对电脑连接的 SD 卡运行：

```sh
python3 aquarium/tools/check_install.py /path/to/SD_CARD
```

## 日志与降级

`/apps/aquarium/startup.log` 由设备每次启动刷新，不进入安装包。正常应显示 `Little Ocean 2.1.0` 和 `mode=ready`。

| 状态 | 含义 |
| --- | --- |
| `starting` | 正在打开场景或等待布局刷新 |
| `ready` | 解码器启动，图片尺寸检查通过，场景调度运行 |
| `static` | 动画不可用，尝试显示静态海景；`detail` 说明原因 |
| `error` | 静态图也无法使用，或延后尺寸检查失败 |

尺寸最多等待 2 秒，不强制设置尺寸来掩盖加载失败。日志写入失败不阻止播放。默认每 100 ms 检查退出与片段边界，帧播放由固件完成；不在每帧创建对象、重新开文件或写 SD 卡。

## 可复现构建

Python 3.10+，在仓库根目录执行：

```sh
python3 -m venv .venv
.venv/bin/pip install -r aquarium/tools/requirements.txt
.venv/bin/python aquarium/tools/build_assets.py
.venv/bin/python aquarium/tools/build_scenes.py
.venv/bin/python aquarium/tools/build_images.py
.venv/bin/python aquarium/tools/simulator.py --preview
python3 aquarium/tools/build_package.py
.venv/bin/python -m unittest discover -s aquarium/tests -v
```

`build_assets.py` 将已有母版裁切、缩放、色键处理为开发素材，存入 `artwork/compiled/assets/`；`build_scenes.py` 合成完整日常和鲨鱼片段。二者都不调用网络或重新生图。预览直接复制交付 GIF，因此播放内容与设备文件一致；页面只切换网页场景，不控制设备。

17 项自动测试覆盖单解码器复用、场景时间、长停顿和回绕、降级、日志/定时器失败、退出/重载、全部 GIF 帧与片段衔接、安装检查以及 ZIP 白名单与可复现性。

有 C 编译器和本地官方 [LVGL v8.3.11 源码](https://github.com/lvgl/lvgl/releases/tag/v8.3.11)时，可补充检查原生解码器：

```sh
.venv/bin/python aquarium/tools/native_check.py --lvgl /path/to/lvgl-8.3.11
```

该命令检查单解码器、换源、布局延迟和加载失败。其 Lua 宿主、文件路径映射和定时器仍为桌面替身，不是固件模拟器；此前正是这种差异漏掉了真实 GIF 路径问题。如今设备 A/B 路径探针与画面快照也保存在诊断目录。开发资源、历史入口、备份和探针均不进入 SD 安装包。

## 开发依据

[官方普通 App 指南](https://github.com/clocteck/holocubic-apps) · [Lua API](https://github.com/clocteck/holocubic-apps/blob/main/README_LUA.md) · [LVGL API](https://github.com/clocteck/holocubic-apps/blob/main/README_LVGL.md)。图片布局延后计算依据 [LVGL 坐标说明](https://docs.lvgl.io/8.3/overview/coords.html#postponed-coordinate-calculation)；GIF 的 `/sd/` 路径与多实例限制按固件 1.208 实测处理。
