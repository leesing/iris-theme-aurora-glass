#!/usr/bin/env python3
"""Generate a self-contained HTML preview of the Aurora Glass theme dock."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
theme = manifest["theme"]
icons = theme["icons"]
palette = {k: theme[k] for k in theme if isinstance(theme[k], str) and theme[k].startswith("#")}

HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aurora Glass 极光玻璃 · Iris 主题预览</title>
<style>
  :root {
    --window-bg: __WBG__;
    --panel: __PANEL__;
    --hover: __HOVER__;
    --selected: __SELECTED__;
    --line: __LINE__;
    --line-strong: __LINE_STRONG__;
    --text: __TEXT__;
    --text-muted: __MUTED__;
    --text-dim: __DIM__;
    --text-faint: __FAINT__;
    --accent: __ACCENT__;
    --danger: __DANGER__;
    --overlay: __OVERLAY__;
    --dock-bg: __DOCK__;
    --timeline-track: __TRACK__;
    --timeline-buffer: __BUFFER__;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    min-height: 100vh;
    background: var(--window-bg);
    color: var(--text);
    font-family: "Segoe UI Variable", "Segoe UI", "Microsoft YaHei UI", system-ui, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  .stage {
    position: relative;
    min-height: 500px;
    overflow: hidden;
    background:
      radial-gradient(ellipse 70% 60% at 22% 24%, rgba(120,180,255,.42), transparent 65%),
      radial-gradient(ellipse 55% 55% at 78% 72%, rgba(255,138,101,.38), transparent 62%),
      radial-gradient(ellipse 40% 40% at 58% 35%, rgba(140,110,255,.35), transparent 60%),
      linear-gradient(135deg, #101a2b 0%, #1c2a44 42%, #2b1f3a 100%);
  }
  .stage::after {
    content: "";
    position: absolute; inset: 0;
    background-image: linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px);
    background-size: 64px 64px;
    mask-image: linear-gradient(to bottom, transparent, #000 70%);
  }
  .stage-label {
    position: absolute; top: 22px; left: 28px;
    padding: 8px 14px; border-radius: 10px;
    background: rgba(14,19,27,.66);
    border: 1px solid var(--line-strong);
    backdrop-filter: blur(22px) saturate(140%);
    font-size: 12px; letter-spacing: .04em; color: var(--text-muted);
  }
  .stage-label b { color: var(--text); font-weight: 600; }
  .dock-wrap {
    position: absolute; left: 14px; right: 14px; bottom: 14px;
    display: flex; justify-content: center;
  }
  .dock {
    width: 100%; max-width: 1180px;
    border-radius: 14px;
    background: var(--dock-bg);
    border: 1px solid var(--line-strong);
    backdrop-filter: blur(28px) saturate(150%);
    -webkit-backdrop-filter: blur(28px) saturate(150%);
    box-shadow: 0 18px 48px rgba(0,0,0,.42), inset 0 1px 0 rgba(255,255,255,.08);
    padding: 7px 10px 6px;
  }
  .timeline-row { display: flex; align-items: center; gap: 10px; height: 22px; padding: 0 4px; }
  .time { font: 12px/1 "IBM Plex Mono", Consolas, monospace; color: var(--text); min-width: 40px; }
  .time-right { color: var(--text-dim); text-align: right; min-width: 44px; }
  .track {
    position: relative; flex: 1; height: 4px; border-radius: 99px;
    background: var(--timeline-track); cursor: pointer;
  }
  .track:hover { height: 6px; }
  .buffer { position: absolute; left: 0; top: 0; bottom: 0; width: 68%; background: var(--timeline-buffer); border-radius: 99px; }
  .fill { position: absolute; left: 0; top: 0; bottom: 0; width: 31%; background: var(--accent); border-radius: 99px; }
  .fill::after {
    content: ""; position: absolute; right: -5px; top: 50%; transform: translateY(-50%);
    width: 10px; height: 10px; border-radius: 50%; background: var(--text);
    box-shadow: 0 0 0 3px rgba(120,180,255,.28);
  }
  .marker { position: absolute; left: 62%; top: -2px; width: 2px; height: 8px; background: var(--accent); border-radius: 1px; }
  .controls-row { display: flex; align-items: center; gap: 4px; height: 52px; }
  .btn {
    height: 40px; min-width: 40px; padding: 0 8px;
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    border: 0; border-radius: 7px; background: transparent; color: var(--text-dim);
    cursor: pointer; transition: background .12s ease, color .12s ease, transform .12s ease;
  }
  .btn:hover { background: var(--hover); color: var(--text); }
  .btn.active { background: var(--selected); color: var(--text); }
  .btn svg { width: 20px; height: 20px; display: block; }
  .btn-play { min-width: 44px; color: var(--text); }
  .btn-play svg { width: 26px; height: 26px; filter: drop-shadow(0 0 10px rgba(255,255,255,.25)); }
  .btn-play:hover { background: var(--hover); }
  .spacer { flex: 1; }
  .vsep { width: 1px; height: 18px; margin: 0 6px; background: var(--line); }
  .speed {
    font: 12px/1 "IBM Plex Mono", Consolas, monospace; color: var(--text-muted);
    padding: 0 8px; height: 32px; border-radius: 7px; display: inline-flex; align-items: center;
    border: 0; background: transparent; cursor: pointer;
  }
  .speed:hover { background: var(--hover); color: var(--text); }
  .vol { display: inline-flex; align-items: center; gap: 4px; }
  .vol-bar { width: 68px; height: 4px; background: var(--timeline-track); border-radius: 99px; position: relative; }
  .vol-bar i { position: absolute; left: 0; top: 0; bottom: 0; width: 72%; background: var(--text-dim); border-radius: 99px; }
  .vol-bar i::after { content:""; position:absolute; right:-4px; top:50%; transform:translateY(-50%); width:8px; height:8px; border-radius:50%; background:var(--text); }
  .content { max-width: 1180px; margin: 0 auto; padding: 34px 28px 60px; }
  h1 { font-size: 24px; margin: 0 0 6px; letter-spacing: -.01em; }
  .sub { color: var(--text-muted); font-size: 14px; margin: 0 0 26px; line-height: 1.7; }
  .grid { display: grid; grid-template-columns: 1.05fr 1fr; gap: 20px; }
  .card {
    background: var(--panel); border: 1px solid var(--line-strong);
    border-radius: 12px; padding: 20px 22px;
  }
  h2 { font-size: 15px; margin: 0 0 14px; color: var(--text); }
  .swatches { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .sw { border-radius: 9px; overflow: hidden; border: 1px solid var(--line); background: var(--card-bg, #1A2230); }
  .sw .chip { height: 34px; }
  .sw .meta { padding: 6px 8px; font-size: 11px; color: var(--text-muted); }
  .sw .meta code { display:block; color: var(--text-dim); font: 10px/1.5 Consolas, monospace; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { text-align: left; padding: 8px 6px; border-bottom: 1px solid var(--line); }
  th { color: var(--text-dim); font-weight: 500; font-size: 12px; }
  td:first-child { color: var(--text); white-space: nowrap; }
  td:last-child { color: var(--text-muted); }
  .tag { display:inline-block; padding: 2px 7px; border-radius: 6px; font-size: 11px; background: var(--selected); color: var(--text); }
  .tag.alt { background: rgba(120,180,255,.16); color: var(--accent); }
  .note { margin-top: 16px; font-size: 12px; color: var(--text-faint); line-height: 1.7; }
  @media (max-width: 860px) { .grid { grid-template-columns: 1fr; } .vol-bar { display: none; } }
</style>
</head>
<body>
<div class="stage">
  <div class="stage-label"><b>iris · Aurora Glass 极光玻璃</b> &nbsp;|&nbsp; 无边框窗口 + 悬浮玻璃胶囊控制栏（预览）</div>
  <div class="dock-wrap">
    <div class="dock">
      <div class="timeline-row">
        <span class="time">12:34</span>
        <div class="track"><div class="buffer"></div><div class="fill"></div><div class="marker"></div></div>
        <span class="time time-right">-48:12</span>
      </div>
      <div class="controls-row" id="controls"></div>
    </div>
  </div>
</div>
<div class="content">
  <h1>Aurora Glass 极光玻璃</h1>
  <p class="sub">面向 Windows 11 的 Iris 声明式主题：深蓝云母质感、半透明悬浮胶囊底栏、14px 圆角、加粗 Lucide 图标，以及居中视觉重心突出的实心播放键。附带一键「Aurora 沉浸观影」预设。</p>
  <div class="grid">
    <div class="card">
      <h2>配色令牌</h2>
      <div class="swatches" id="swatches"></div>
      <p class="note">窗口背景强制不透明；控制栏 <code>dock_bg</code> 为 90% 不透明深色 + 17% 白色玻璃描边，在亮色画面上依然清晰可读。搭配「界面大小：大 / 特大」可获得更大的按钮命中区（32 / 36 px）。</p>
    </div>
    <div class="card">
      <h2>你要求的按钮在 Iris 中的落点</h2>
      <table>
        <thead><tr><th>功能</th><th>位置</th></tr></thead>
        <tbody id="keymap"></tbody>
      </table>
      <p class="note">Iris 主题为纯声明式（仅 <code>plugin.json</code>），控制栏的按钮集合与排布由宿主固定，主题无法新增或重排按钮；上表给出原生可达路径。</p>
    </div>
  </div>
</div>
<script>
const ICONS = __ICONS__;
const PALETTE = __PALETTE__;
const icon = (name, cls = "") => `<span class="${cls}">${ICONS[name] || ""}</span>`;
const btn = (name, title, extra = "") => `<button class="btn ${extra}" title="${title}">${icon(name)}</button>`;

document.getElementById("controls").innerHTML = [
  btn("prev", "上一个"),
  btn("play", "播放 / 暂停", "btn-play"),
  btn("next", "下一个"),
  btn("repeat", "循环模式"),
  '<div class="spacer"></div>',
  btn("subtitles", "字幕控制", "active"),
  btn("audio", "声轨切换"),
  '<button class="speed" title="倍速">1.00×</button>',
  `<div class="vol"><button class="btn" title="音量">${icon("volume")}</button><div class="vol-bar"><i></i></div></div>`,
  '<div class="vsep"></div>',
  btn("more", "更多控制（截图 / 设置 / 播放列表）"),
  btn("fullscreen", "全屏")
].join("");

const swatchNames = {
  window_bg: "窗口底色", panel: "面板", hover: "悬停", selected: "选中",
  line: "分隔线", line_strong: "玻璃描边", text: "主文字", text_muted: "次文字",
  accent: "强调 / 进度", danger: "警示", dock_bg: "悬浮控制栏", overlay: "浮层",
  timeline_track: "进度轨道", timeline_buffer: "缓冲", timeline_fill: "已播", timeline_ab: "A-B 循环"
};
document.getElementById("swatches").innerHTML = Object.entries(swatchNames).map(([k, label]) =>
  `<div class="sw"><div class="chip" style="background:${PALETTE[k]}"></div><div class="meta">${label}<code>${PALETTE[k]}</code></div></div>`
).join("");

const rows = [
  ["上一个 / 下一个", "原生控制栏左侧", ""],
  ["播放 / 暂停", "原生控制栏左侧 · 实心圆盘突出", ""],
  ["字幕控制", "原生控制栏右侧", ""],
  ["声轨切换", "原生控制栏右侧", ""],
  ["倍速", "原生控制栏右侧（1.00×）", ""],
  ["截图", "更多控制（⋯）或快捷键 S", "alt"],
  ["打开设置", "顶栏齿轮 / 更多控制 / Ctrl+,", "alt"],
  ["打开播放列表", "侧栏「播放列表」页 / Ctrl+L", "alt"],
  ["软解 / 硬解切换", "设置 → 播放 → 硬件解码", "alt"]
];
document.getElementById("keymap").innerHTML = rows.map(([a, b, cls]) =>
  `<tr><td>${a}</td><td><span class="tag ${cls}">${b}</span></td></tr>`
).join("");
</script>
</body>
</html>
"""

replacements = {
    "__WBG__": theme["window_bg"],
    "__PANEL__": theme["panel"],
    "__HOVER__": theme["hover"],
    "__SELECTED__": theme["selected"],
    "__LINE__": theme["line"],
    "__LINE_STRONG__": theme["line_strong"],
    "__TEXT__": theme["text"],
    "__MUTED__": theme["text_muted"],
    "__DIM__": theme["text_dim"],
    "__FAINT__": theme["text_faint"],
    "__ACCENT__": theme["accent"],
    "__DANGER__": theme["danger"],
    "__OVERLAY__": theme["overlay"],
    "__DOCK__": theme["dock_bg"],
    "__TRACK__": theme["timeline_track"],
    "__BUFFER__": theme["timeline_buffer"],
    "__ICONS__": json.dumps(icons, ensure_ascii=False),
    "__PALETTE__": json.dumps(palette, ensure_ascii=False),
}
for key, val in replacements.items():
    HTML = HTML.replace(key, val)

out = ROOT / "preview.html"
out.write_text(HTML, encoding="utf-8")
print(f"preview: {out} ({out.stat().st_size} bytes)")
