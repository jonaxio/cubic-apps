# 固件 1.208 真机排查与 v2.1.0 更新

2026-09-08，用户授权修复后直接更新。连接现有设备 `192.168.18.1`，读取固件版本为 1.208。入口、元数据和水母 GIF 与原交付文件逐字节一致；重新启动 v2.0.1 复现 `assets/jelly_r.gif observed=0x0 expected=34x60` 并进入 static。

## 路径 A/B 实测

同一只水母、同一素材、每次仅保留一个 GIF，对比结果：

```text
S:/apps/aquarium/assets/jelly_r.gif set=true result=nil immediate=0x0
after_ms=500 size=0x0
after_ms=2200 size=0x0
/sd/apps/aquarium/assets/jelly_r.gif set=true result=nil immediate=0x60
after_ms=500 size=34x60
after_ms=2200 size=34x60
```

源探针为 `gif-path-probe.lua`，原始记录为 [gif-probe.log](device-2.0.1/gif-probe.log)。GIF 路径与普通图像绑定的路径规则不同。先前的桌面原生 LVGL 使用 stdio 映射 `S:/`，没有覆盖这层固件差异。

## 多实例限制与最终方案

改成 `/sd/` 后，完整旧场景仍停在 starting。逐次源设置跟踪显示前八个 GIF 返回，第九个未返回，见 [gif-load-probe.log](device-2.0.1/gif-load-probe.log)。再减少实例，仍出现已存在文件被报告缺失。独立文件探针本次只能同时打开五个文件；但 Lua 文件模块与原生 GIF 未必共享同一限制，不能仅凭此记录断言准确根因是“最多五个 GIF”或某个具体堆内存阈值。底层限制/故障的精确机制仍需固件源码或调用栈。

最终采用设备自带 GIF Player 的单实例方式：在电脑上合成整幅海景，设备始终只有一个 GIF 对象，32 秒片段边界切换 reef/shark。保留照片式素材、黄吊、水母、鱼群与鲨鱼；无需在固件端并行打开多只动物文件。v2.1.0 不再交付单鱼运行素材，旧实现保存在 `multigif-v2/` 仅供历史参考。

## 已验证和已更新

- 正式入口回读为 `Little Ocean 2.1.0`、`mode=ready`；设备应用列表版本也为 2.1.0。
- 临时只读遥测记录一个 320×240 对象，日常和鲨鱼片段成功切换。53.3 秒时 visits=1、scene=shark，见 [single-running.json](device-2.0.1/single-running.json)。当时 sys.usage 报告 heap_free=99,408 字节；这是单次采样，不是峰值保证。
- 读取并实际查看固件生成的 [海景与鲨鱼快照](device-2.0.1/single-screen.png)，证明画面经过了设备渲染；不能代替实物屏幕光学观感验证。
- 最终生成的七个运行文件均上传并下载回读核对 SHA-256，详见 [部署报告](device-deployment.json)。临时探针代码与接口已从最终入口移除；设备上的五个临时诊断文件也已删除，本地保留记录。
- 正式包连续三次通过设备 HTTP 退出并重新启动，均返回 2.1.0 / ready，最后保持鱼缸运行；见 [重启记录](device-restarts.json)。这不等同于物理 Home 按钮实测。
- 17 项自动测试及原生 LVGL 回归通过，预览直接播放交付动画；实际帧率、温升与长时间稳定性仍待更多观察。

更新命令：`python3 aquarium/tools/device.py --host 192.168.18.1 deploy`。此命令只按运行白名单修改 aquarium 文件，先备份再上传，保留用户配置。

## 历史记录

以下是旧版当时的原始排查记录。其 `--entry` 复现命令依赖当时的多 GIF 运行资源和工具；当前单片段包已经移除这些旧资源。需要复查时结合保存的旧 ZIP 与 `multigif-v2/`，不要直接用当前运行资源代替旧包。

# 加载排查与回归记录

## v2.0.0 双图片错误（2026-09-08）

用户提供的设备输出：

```text
Little Ocean 2.0.0
mode=error
detail=app:82: Image decoder failed: ocean.jpg; app:82: Image decoder failed: poster.jpg
```

