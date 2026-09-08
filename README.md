# HoloCubic Apps

为 HoloCubic（ESP32-S3、3.2 寸屏幕）开发的 Lua 应用合集。当前按参考示例的 **320×240 横屏**布局，应用从 SD 卡加载。

## 应用目录

| App | 功能 | 预览 | 安装包 | 验证状态 |
| --- | --- | --- | --- | --- |
| [小小鱼缸 · Little Ocean](aquarium/README.md) | 写实海水水族馆，单解码器海景动画，鲨鱼来访，启动日志与静态降级 | [动态预览](aquarium/preview/index.html) | [下载 ZIP](aquarium/dist/aquarium-sd.zip) | 17 项测试通过；已部署并验证设备启动、片段切换及快照 |
| [chiikawa 桌面宠物](chiikawa/README.md) | 手绘风桌宠；小八吉他、三人合演、时间显示，网页配置与文字栏开关 | [交互预览](chiikawa/preview/index.html) | [下载 ZIP · 196.6 KiB](chiikawa/dist/chiikawa-sd.zip) | 40 项自动测试通过，设备网页已验证，屏幕与性能未验 |

### 小小鱼缸 · Little Ocean

![日常悠游与鲨鱼来访](aquarium/preview/featured.png)

v2.1.0 使用黄吊、小丑鱼、蓝吊、水母和偶尔出现的鲨鱼，离线自动运行，Home 默认退出。已在固件 1.208 确认 GIF 路径差异和多实例加载限制，改为单个完整海景动画解码器，并更新到设备。设备启动、片段切换、画面快照及安装文件回读通过；实物屏幕观感与实际帧率仍待确认。[浏览器预览](aquarium/preview/index.html)直接播放设备同款动画，安装与开发命令见 [App 说明](aquarium/README.md)。

### chiikawa 桌面宠物

![小八弹吉他，三位伙伴一起玩](chiikawa/preview/stills/hachiware-party.png)

无需联网的桌面伙伴，采用手绘风同人角色立绘与压缩后的三角色图标。开场约 3 秒展示专属动作；放置 60 秒后三人合演 12 秒，再回到原来的伙伴，素材采用压缩缓存；Home 按固件默认方式退出。设备采用倾斜手势，界面不显示实体方向键或长按提示，具体手势映射仍待真机确认。吉他和其他动作均无音效。运行时从设备控制面板的“应用页面”进入设置，可切换伙伴、控制底部文字栏、安静模式和合演节奏；右上角显示设备当地时间。

预览目录下载到本地后可直接用浏览器打开 `index.html`，支持三个角色、30 个动作场景（含三人合演）与静态预览；具体操作、开发命令和限制见 [chiikawa 使用说明](chiikawa/README.md)。

## 安装

1. 下载对应 App 的 ZIP，解压到 SD 卡根目录；压缩包已包含 `apps/<app-id>/` 层级。
2. 确认卡上的入口为 `/apps/<app-id>/main.lua`，例如 `/apps/chiikawa/main.lua`。设备挂载后对应 `/sd/apps/chiikawa/main.lua`。
3. 在 HoloCubic 的 Launcher 中重新扫描应用，然后打开。

也可以把各 App 的 `package/` **内部文件**手动复制到卡上的 `/apps/<app-id>/`，不要多套一层 `package/`。更新时覆盖应用资源并保留设备生成的用户配置，例如 chiikawa 的 `settings.txt`、`pet.txt` 与 `quiet.txt`。

## 新增与修改应用

每个 App 独立放在 `<app-id>/` 下，包含设备运行包 `package/`，以及按需提供的 `tools/`、`tests/`、`preview/` 和 `dist/`。

[AGENTS.md](AGENTS.md) 记录后续开发需要遵循的目录约定、固件 API 使用、绘图与动画、中文字体、资源清理、预览、测试和打包方法。新增应用时同步维护上方应用目录。

开发参考：[HoloCubic 普通 App 指南](https://github.com/clocteck/holocubic-apps) · [天气 App 示例](https://github.com/clocteck/holocubic-apps/tree/main/weather/package)。
