# HoloCubic 应用开发约定

本文件适用于整个仓库。后续新增或修改 App 时，先阅读这里和对应 App 的 README，再直接完成实现、必要验证、文档与产物更新。

## 项目与开发依据

- 硬件：用户的 HoloCubic，ESP32-S3，3.2 寸屏幕。
- 输入：官方产品页说明通过倾斜手势与 Home 按钮操作；不要把 `key.UP/DOWN/LEFT/RIGHT` 常量直接写成设备有实体方向键。App 内具体手势与方向事件的映射须核对实际固件；未确认前不显示方向键或长按操作提示。[官方操作说明](https://clocteck.com/pages/holocubic)
- 当前布局基准：**320×240 横屏**，来自天气示例；屏幕尺寸不等于分辨率，实际分辨率尚未由真机确认。没有新信息时延用该基准。
- 普通 App 使用固件提供的 **Lua + LVGL 全局绑定**，从 SD 卡运行；不需要为每个 App 编译 ESP32 固件。
- [普通 App 开发指南](https://github.com/clocteck/holocubic-apps)
- [天气示例](https://github.com/clocteck/holocubic-apps/tree/main/weather/package)
- [Lua API](https://github.com/clocteck/holocubic-apps/blob/main/README_LUA.md)
- [LVGL API](https://github.com/clocteck/holocubic-apps/blob/main/README_LVGL.md)
- 初版参考提交：`ce40ec1ce226905fa754cecc76b27831f90c86db`。新增接口或遇到兼容性问题时查阅上游对应实现/文档；不要根据桌面 Lua、标准 LVGL C API 或其他固件猜测绑定名称、参数及可用性。

## 目录与安装包

每个 App 独占一个目录，推荐小写下划线 ID：

```text
<app-id>/
  README.md                 功能、操作、安装、开发命令、验证状态
  package/                  设备运行所需的完整文件
    app.info                必需：应用元数据
    main.lua                入口，与 app.info 的 entry 对应
    main.png                Launcher 图标
    info.html               应用介绍
    font/                   按需提供字体及许可证
    assets/                 按需提供资源
  tools/                    字体、预览、打包等可复现脚本
  tests/                    有实际行为验证价值的测试
  preview/                  预览页面及生成的图片/动画
  dist/<app-id>-sd.zip       可直接解压到 SD 卡根目录
```

- `app.info` 是 `key = value` 文本，**不是 JSON**。提供 name、kind、category、catalog_scope、entry、icon、description、version，可补充 `name_zh_cn` / `description_zh_cn` 等多语言字段。
- 普通应用使用 `kind = app`，本仓库应用使用 `catalog_scope = community`。category 采用上游支持的分类，例如 game、weather、clock、media、tool。
- `package/` 内容部署到卡上的 `/apps/<app-id>/`，设备挂载后为 `/sd/apps/<app-id>/`。ZIP 必须包含 `apps/<app-id>/` 层级，不能夹带 `package/` 层级。
- Lua 文件操作优先显式 `/sd/...` 路径；需要 LVGL 文件路径时按绑定文档使用 `S:/...`。目录 ID、代码中的 BASE、打包路径必须一致。
- 打包只包含运行资源；不要打入预览、测试、开发依赖、密钥或运行时生成的用户配置。使用明确清单，新增资源时同步更新清单。
- 更新应用时保留用户配置；根目录 `.gitignore` 排除运行时文件及开发缓存。
- chiikawa v1.4.0 的配置以 `settings.txt` 为准，无有效新配置时兼容 `pet.txt` / `quiet.txt`；这三个文件均不进入安装包。WebUI 使用 `app.route_base()` 与本 App 的 `httpd.dynamic` 路由，退出时仅注销自身路由，不停止全局 HTTP 服务。

## Lua、绘图与资源生命周期

- 固件模块如 `app`、`key`、`tmr`、`file` 已是全局表；LVGL 接口如 `lv_canvas_create` 是全局函数。先按已有实现使用，不随意添加宿主不支持的依赖。
- `chiikawa/package/main.lua` 是当前完整范例：启动、状态更新、绘制、输入、保存与停止。复用结构时更换应用全局名称和目录，避免不同 App 共用状态。
- 动作/业务状态与绘图函数分开，便于在桌面测试。界面动画使用 `tmr` 调度，不使用忙等；用 `millis()` 差值推进动画，处理回绕及长时间停顿。
- 动态画面优先使用适合资源预算的原生 LVGL 控件或 canvas。简单角色可以用圆角矩形、线条等程序绘制；新 App 是否需要位图由实际视觉需求决定。
- chiikawa v1.4.0 按用户要求使用手绘风同人立绘，不再用几何图元拼角色。24 个姿态的母版在 `artwork/sprites/`，用 `tools/build_sprites.py` 编译为 `assets/*.csp.gz`。启动时读取/解压当前角色与 6 个 88×100 合演姿态，缓存 RGB565 不透明条带，用 `lv_canvas_blit_rgb565` 绘制；换角色只更换单人素材，动画帧及合演切换不读取或解压素材。合演缓存额外约 42.1 KiB 像素数据。
- 当前桌宠只有一个 320×240 RGB565 canvas，像素缓冲约 150 KiB；动作每 80 ms 刷新，待机/打盹每 160 ms 刷新。这是实现参数，不是实测帧率；字体、Lua、LVGL 另有内存开销。
- canvas 每帧用 `lv_canvas_frame_begin/end` 包裹绘制；传入整数坐标，检查全部动作及边缘位置。不要每帧创建新的 LVGL 对象、载入字体或解码资源。
- 普通按键优先用 `key.on(code, callback)`，只响应所需事件；如短按用 `key.SHORT`，避免 START 和 SHORT 重复触发。默认让 HOME 保持固件退出行为。
- 提供可重复调用的 `stop()`：停止/注销定时器、解绑本 App 的输入、删除对象，再释放其引用的字体/图片资源。重载入口先停止旧实例。
- 定时器中检查 `app.exiting()`；不要假设退出回调必定获得执行机会，也不要捏造未在上游文档中定义的生命周期事件。
- 保存设置时处理文件缺失、损坏与写入失败；只在设置变化时写入，不在动画帧中写 SD 卡。不顺带修改系统亮度、CPU 频率或其他全局设置。

## 中文字体与预览

- 内置字体不能被假定包含中文。中文界面随包提供 LVGL 二进制子集字体，附上字体许可证；加载失败时采用明确的降级显示。
- chiikawa 使用 Noto Sans CJK SC Medium、`lv_font_conv@1.5.3`、14 px、2 bpp、ASCII 和应用中文子集。新增中文后运行 `tools/build_font.py`，同步更新字符集和字体文件。
- 字体源文件和转换器不在仓库中；自行准备持久的本地路径，具体参数见 App README。不要依赖上次会话留在 `/tmp` 的文件。
- chiikawa 的桌面预览由 **同一份设备 Lua 绘图代码**通过 Python/Lupa 的 API 替身运行，再由 Pillow 绘制。它近似展示视觉效果，不是 ESP32 或 LVGL 固件仿真器。
- 生成预览可通过 `CHIIKAWA_PREVIEW_FONT` 显式指定本地字体。界面变化后更新相关 PNG、GIF、图标和浏览器预览，确保与最新源码一致。v1.1.0 的 Launcher 图标由 `artwork/logo-master.png` 经 `tools/build_images.py` 独立生成，预览脚本不覆盖它；设备图标预算为 16 KiB。

## 当前 App 的工作命令

从仓库根目录执行；各 App 的具体脚本以其 README 为准：

```sh
python3 -m venv .venv
.venv/bin/pip install -r chiikawa/tools/requirements.txt
.venv/bin/python chiikawa/tools/build_sprites.py
.venv/bin/python -m unittest discover -s chiikawa/tests -v
CHIIKAWA_PREVIEW_FONT=/path/to/NotoSansCJKsc-Medium.otf \
  .venv/bin/python chiikawa/tools/simulator.py --preview
python3 chiikawa/tools/build_package.py
```

中文文案变化时，先生成字体，再生成预览及安装包：

```sh
python3 chiikawa/tools/build_font.py \
  --font /path/to/NotoSansCJKsc-Medium.otf \
  --converter /path/to/node_modules/lv_font_conv/lv_font_conv.js
```

## 修改与新增 App 的交付要求

1. 阅读现有代码及 App 文档，确定所需固件 API、输入方式和显示布局。需求足够明确时直接实施，沿用合理默认值。
2. 完成设备可运行的 `package/`；新增 App 时同时提供元数据、图标、介绍和安装说明。只借鉴需要的机制，不复制无关的天气联网逻辑或桌宠行为。
3. 对状态转换、持久化、事件处理和生命周期等实质逻辑做适当验证；不为纯文档或简单静态调整添加形式化测试。
4. 界面变更生成并实际查看预览；源码/资源变化后重新打包并检查 ZIP 层级及完整性。只改仓库文档时无需重打包。
5. 更新 App README（默认英文 `README.md` 和简体中文 `README.zh-CN.md`）；新增、删除或重命名 App 时同步更新根 README 的应用目录、预览与下载链接。
6. 交付时说明实现内容、产物入口、验证结果及尚未验证的部分。没有设备连接或实测证据时明确写“尚未真机验证”，不要把测试替身的通过等同于固件兼容性、性能或上板成功。

当前应用：`chiikawa` v1.5.0（三角色立绘桌宠，默认英文，网页和桌宠共用 `language`（`en` / `zh-CN`），网页配置、时间显示与底部文字栏开关，默认放置 60 秒后三人合演 12 秒，42 项自动测试通过，v1.4.0 设备网页/API 已验证，语言切换、屏幕与性能尚未真机验证）；`aquarium` v2.1.0（写实海水水族馆，单个完整海景 GIF 解码器，黄吊、小丑鱼、水母与鲨鱼；固件 1.208 实测 GIF 源必须使用 `/sd/...`，不能套用图片的 `S:/...` 路径；多 GIF 同时加载仍遇到资源限制，现由电脑预合成两段 32 秒动画，设备仅换源；17 项测试和原生回归通过，已部署并验证启动、片段切换与画面快照，物理屏幕观感和实际帧率待确认）。各 App 验证范围见其 README；网页/API 联调不能替代物理屏幕与性能实测。aquarium 的工具命令见其 README：先 build_assets.py，再 build_scenes.py、build_images.py、预览和打包。artwork/compiled/ 是开发素材，运行包只含两段完整海景 GIF 与静态图；预览直接播放交付 GIF。正常画面无文字，故障提示用英文；startup.log 不进入安装包。设备 HTTP 更新使用 tools/device.py，先备份被替换文件，再按白名单上传并回读校验；不改其他应用或用户配置。