保留 `v2.0.0-main.lua` 与 `aquarium-v2.0.0-sd.zip`，用于复现和比对。运行文件的 ZIP 层级正确；该错误来自入口自己的同步尺寸断言，不是解码器返回的错误文本。

先用官方 LVGL 8.3.11 做最小原生检查，同一 JPEG 设置后立即查询尺寸，再更新布局，最后打开原生 JPEG 解码器读取全部 240 行：

```text
ocean.jpg immediate=0x0 after_layout=320x240 decoder_open=1 all_scanlines=ok
poster.jpg immediate=0x0 after_layout=320x240 decoder_open=1 all_scanlines=ok
```

随后将同一份设备 Lua 的图片创建、源设置和尺寸查询连接到真实 LVGL C 实现。测试位于 `tools/native_check.py` 和 `tools/native_bridge.c`，本地需准备 LVGL v8.3.11 源码及 C 编译器；Python 环境使用 App README 的依赖。以下命令可再次使旧入口失败：

```sh
.venv/bin/python aquarium/tools/native_check.py --lvgl /path/to/lvgl-8.3.11 \
  --entry aquarium/diagnostics/v2.0.0-main.lua
```

```text
shipping Lua before refresh: error [string "<python>"]:82: Image decoder failed: ocean.jpg; [string "<python>"]:82: Image decoder failed: poster.jpg
shipping Lua after refresh: error [string "<python>"]:82: Image decoder failed: ocean.jpg; [string "<python>"]:82: Image decoder failed: poster.jpg
AssertionError: Reproduced premature image-size failure
```

去掉 `--entry` 检查当前交付入口：

```text
ocean.jpg: native JPEG scanlines decoded
poster.jpg: native JPEG scanlines decoded
shipping Lua before refresh: starting Checking native image/GIF support
shipping Lua after refresh: ready Image sizes available after display refresh; native GIF residents started
PASS: delayed native layout, static fallback, real decoder failure, cleanup
```

已确认的代码缺陷是 **将尚未刷新的控件尺寸当成图片解码结果**，与 [LVGL 延后布局的官方说明](https://docs.lvgl.io/8.3/overview/coords.html#postponed-coordinate-calculation)一致。v2.0.1 在后续定时器回调检查，最多等待 2 秒；仍不匹配才降级，记录 `observed`、`expected`、`waited_ms`。静态图也有等待期，超时只报错一次；退出和重载会清除待检查对象。新增测试覆盖尺寸延迟、双图片失败、时间回绕、等待期间退出/重载和晚加载的鲨鱼 GIF。

原来的 Pillow 替身会立即提供图像尺寸，未覆盖 LVGL 的布局延迟，因此漏掉了此问题。现在除了可配置延迟的单元测试，还保留真实 LVGL 的回归命令。原生负例使用损坏 JPEG 文件，确认修改没有掩盖真实加载失败。

限制：文件驱动是桌面 stdio；Lua 的宿主定时器、文件查询与日志写入仍为替身，原生配置使用 4 MiB 内存。未取得用户固件版本，未连接其设备；**v2.0.1 尚未真机验证**。目前证据不足以排除该设备另有 SD、解码器配置或内存问题。

## v1 现场参考

用户报告 aquarium v1.0.0 在硬件上未加载。没有连接设备，尚未取得固件版本、具体失败现象或设备日志，因此尚未复现并定位原始故障。

- `aquarium-v1.0.0-sd.zip`：用户收到的原始包，保留以便与现场文件比较。
- `v1-main.lua`：原始入口，保留用于后续按固件或日志重现。

已执行 ZIP 校验和逐字节源码比较，结果：

```text
ZIP integrity: None (no corrupt entries)
Entries: apps/aquarium/app.info, main.lua, main.png, info.html
Package bytes match source
Serial devices: []
```

原始包结构符合当前官方普通 App 文档：`app.info` 是 `key = value`，`kind = app`，`entry = main.lua`，ZIP 下有 `apps/aquarium/` 层级。当前证据无法区分“Launcher 未发现应用”“入口报错”“渲染失败”或“资源不足”。不把桌面 API 替身通过当成原始故障已修复。

v2 提供原生图片/GIF显示和启动日志，供下一次实机验证。若仍失败，请保留卡上 `/apps/aquarium/startup.log` 和固件错误输出。日志状态含义与只读安装检查命令见 App README。此目录不进入 SD 包。
