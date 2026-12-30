# 浮岛画廊 Atelier（标准分发版）

一套面向 **WebSpeak v0.3.5+ / v0.3.7** 的通用中性 **Open-Skin v3** 纯视觉皮肤包（`atelier.gallery.wskin`）。

- **纯视觉改动，零服务端补丁**：不包含任何 JS 或后端修改，直接上传到原版 WebSpeak 后台即可启用。
- **完整保留原版全部功能**：首页服务器地址 / 密码 / 昵称 / 频道选择 / 保持身份 / 公告 / 访客数；语音页动态频道树、成员右键菜单与拖拽调度、左下音控坞（麦克风 / 扬声器 / 设置 / 共享伴奏 / 共享屏幕与停止共享）、顶栏语音性能面板、插件应用库入口、邀请链接按钮、皮肤切换器、语言切换器与退出按钮。
- **内置 6 套昼夜配色热切换**（纯声明式 CSS，默认「晴空浮岛」）：
  - 暗夜系列：`暮色暗夜`、`星夜深海`、`绛紫霓暮`
  - 昼光系列：`暖岩白昼`、`晴空浮岛`、`樱雾晚霞`
  - 说明：因标准 Open-Skin 皮肤不含自定义脚本，在顶栏切换的配色**仅在当前会话有效**，刷新页面后会回到默认「晴空浮岛」。
- **视觉细节**：主题色发言强调（去绿）、圆角无蓝框聊天气泡、统一音频设置弹窗配色、修复右键「调度到」子菜单被 `backdrop-filter` 截断滚动的问题、支持窄屏与移动端响应式。

## 安装方法

1. 登录你的 WebSpeak 管理后台（`/admin`）。
2. 进入 **外观 / 皮肤管理**，点击 **上传皮肤包**，选择 `dist/atelier.gallery.wskin`。
3. 上传校验通过后，启用并将 **`浮岛画廊 Atelier`** 设为默认皮肤（或在前端皮肤菜单里切换）。
4. 首次访问若弹出「皮肤与插件授权」提示，勾选同意即可看到完整自定义界面。

## 文件说明

- `dist/atelier.gallery.wskin`：可直接分发的标准皮肤包。
- `skin.json`：WebSpeak 官方皮肤商店元数据（由 `build.py` 自动写入包路径与 SHA-256）。
- `schemas/`：`theme.json`、`content.json`、`components.json`。
- `css/`：模块化样式源码（`00-tokens.css` ~ `70-accessibility.css`）。
- `build.py`：本地打包脚本（依赖 Python 3 + Pillow + 本机 Chrome 生成 `preview.webp`，并自动更新 `skin.json`）。
- `LICENSE`：MIT 开源协议。

## 发布到官方皮肤商店

1. 运行 `python build.py`，确认 `dist/atelier.gallery.wskin` 与 `skin.json` 中的 `version`、`minAppVersion`、`sha256` 一致。
2. 提交并打不可变版本标签（如 `v1.0.0`）后推送到 GitHub。
3. 在 `Huddle-Up-Forge/webspeak-skins` 的 `index.json` 中提交 PR，登记 `id: "atelier.gallery"` 与本仓库地址。

## 许可

MIT License
