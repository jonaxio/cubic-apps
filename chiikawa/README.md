# chiikawa 桌面宠物

HoloCubic ESP32-S3 普通 Lua App，按 **320×240 横屏**布局。《Chiikawa》手绘风二创立绘：乌萨奇端碗吃饭，小八抱吉他拨弦，吉伊吃点心、贴贴。离线运行，无音效。

![角色专属动作](preview/featured.png)

[打开交互预览](preview/index.html) · [下载 SD 卡安装包](dist/chiikawa-sd.zip) · [产物校验清单](dist/manifest.json)

## v1.4.0 更新

- 新增设备网页配置页：运行桌宠后，在设备控制面板点击 chiikawa 的“应用页面”，或访问 `http://设备IP/chiikawa/`。本次设备地址为 [192.168.18.1/chiikawa/](http://192.168.18.1/chiikawa/)。
- 网页可选择伙伴、安静模式、底部文字栏开关、专属动作间隔、自动合演开关、相聚等待和合演时长；点击“保存设置”立即应用，并写入 SD 卡。
- “底部文字栏”默认开启；关闭时同时隐藏底部文字与背景栏，不打断当前动作。右上角用设备当地时间 `HH:MM` 替换角色编号，独处、安静与合演场景都显示时间，不修改系统时区或联网设置。时间接口不可用时显示 `--:--`。
- 网页提供“表演专属动作”“马上一起玩”“贴贴”。互动无需保存，也不更改持久化偏好；安静模式拒绝三人合演，专属互动结束后继续休息。
- 参数范围：专属动作间隔 15–120 秒、相聚等待 30–600 秒、合演时长 5–30 秒；默认仍为 30 / 60 / 12 秒。更改伙伴、模式或节奏后重新计时；仅修改文字栏开关保持当前动作与计时。
- 页面复用现有压缩图标，没有外部字体、脚本或网络依赖。只注册本 App 路由，退出时注销；不改 Launcher 和全局 HTTP 服务。网页随桌宠运行，退出桌宠后从控制面板重新打开。

![时间显示与关闭底部文字栏](preview/stills/hachiware-no-caption.png)

[配置页桌面预览](preview/settings-desktop.png) · [手机预览](preview/settings-mobile.png) · [设备网页联调截图](preview/settings-device.png)

## v1.3.0 更新

- 修复小八迟迟不弹吉他：旧版完全依赖随机抽取，固定启动条件下首次演奏等了 219 秒。现在启动、换伙伴或唤醒后，先挥手约 2.8 秒，再展示专属动作；每隔约 30 秒优先安排一次，不再只靠抽签。
- 放置 60 秒后开启 **12 秒三人合演**：小八居中弹吉他，乌萨奇和吉伊在两侧蹦跳应和，最后回到原先选择的伙伴。再等 60 秒会再次相聚，不修改角色配置。
- 安静模式暂停自动动作和合演；主动互动或切换伙伴会重新开始一分钟等待。计时采用 `millis()` 实际差值，处理回绕，长时间停顿后不补播一串错过的场景。
- 合演复用现有同人立绘，新增 6 个 88×100 小尺寸姿态，压缩后仅 18.5 KiB；启动时缓存，切换合演不读卡、不解压，也不增加 canvas。
- 保留 24 幅手绘风同人立绘、压缩图标、乌萨奇端碗吃饭、小八双帧拨弦、吉伊点心与贴贴、月夜休息和英文降级。身体、五官与道具来自图片；场景和装饰仍由 canvas 绘制。这是有限姿态动画，所有动作均无音效。
- 延续输入修正：不显示未经真机确认的上下键、左右键和长按提示，不将固件方向事件名称写成实体按钮。

![三位伙伴的草地音乐会](preview/stills/hachiware-party.png)

![24 个角色姿态](preview/sprite-sheet.png)

## 安装与使用

1. 将 [chiikawa-sd.zip](dist/chiikawa-sd.zip) 解压到 SD 卡根目录。包内已含 `apps/chiikawa/` 层级。
2. 确认卡上的入口是 `/apps/chiikawa/main.lua`；设备挂载后为 `/sd/apps/chiikawa/main.lua`。
3. 在 Launcher 重新扫描应用，打开 **chiikawa**，放在桌面上即可自动播放动作。

也可以把 `package/` **全部内部文件**复制到 SD 卡 `/apps/chiikawa/`，不要多套 `package/` 层级。**从旧版本升级时必须包含新的 `assets/` 目录。** 保留设备生成的 `settings.txt`、`pet.txt` 与 `quiet.txt`，安装包不覆盖这些配置。

[官方产品说明](https://clocteck.com/pages/holocubic)列出的操作是：Launcher 左右倾斜选择应用、向后倾斜并保持进入、Home 退出。`key.UP` / `key.DOWN` 等是固件接口中的方向事件名称；这些名称不能证明硬件有实体方向键。本 App 具体手势和事件的对应关系仍需按实际固件确认，界面不显示未经确认的操作提示。

为兼容已有固件，保留以下事件映射；本表供开发核对，不是实体按键操作说明：

| 固件事件 | 应用行为 |
| --- | --- |
| `LEFT/RIGHT` + `SHORT` | 切换角色并保存 |
| `UP` + `SHORT` | 贴贴 |
| `DOWN` + `SHORT` | 立即随机动作 |
| `UP` + `LONG_START` | 专属互动：乌萨奇吃饭、小八弹吉他、吉伊吃点心 |
| `DOWN` + `LONG_START` | 安静模式 / 唤醒，保存偏好 |

日常操作可直接使用网页配置页，无需方向事件。新设置统一存放在 `/sd/apps/chiikawa/settings.txt`，只在设置改变时写入；网页保存失败会显示错误，并保留当前运行设置。没有有效的新配置时兼容旧文件：`pet.txt` 取 `usagi`、`hachiware` 或 `chiikawa`，`quiet.txt` 取 `1` 为安静模式。已有有效 `settings.txt` 时以它为准。旧文件不会被删除或覆盖；都缺少时默认乌萨奇、普通模式、开启底部文字栏。

默认设置下，普通启动或换角色时挥手约 2.8 秒，紧接着展示当前角色专属动作（乌萨奇吃饭 4.8 秒、小八吉他 6 秒、吉伊点心 3.2 秒）。平时待机 6–14 秒，穿插不连续重复的随机动作；专属动作距离上次开始 30 秒后获得优先级，遇到正在进行的单人动作则等它结束。

默认不操作满 60 秒会切入三人合演，持续 12 秒，随后原来的伙伴回到屏幕中央。小八在合演中始终弹琴，因此选择另外两位也能看到吉他。合演结束再等 60 秒重复；主动互动、换角色或唤醒会重新计时。安静模式暂停随机动作和合演，手动互动完成后继续休息；普通打盹结束回到白天。Home 保持固件默认退出行为。

## 图片压缩与资源预算

| 资源 | 规格 | 大小 |
| --- | --- | --- |
| Launcher 图标 | 128×128，40 色量化后转 RGB PNG | 14,458 B（14.1 KiB） |
| 乌萨奇立绘包 | 8 个 144×160 画布内的姿态 | 51,701 B（50.5 KiB） |
| 小八立绘包 | 8 个姿态 | 50,688 B（49.5 KiB） |
| 吉伊立绘包 | 8 个姿态 | 39,144 B（38.2 KiB） |
| 三人合演素材包 | 6 个 88×100 小姿态 | 18,917 B（18.5 KiB） |
| 中文字体 | 14 px、2 bpp、ASCII + 中文子集 | 7,584 B（7.4 KiB） |
| 网页配置页 | 单个 HTML，复用现有图标 | 11,496 B |
| SD 安装包 | 11 个运行文件 | 201,298 B（196.6 KiB） |

立绘由母版裁切、缩放到实际显示尺寸，编码为 RGB565；省略黑色透明键区域，将连续不透明像素合并成条带，用 gzip 压缩。三个单人素材包共 472,749 B，压缩后 141,533 B，减少约 70%；合演素材从 44,879 B 压缩到 18,917 B。格式与统计见 [构建脚本](tools/build_sprites.py) 和 [素材报告](artwork/sprites/build-report.json)。图标预算为 16 KiB，含立绘安装包预算为 256 KiB。

启动时读取并解压当前角色与合演素材；切换角色只更换单人素材，合演缓存保持不变。绘制直接把缓存的不透明像素条带写入 canvas，不依赖 PNG/GIF 解码器，也不需要额外角色 canvas。素材缺失、损坏或固件缺少接口时，显示明确的重新安装提示，不静默退回几何角色、不在每帧重试。仅合演素材损坏时继续单人动画，暂停合演。

**文件压缩不等于运行内存减少。** 单个 320×240 RGB565 canvas 为 150 KiB；当前角色像素数据约 141–164 KiB，合演额外缓存 43,064 B（42.1 KiB）像素数据；另有条带 Lua 表、字体、运行时和切换时临时解压内存。实际内存峰值、加载时延和帧率尚未真机测量。活动动作每 80 ms 刷新，待机/睡觉每 160 ms 刷新，这些是实现参数。

原始大图不进安装包。`artwork/sprites/` 保存 1024×512、128 色索引 PNG 母版及[立绘提示词](artwork/sprites/prompts.md)；`artwork/logo-master.png` 保存图标母版及[图标提示词](artwork/logo-prompt.md)。母版由内置 imagegen 生成后压缩导入，重新构建无需再次生图。

## 开发与预览

需要 Python 3.10+；字体生成另外需要 Node.js 和 `lv_font_conv@1.5.3`。从仓库根目录执行：

```sh
python3 -m venv .venv
.venv/bin/pip install -r chiikawa/tools/requirements.txt
.venv/bin/python chiikawa/tools/build_images.py
.venv/bin/python chiikawa/tools/build_sprites.py
.venv/bin/python -m unittest discover -s chiikawa/tests -v
CHIIKAWA_PREVIEW_FONT=/path/to/NotoSansCJKsc-Medium.otf \
  .venv/bin/python chiikawa/tools/simulator.py --preview
python3 chiikawa/tools/build_package.py
```

修改中文文案后，先重新生成字体，再测试、生成预览及安装包：

```sh
python3 chiikawa/tools/build_font.py \
  --font /path/to/NotoSansCJKsc-Medium.otf \
  --converter /path/to/node_modules/lv_font_conv/lv_font_conv.js
```

预览优先读取 `CHIIKAWA_PREVIEW_FONT`；未设置时依次查找 `~/.local/share/holocubic-tools/NotoSansCJKsc-Medium.otf`、Linux 系统文泉驿字体。显式字体路径不存在时会报错，不依赖 `/tmp`。

可将构建工具放在持久目录：

```sh
mkdir -p "$HOME/.local/share/holocubic-tools"
curl -fL https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Medium.otf \
  -o "$HOME/.local/share/holocubic-tools/NotoSansCJKsc-Medium.otf"
npm install --prefix "$HOME/.local/share/holocubic-tools" lv_font_conv@1.5.3
```

字体来源：[Noto CJK](https://github.com/notofonts/noto-cjk/tree/main/Sans)，采用 SIL OFL，许可证随包提供。转换器和原始字体不提交到仓库。

直接在浏览器打开 `preview/index.html`，可选择三位角色、30 个动作场景（含完整合演与返回）和静态画面；支持手机布局与“减少动态效果”。按钮只控制浏览器预览，不向设备发送指令。预览由同一份设备 Lua 代码读取同一套素材，经 Lupa/Pillow 近似绘制，不是固件仿真器。GIF 为 320×240，设备截图为索引 PNG，网页截图为浏览器 PNG；预览素材约 8 MiB，仅用于开发，页面只加载当前选择的动画。

打包使用明确文件清单与固定 ZIP 元数据，可重复生成相同文件；每次更新 `dist/manifest.json` 中的字节数与 SHA-256，不打包母版、预览、测试或用户配置。

## 验证状态

**已完成设备网页/API 联调；屏幕观感与性能尚未真机验证。** 2026-09-08 已安装到 `192.168.18.1`，核实控制面板出现“应用页面”、网页保存、文字栏偏好、重启后恢复、立即弹吉他以及设备时间与东八区参考时间一致。已恢复验证前的小八、普通模式、文字栏开启及默认节奏。

320×240 仍是布局基准；实际屏幕分辨率、方向事件映射、字体显示、RGB565 颜色、内存峰值和帧率未通过物理屏幕观察或测量确认。设备 HTTP 能运行不能替代这些验证。

- 40 项自动测试通过：三角色分别 20 分钟随机动作、动作边缘与标题/底栏避让、双帧专属动作、配置故障、输入去重、安静恢复、时钟回绕、刷新间隔、重载与退出清理。
- 新增启动/切换/唤醒后的专属动作、10 分钟内吉他等待上限、60 秒来访 / 12 秒退场 / 再次来访、互动延期、安静暂停、回绕和停顿计时的行为验证。
- 网页测试验证参数边界、分块/过大请求、保存失败不应用、旧配置迁移、文字栏开关不打断动作、路由注销与失败降级、时间更新与异常降级。
- 素材测试验证启动/切换才读卡解压、缓存当前角色与合演小图、停止释放全部引用、缺失/损坏/错误尺寸或条带的降级处理、与母版构建结果一致、透明区域无重叠或遗漏。
- 图标、字体、元数据及 ZIP 完整性/可复现检查通过；已实际查看角色、吉他、吃饭、月夜、三人合演及桌面/手机浏览器预览，浏览器 30 个场景均能加载。

上板先确认倾斜事件，再验证交互；多次换角色观察加载和内存，确认开场专属动作、等待 60 秒观察三人合演并确认 12 秒后返回，再重开检查配置恢复，用 Home 多次进出检查稳定性。

## 网页开发与依据

[Lua 文档的 HTTP 服务](https://github.com/clocteck/holocubic-apps/blob/main/README_LUA.md#httpd-http-server)列出了 `httpd.dynamic()`、`httpd.unregister()`、请求 `getbody()` 和响应格式；同一文档说明注册 `app.route_base() .. "/"` 后固件自动识别 WebUI。[官方 NixieClock 示例](https://github.com/clocteck/holocubic-apps/blob/main/NixieClock/package/main.lua)提供普通 App 注册网页的参考。此应用保持 `kind = app`，无需另建后台 Service 或修改固件。

| 方法 | App 路由 | 用途 |
| --- | --- | --- |
| GET | `/chiikawa/` | 配置页面 |
| GET | `/chiikawa/api/settings` | 读取设置、动作、时间和版本 |
| POST | `/chiikawa/api/settings` | JSON 提交全部设置，验证后保存并生效 |
| POST | `/chiikawa/api/action` | JSON `action` 为 `signature`、`party` 或 `love` |

路径实际以 `app.route_base()` 为准；页面使用相对路径。请求体限制 1 KiB，数值与布尔值严格验证；网页接口缺失或注册失败时桌宠继续运行。不能把 HTTP 接口通过等同于屏幕显示、帧率与长期稳定性通过。

网页交互检查可选用 Playwright，环境变量指定本地安装：

```sh
CHIIKAWA_PLAYWRIGHT=/path/to/node_modules/playwright \
CHIIKAWA_CHROMIUM=/path/to/chrome \
  node chiikawa/tools/check_web_ui.cjs
```

它检查表单读写、文字栏开关、范围校验、互动、失败提示、断线重连和手机布局，并输出配置页截图。HTTP 路由与真实 Lua 状态变化另由 `tests/test_settings.py` 验证。

## 固件依据

使用全局 `app`、`key`、`tmr`、`file`、`zlib` 与 LVGL canvas。`zlib.gunzip(data)`、`lv_canvas_blit_rgb565(...)` 已查阅上游文档；素材像素采用 ESP32 的小端 RGB565，不调用猜测的图像加载接口。长事件只处理 `LONG_START`，忽略重复与结束事件。未注册 Home，不改变系统亮度或 CPU 频率。

[官方设备操作](https://clocteck.com/pages/holocubic) · [普通 App 指南](https://github.com/clocteck/holocubic-apps) · [Lua API](https://github.com/clocteck/holocubic-apps/blob/main/README_LUA.md) · [LVGL API](https://github.com/clocteck/holocubic-apps/blob/main/README_LVGL.md)

本项目为非官方同人应用，与 Chiikawa 权利方无关联。
