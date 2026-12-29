# 小小鱼缸开发指南

[使用说明](../README.zh-CN.md) · [固件兼容性记录](../diagnostics/README.md)

## 场景与资源

设备只创建一个 GIF 对象，在日常和鲨鱼片段之间切换。两段各 320 帧，编码间隔 100 ms，采用相同的周期运动和调色板。10 fps 是编码参数。固件负责解码，Lua 每 100 ms 检查退出状态和片段边界。

背景和珊瑚静止，鱼群与水母在电脑上合成，GIF 的 256 色会影响渐变。母版由 imagegen 生成，示例见[黄吊母版](../artwork/yellow-key.png)和[提示词](../artwork/yellow-prompt.md)。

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

该命令检查单解码器、换源、布局延迟和加载失败。其 Lua 宿主、文件路径映射和定时器仍为桌面替身，不是固件模拟器；此前正是这种差异漏掉了真实 GIF 路径问题。固件路径和设备验证结论见[排查记录](../diagnostics/README.md)。

## 开发依据

[官方普通 App 指南](https://github.com/clocteck/holocubic-apps) · [Lua API](https://github.com/clocteck/holocubic-apps/blob/main/README_LUA.md) · [LVGL API](https://github.com/clocteck/holocubic-apps/blob/main/README_LVGL.md)。图片布局延后计算依据 [LVGL 坐标说明](https://docs.lvgl.io/8.3/overview/coords.html#postponed-coordinate-calculation)；GIF 的 `/sd/` 路径与多实例限制按固件 1.208 实测处理。

## 通过 HTTP 更新设备

先将环境变量 `DEVICE_HOST` 设为设备的 IP 地址。已有 DevTools 服务和设备 HTTP 接口时，也可从本仓库更新（只操作此 App 的清单文件，更新前保存被覆盖文件的本地备份）：

```sh
python3 aquarium/tools/device.py --host "${DEVICE_HOST:?请先设置设备地址}" deploy
python3 aquarium/tools/device.py --host "${DEVICE_HOST:?请先设置设备地址}" verify
python3 aquarium/tools/device.py --host "${DEVICE_HOST:?请先设置设备地址}" restart
```

`deploy` 停止当前前台应用，上传并回读文件，重新扫描后启动鱼缸。它不会更新固件或系统设置。`verify` 只读。备份和报告保存在 `aquarium/diagnostics/`，不提交到 Git。
