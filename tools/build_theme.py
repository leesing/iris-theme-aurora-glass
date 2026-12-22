#!/usr/bin/env python3
"""Build and package the Iris "Aurora Glass" declarative theme.

Reads open-source Lucide SVG icons (ISC License), normalizes them into the strict
safe static SVG subset required by Iris, validates the resulting manifest, and
writes both the installable .irisplugin archive and a dev folder for hot reload.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LUCIDE = ROOT / "tools" / "icons"

PLUGIN_ID = "community.aurora-glass"
VERSION = "0.1.0"

# ---------------------------------------------------------------------------
# Strict subset validation, mirroring crates/iris-api/src/svg.rs
# ---------------------------------------------------------------------------
ALLOWED_TAGS = {
    "svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon",
}
FORBIDDEN_TOKENS = (
    "<!", "<?", "&#", "javascript:", "vbscript:", "data:", "url(",
    "@import", "xlink:href", "xmlns:xlink",
)
FORBIDDEN_ATTRS = {"href", "style", "filter", "clip-path", "mask", "src"}
TAG_RE = re.compile(r"<(/?)([A-Za-z_][A-Za-z0-9_:-]*)([^>]*?)(/?)>")
ATTR_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_:-]*)\s*=\s*\"([^\"]*)\"|'([^']*)'")


def validate_safe_svg(svg: str, name: str) -> None:
    raw = svg.strip()
    assert len(raw.encode("utf-8")) <= 16 * 1024, f"{name}: SVG > 16 KiB"
    for token in FORBIDDEN_TOKENS:
        assert token.lower() not in raw.lower(), f"{name}: forbidden token {token!r}"
    assert raw.startswith("<svg") and raw.endswith("</svg>"), f"{name}: bad root"

    tags = list(TAG_RE.finditer(raw))
    assert 2 <= len(tags) <= 128, f"{name}: tag count {len(tags)}"
    assert tags[0].group(1) == "" and tags[0].group(2) == "svg", f"{name}: root not <svg>"
    assert tags[-1].group(1) == "/" and tags[-1].group(2) == "svg", f"{name}: bad closing"

    root_attrs = {}
    for m in ATTR_RE.finditer(tags[0].group(3)):
        k = m.group(1)
        v = m.group(2) if m.group(2) is not None else m.group(3)
        assert k not in root_attrs, f"{name}: duplicate root attr {k}"
        root_attrs[k] = v
        if k.startswith("on") or k.endswith(":href") or k.lower() in FORBIDDEN_ATTRS:
            raise AssertionError(f"{name}: forbidden root attr {k}")

    width = height = None
    if "width" in root_attrs:
        width = float(root_attrs["width"].removesuffix("px"))
    if "height" in root_attrs:
        height = float(root_attrs["height"].removesuffix("px"))
    if "viewBox" in root_attrs:
        parts = [float(x) for x in re.split(r"[\s,]+", root_attrs["viewBox"].strip())]
        assert len(parts) == 4, f"{name}: bad viewBox"
        vb_w, vb_h = parts[2], parts[3]
        if width is None and height is not None:
            width = height * vb_w / vb_h
        if height is None and width is not None:
            height = width * vb_h / vb_w
        width = width if width is not None else vb_w
        height = height if height is not None else vb_h
    assert width is not None and height is not None, f"{name}: missing dimensions"
    assert 1 <= width <= 1024 and 1 <= height <= 1024, f"{name}: dimensions out of range"
    assert max(width, height) / min(width, height) <= 64, f"{name}: aspect > 64:1"

    for idx, m in enumerate(tags):
        closing, tag, attrs, self_closing = m.groups()
        assert tag in ALLOWED_TAGS, f"{name}: disallowed tag {tag}"
        if idx == 0:
            assert not closing and not self_closing and tag == "svg"
            continue
        if 0 < idx < len(tags) - 1:
            assert tag != "svg", f"{name}: nested <svg>"
        seen = set()
        for am in ATTR_RE.finditer(attrs):
            k = am.group(1).lower()
            assert k not in seen, f"{name}: duplicate attr {k}"
            seen.add(k)
            assert not k.startswith("on"), f"{name}: event attr {k}"
            assert not k.endswith(":href") and k not in FORBIDDEN_ATTRS, f"{name}: forbidden attr {k}"


def normalize_lucide(filename: str, stroke_width: str = "2.2") -> str:
    src = (LUCIDE / f"{filename}.svg").read_text(encoding="utf-8")
    inner = src[src.index(">") + 1:src.rindex("</svg>")]
    inner = " ".join(inner.split())
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
        'viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" '
        f'stroke-linejoin="round">{inner}</svg>'
    )


# Custom solid-disc transport glyphs: high visual weight with a transparent cutout,
# so the play/pause button reads as a prominent primary action on the dock.
PLAY_DISC = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
    '<path fill="currentColor" fill-rule="evenodd" '
    'd="M12 1.25C6.062 1.25 1.25 6.062 1.25 12S6.062 22.75 12 22.75 22.75 17.938 22.75 12 17.938 1.25 12 1.25Z'
    'M9.6 7.75v8.5L16.9 12 9.6 7.75Z"/></svg>'
)
PAUSE_DISC = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
    '<path fill="currentColor" fill-rule="evenodd" '
    'd="M12 1.25C6.062 1.25 1.25 6.062 1.25 12S6.062 22.75 12 22.75 22.75 17.938 22.75 12 17.938 1.25 12 1.25Z'
    'M9.2 8h2.2v8H9.2zM12.6 8h2.2v8h-2.2z"/></svg>'
)
STAR_FILLED = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
    'fill="currentColor" stroke="currentColor" stroke-width="1.5" '
    'stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16'
    'l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878'
    'l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0'
    'L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 2.12 0 0 0-.611-1.879'
    'L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z"/></svg>'
)
FLIP_H = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
    'stroke-linejoin="round"><path d="M12 3v18"/><path d="M8 7 3 12l5 5V7Z"/>'
    '<path d="m16 7 5 5-5 5V7Z"/></svg>'
)

# Host icon name -> Lucide source name (or raw custom SVG)
ICON_MAP: dict[str, str] = {
    "play": "__PLAY_DISC__",
    "pause": "__PAUSE_DISC__",
    "prev": "skip-back",
    "next": "skip-forward",
    "star": "star",
    "star-fill": "__STAR_FILLED__",
    "fullscreen": "maximize",
    "fullscreen-exit": "minimize-2",
    "panel-left": "panel-left",
    "panel-right": "panel-right",
    "subtitles": "captions",
    "audio": "audio-lines",
    "volume": "volume-2",
    "volume-mute": "volume-x",
    "video": "film",
    "photo": "image",
    "fit": "scan",
    "plus": "plus",
    "minus": "minus",
    "settings": "settings",
    "folder-open": "folder-open",
    "refresh": "rotate-cw",
    "repeat": "repeat-2",
    "rotate": "rotate-cw",
    "close": "x",
    "minimize": "minus",
    "maximize": "square",
    "restore": "square-dashed",
    "check": "check",
    "pin": "pin",
    "search": "search",
    "sort": "arrow-up-down",
    "camera": "camera",
    "info": "info",
    "more": "ellipsis",
    "folder": "folder",
    "arrow-up": "arrow-up",
    "filmstrip": "film",
    "music": "audio-waveform",
    "flip-h": "__FLIP_H__",
    "aspect": "rectangle-horizontal",
    "puzzle": "puzzle",
    "command": "command",
    "globe": "globe",
    "layers": "layers",
    "sliders": "sliders-horizontal",
    "bookmark": "bookmark",
    "link": "link",
    "menu": "menu",
}

RAW_ICONS = {
    "__PLAY_DISC__": PLAY_DISC,
    "__PAUSE_DISC__": PAUSE_DISC,
    "__STAR_FILLED__": STAR_FILLED,
    "__FLIP_H__": FLIP_H,
}

# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------
TOP_FIELDS = {
    "id", "name", "version", "protocol", "abi", "api_version", "author",
    "description", "entry", "permissions", "theme", "preset",
}
THEME_FIELDS = {
    "name", "mode", "ui_font", "mono_font", "window_bg", "panel", "hover",
    "selected", "line", "line_strong", "text", "text_muted", "text_dim",
    "text_faint", "accent", "accent_text", "danger", "overlay", "scrim", "titlebar_bg",
    "dock_bg", "sidebar_bg", "card_bg", "timeline_track", "timeline_buffer",
    "timeline_fill", "timeline_ab", "timeline_marker", "titlebar_height",
    "dock_height", "row_height", "corner_radius", "corner_radius_md",
    "corner_radius_sm", "shell", "icons",
}
SHELL_FIELDS = {"hide_dividers", "floating_dock_max_width", "dock_margin"}
PRESET_FIELDS = {"name", "description", "icon", "layout", "playback", "open_source_id"}
LAYOUT_FIELDS = {
    "theme", "window_frame", "dock_style", "fit_window_to_video", "directory_side",
    "directory_width", "directory_open", "sidebar_mode", "always_on_top",
    "photo_filmstrip", "osd_anchor", "window_size", "exclusive_sidebar",
}
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")


def build_manifest() -> dict:
    icons = {}
    for host_name, source in ICON_MAP.items():
        svg = RAW_ICONS.get(source) or normalize_lucide(source)
        validate_safe_svg(svg, host_name)
        icons[host_name] = svg

    return {
        "id": PLUGIN_ID,
        "name": "Aurora Glass",
        "version": VERSION,
        "protocol": 2,
        "abi": 2,
        "api_version": "0.0.3",
        "author": "Leesing",
        "description": (
            "Windows 11 玻璃质感现代深色主题：半透明悬浮胶囊控制栏、加大圆角与栏高、"
            "基于 Lucide 的加粗现代图标，附带一键沉浸观影预设。"
        ),
        "entry": None,
        "permissions": ["ui_theme"],
        "theme": {
            "name": "Aurora Glass 极光玻璃",
            "mode": "dark",
            "window_bg": "#0E131B",
            "panel": "#161D28",
            "hover": "#243043",
            "selected": "#2E3C53",
            "line": "#FFFFFF14",
            "line_strong": "#FFFFFF2B",
            "text": "#F4F7FC",
            "text_muted": "#C8D3E4",
            "text_dim": "#9EADC4",
            "text_faint": "#7A8AA3",
            "accent": "#78B4FF",
            "accent_text": "#0B111A",
            "danger": "#FF7B8A",
            "overlay": "#1A2331F5",
            "scrim": "#05070BB8",
            "titlebar_bg": "#121924E8",
            "dock_bg": "#141C28E6",
            "sidebar_bg": "#131A24F2",
            "card_bg": "#1A2230",
            "timeline_track": "#FFFFFF24",
            "timeline_buffer": "#FFFFFF45",
            "timeline_fill": "#78B4FF",
            "timeline_ab": "#FFC978",
            "timeline_marker": "#78B4FF",
            "titlebar_height": 40,
            "dock_height": 52,
            "row_height": 34,
            "corner_radius": 14,
            "corner_radius_md": 10,
            "corner_radius_sm": 7,
            "ui_font": ".SystemUIFont",
            "mono_font": "IBM Plex Mono",
            "shell": {
                "hide_dividers": False,
                "dock_margin": 14,
                "floating_dock_max_width": 1180,
            },
            "icons": icons,
        },
        "preset": {
            "name": "Aurora 沉浸观影",
            "description": "无边框窗口 + 悬浮玻璃胶囊控制栏 + 收起侧栏 + 贴合视频比例",
            "icon": "layers",
            "layout": {
                "theme": "self",
                "window_frame": "frameless",
                "dock_style": "floating",
                "fit_window_to_video": True,
                "directory_open": False,
            },
        },
    }


def validate_manifest(m: dict) -> None:
    assert set(m) <= TOP_FIELDS, f"unknown top fields: {set(m) - TOP_FIELDS}"
    assert m["protocol"] == 2 and m["abi"] == 2 and m["api_version"] == "0.0.3"
    assert m["entry"] is None and m["permissions"] == ["ui_theme"]
    t = m["theme"]
    assert set(t) <= THEME_FIELDS, f"unknown theme fields: {set(t) - THEME_FIELDS}"
    assert t["mode"] in {"dark", "light"}
    for k, v in t.items():
        if k in {"window_bg", "panel", "hover", "selected", "line", "line_strong",
                 "text", "text_muted", "text_dim", "text_faint", "accent",
                 "accent_text", "danger", "overlay", "scrim", "titlebar_bg",
                 "dock_bg", "sidebar_bg", "card_bg", "timeline_track",
                 "timeline_buffer", "timeline_fill", "timeline_ab", "timeline_marker"}:
            assert isinstance(v, str) and HEX_RE.match(v), f"bad color {k}={v}"
        elif k in {"titlebar_height", "dock_height", "row_height", "corner_radius",
                   "corner_radius_md", "corner_radius_sm"}:
            assert 0 <= v <= 512, f"bad metric {k}={v}"
    assert set(t["shell"]) <= SHELL_FIELDS
    assert 0 <= t["shell"]["dock_margin"] <= 128
    assert 0 <= t["shell"]["floating_dock_max_width"] <= 4096
    assert len(t["icons"]) <= 128
    p = m["preset"]
    assert set(p) <= PRESET_FIELDS
    assert set(p["layout"]) <= LAYOUT_FIELDS
    assert p["layout"]["theme"] == "self"
    assert p["layout"]["window_frame"] in {"standard", "frameless"}
    assert p["layout"]["dock_style"] in {"standard", "floating"}


def main() -> None:
    manifest = build_manifest()
    validate_manifest(manifest)
    text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    plugin_json = ROOT / "plugin.json"
    plugin_json.write_text(text, encoding="utf-8")

    print(f"Validated {len(manifest['theme']['icons'])} SVG icons and manifest OK")
    print(f"plugin.json : {len(text.encode('utf-8'))} bytes")
    print("Run `python3 pack.py` to build the reproducible .irisplugin and SHA256SUMS.")


if __name__ == "__main__":
    main()
