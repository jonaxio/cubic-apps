# 参与 HoloCubic Apps

**简体中文**　·　[English](CONTRIBUTING.md)

欢迎报告设备兼容性问题、改进现有应用或提交新的 Lua 应用。先阅读对应应用的使用说明和[开发约定](AGENTS.md)。

## 从哪里开始

| 目录 | 用途 |
| --- | --- |
| `<app-id>/package/` | SD 卡运行文件，入口为 `main.lua`，元数据为 `app.info` |
| `<app-id>/artwork/` | 美术母版、生成记录与开发素材 |
| `<app-id>/tools/` | 资源转换、桌面预览和打包脚本 |
| `<app-id>/tests/` | 状态、生命周期、资源和打包测试 |
| `<app-id>/preview/` | 浏览器预览页面、截图与动画 |
| `<app-id>/dist/` | 可解压到 SD 卡根目录的 ZIP 和校验清单 |
| `<app-id>/docs/` | 构建步骤、固件接口和验证范围 |

## 本地测试

使用 Python 3.10 或更高版本。以下命令在仓库根目录执行，可以直接使用已提交的运行素材。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r aquarium/tools/requirements.txt -r chiikawa/tools/requirements.txt
.venv/bin/python -m unittest discover -s aquarium/tests -v
.venv/bin/python -m unittest discover -s chiikawa/tests -v
```

需要重新生成素材或预览时，请按应用指南执行。两款应用使用不同的渲染方式。

- [小小鱼缸](aquarium/docs/development.md) 在电脑上合成完整 GIF，设备只切换片段。
- [chiikawa 桌宠](chiikawa/docs/development.md) 用 Lua 绘制画面，桌面预览依赖中文字体。修改中文文案后需要更新字体子集。

## 提交改动

1. 新应用使用独立的小写目录名，保持目录、Lua 路径和 ZIP 中的 `apps/<app-id>/` 一致。同步更新[首页](README.zh-CN.md)的预览和下载入口。
2. 为状态变化和异常处理补充测试。界面有变化时生成并查看预览。运行文件有变化时更新打包清单、ZIP 和 SHA-256。仅修改文档时检查链接即可。
3. 说明改动目的、验证命令和结果。区分桌面测试、设备接口联调与物理屏幕实测。
4. 标明新增素材来源和使用许可。请勿提交用户配置、设备备份、原始日志、凭据或本机路径。

## 反馈设备问题

请附应用版本、固件版本、复现步骤、预期和实际画面。鱼缸启动异常时可附 `startup.log` 中的 `mode` 与 `detail`。分享截图和日志前请遮盖设备地址、网络名称及其他个人信息。
