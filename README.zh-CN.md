# ![HoloCubic Apps](docs/banner.svg)

**简体中文**　·　[English](README.md)　 / 　[安装指南](#从-sd-卡安装)　·　[参与贡献](CONTRIBUTING.zh-CN.md)

为 HoloCubic（ESP32-S3）制作的离线 Lua 应用合集。把安装包解压到 SD 卡，就能让桌上的小屏幕变成海水鱼缸，或让一只会弹吉他的桌宠陪你工作。

项目面向支持 **Lua + LVGL 普通应用**的 HoloCubic 固件，按 320×240 横屏布局。安装现成应用无需编译或刷写固件。想自己做应用，也可以从这里学习动画播放、中文字体、网页设置和 SD 卡打包。

## 选择应用

| [小小鱼缸 · Little Ocean](aquarium/README.zh-CN.md) | [chiikawa 桌面宠物](chiikawa/README.zh-CN.md) |
| :---: | :---: |
| ![水母与热带鱼在珊瑚礁间游动](aquarium/preview/reef.gif) | ![小八弹吉他，乌萨奇和吉伊一起跳舞](chiikawa/preview/zh-CN/clips/hachiware-party.gif) |
| 鱼群和水母自动巡游，偶尔有鲨鱼经过。 | 中英双语桌宠，带时钟、网页设置和三人合演。 |
| [↓ 下载 v2.1.0 · 1.41 MiB](aquarium/dist/aquarium-sd.zip?raw=true) · [安装与排错](aquarium/README.zh-CN.md) | [↓ 下载 v1.5.0 · 198 KiB](chiikawa/dist/chiikawa-sd.zip?raw=true) · [使用与设置](chiikawa/README.zh-CN.md) |

两款应用都可以离线、静音运行。下载仓库后，在浏览器中打开 [鱼缸预览](aquarium/preview/index.html) 或 [桌宠预览](chiikawa/preview/index.html#zh-CN) 即可体验更多场景。请保留各自完整的 `preview/` 目录。

## 从 SD 卡安装

1. 下载上表中的应用 ZIP，解压到 **SD 卡根目录**。两款应用可以同时安装，合并同名的 `apps/` 目录即可。
2. 检查入口路径。鱼缸是 `/apps/aquarium/main.lua`，桌宠是 `/apps/chiikawa/main.lua`。如果多出一层 ZIP 文件名或 `package/`，Launcher 可能找不到应用。
3. 将卡装回设备，在 Launcher 重新扫描并打开应用。按 Home 退出。

**升级时**覆盖对应应用的文件，保留桌宠的 `settings.txt`、`pet.txt` 和 `quiet.txt`。如需手动安装，将应用目录下 `package/` 的全部内容复制到卡上的 `/apps/<app-id>/`。

## 兼容性

- **鱼缸**已在固件 1.208 上验证启动、片段切换和设备画面快照。若只显示静态图，请查看[启动日志说明](aquarium/README.zh-CN.md#日志与降级)。
- **桌宠**默认英文，运行时可从[网页设置](chiikawa/README.zh-CN.md#在手机或电脑上设置)切换为简体中文。网页控制需要浏览器能访问正在运行桌宠的设备。
- 320×240 是布局基准。物理屏幕观感、实际帧率和桌宠手势映射尚未真机验证。

## 开发与贡献

每个应用独立维护，`package/main.lua` 是设备入口，`dist/` 提供安装包和 SHA-256 清单。请从[贡献指南](CONTRIBUTING.zh-CN.md)了解目录、测试和打包流程。

[鱼缸开发指南](aquarium/docs/development.md) · [桌宠开发指南](chiikawa/docs/development.md) · [上游普通应用文档](https://github.com/clocteck/holocubic-apps)

## 项目与素材

这是社区项目，与 HoloCubic 官方及 Chiikawa 权利方无关联。桌宠使用同人创作，角色和美术素材需单独考虑使用权限。随包提供的 Noto Sans CJK 字体子集采用 [SIL Open Font License](chiikawa/package/font/OFL-NotoSansCJK.txt)。
