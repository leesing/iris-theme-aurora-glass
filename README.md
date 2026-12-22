# Aurora Glass 极光玻璃

为 [Iris](https://github.com/Alpenl/iris) 打造的现代玻璃质感深色主题。纯声明式主题：只有一个 `plugin.json`，不含 Wasm 代码，不执行任何插件逻辑。

![Aurora Glass 极光玻璃预览](preview.png)

*English below.*

## 功能

- **Win11 玻璃观感**：深蓝底色 `#0E131B`，悬浮控制栏 `#141C28E6`（90% 不透明）配 17% 白色玻璃描边 `#FFFFFF2B`，14px 圆角、52px 栏高、冰蓝强调色 `#78B4FF`。
- **更大更清晰的控件**：基于开源 [Lucide](https://lucide.dev/)（ISC 许可）重绘 49 枚 24×24、2.2px 描边的圆角图标；播放/暂停采用实心圆盘镂空造型，在控制栏中视觉权重突出。
- **一键预设**：内置「Aurora 沉浸观影」预设，切换无边框窗口 + 悬浮胶囊控制栏 + 收起侧栏 + 贴合视频比例。
- **细腻细节**：半透明进度轨道、柔和悬停色、统一的标题栏与侧栏配色。

## 权限说明

| 权限 | 用途 |
| --- | --- |
| `ui_theme` | 向 Iris 注册主题配色、尺寸、圆角、图标与预设。不申请网络、文件系统或播放控制权限。 |

## 兼容与验证

- **Iris 版本**：v0.0.43 及以上（`api_version: 0.0.3`）
- **已验证**：`plugin.json` 字段与 49 枚 SVG 均通过 Iris 安全静态子集校验；`pack.py --release-tag` 可复现打包并通过 SHA-256 校验。
- **未验证**：Windows 11 真机显示效果（含 DWM 材质表现）尚未实机逐项核对，欢迎反馈。

> 说明：主题无法新增/重排控制栏按钮，也不能直接启用系统级 Mica/Acrylic 材质。当前玻璃观感由半透明叠层与描边模拟；如需真正更大的按钮命中区，请在「设置 → 外观 → 界面大小」选择「大」或「特大」。截图、设置、播放列表、软解/硬解等入口见 Iris 的「更多(⋯)」菜单、顶栏或快捷键。

## 安装

在 Iris 中打开「设置 → 插件 → 发现 → 手动安装 → GitHub 仓库…」，输入：

```
leesing/iris-theme-aurora-glass
```

批准 `ui_theme` 权限后，在「设置 → 外观 → 主题与字体」选择 **Aurora Glass 极光玻璃**，再用右上角预设菜单或 `Ctrl+P` 选择「Aurora 沉浸观影」即可获得悬浮胶囊布局。

也可以通过 [Releases](https://github.com/leesing/iris-theme-aurora-glass/releases/latest) 下载 `community.aurora-glass-v0.1.0.irisplugin`，从「手动安装 → 本地安装包…」安装；或在开发者模式下指向 `dist/dev/` 热重载。恢复默认外观：`Ctrl+Alt+Shift+R`。

## 本地开发

```bash
python3 pack.py                       # 打包到 dist/ 并生成 SHA256SUMS
python3 pack.py --release-tag v0.1.0  # CI 校验标签与版本一致
python3 tools/build_theme.py          # 从 tools/icons/ 的 Lucide 源图标重建 plugin.json
python3 tools/make_preview.py         # 从 plugin.json 重新生成 preview.html
```

推送 `v*` 标签时，`.github/workflows/release.yml` 会自动打包并上传 `.irisplugin` 与 `SHA256SUMS`。

## 许可

主题代码采用 [MIT](LICENSE-MIT) 许可，Copyright (c) 2026 Leesing。内置图标取自 [Lucide](https://github.com/lucide-icons/lucide)（ISC License），已按 Iris 安全静态 SVG 子集归一化。

---

## English

A modern glassy dark theme for [Iris](https://github.com/Alpenl/iris). Declarative only: a single `plugin.json`, no Wasm, no executable code.

- **Look**: deep navy `#0E131B`, floating dock `#141C28E6` with a subtle 17% white glass border, 14px radii, 52px dock height, ice-blue accent `#78B4FF`.
- **Icons**: 49 bold rounded outline icons derived from [Lucide](https://lucide.dev/) (ISC), with a solid-disc play/pause glyph for stronger emphasis.
- **Preset**: "Aurora Immersive" switches to a frameless window, floating capsule dock, collapsed sidebar, and fit-to-video sizing.
- **Permission**: `ui_theme` only — registers colors, metrics, icons and the preset. No network, file or playback-control access.
- **Compatibility**: Iris v0.0.43+ (`api_version: 0.0.3`). Manifest and all SVGs pass Iris static validation; live Windows 11 rendering is not yet verified.

Install in Iris via **Settings → Plugins → Discover → Manual Install → GitHub Repository…** and enter `leesing/iris-theme-aurora-glass`, then pick **Aurora Glass 极光玻璃** under **Settings → Appearance → Theme & Fonts**.

Licensed under [MIT](LICENSE-MIT) (c) 2026 Leesing; icons from Lucide (ISC).
