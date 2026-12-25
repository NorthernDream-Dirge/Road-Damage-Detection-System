"""ui.components.icons: SmartRoad AI 原创线性 SVG 图标系统。

设计规范：
- 24x24 规范网格，渲染尺寸 18 / 20 px；
- 统一 1.5px 描边、圆润端点与转角（round cap / round join）；
- 单色 currentColor，随上下文文字颜色着色；
- 全站禁止使用 Emoji，所有图形语义均由本文件中的图标承担。
"""

from __future__ import annotations

import urllib.parse

# 品牌 Logo：透视双车道收敛线 + 上方精密识别角框，寓意智慧交通与视觉检测。
# 每一笔均为独立 path，便于启动动画逐笔绘制。
LOGO_PATHS = (
    '<path d="M3 8.5V5a2 2 0 0 1 2-2h3.5"/>',
    '<path d="M15.5 3H19a2 2 0 0 1 2 2v3.5"/>',
    '<path d="M5 21l6-12.5"/>',
    '<path d="M19 21l-6-12.5"/>',
    '<path d="M12 21v-2.4"/>',
    '<path d="M12 16.1v-1.9"/>',
    '<path d="M12 12.1v-1.3"/>',
)

ICON_PATHS = {
    # 品牌
    "logo": "".join(LOGO_PATHS),
    # 菜单
    "dashboard": (
        '<rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/>'
        '<rect x="13.5" y="3.5" width="7" height="4.5" rx="1.5"/>'
        '<rect x="13.5" y="11" width="7" height="9.5" rx="1.5"/>'
        '<rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/>'
    ),
    "scan": (
        '<path d="M3.5 8V5.5a2 2 0 0 1 2-2H8"/>'
        '<path d="M16 3.5h2.5a2 2 0 0 1 2 2V8"/>'
        '<path d="M20.5 16v2.5a2 2 0 0 1-2 2H16"/>'
        '<path d="M8 20.5H5.5a2 2 0 0 1-2-2V16"/>'
        '<path d="M7.5 12h9"/>'
    ),
    "archive": (
        '<rect x="3" y="4" width="18" height="4.5" rx="1.2"/>'
        '<path d="M4.5 8.5v9.5a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V8.5"/>'
        '<path d="M9.5 12.5h5"/>'
    ),
    "chip": (
        '<rect x="6.5" y="6.5" width="11" height="11" rx="2"/>'
        '<path d="M9.5 3v3.5M14.5 3v3.5M9.5 17.5V21M14.5 17.5V21'
        'M3 9.5h3.5M3 14.5h3.5M17.5 9.5H21M17.5 14.5H21"/>'
        '<path d="M10 12l1.5 1.5L14 11"/>'
    ),
    # 状态与告警
    "alert": (
        '<path d="M10.3 4.2 2.9 17.5A2 2 0 0 0 4.6 20.5h14.8a2 2 0 0 0 1.7-3L13.7 4.2a2 2 0 0 0-3.4 0z"/>'
        '<path d="M12 9.5v4"/>'
        '<path d="M12 17h.01"/>'
    ),
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "check_circle": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M8.5 12.2l2.4 2.4 4.6-4.8"/>'
    ),
    "info": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M12 11v5"/>'
        '<path d="M12 8h.01"/>'
    ),
    "dot": '<circle cx="12" cy="12" r="3"/>',
    # KPI 与通用
    "road": (
        '<path d="M6 20.5 9.5 3.5"/>'
        '<path d="M18 20.5 14.5 3.5"/>'
        '<path d="M12 5v2.5M12 10.5v3M12 16.5v3"/>'
    ),
    "search": (
        '<circle cx="11" cy="11" r="6.5"/>'
        '<path d="M20 20l-4.2-4.2"/>'
    ),
    "gauge": (
        '<path d="M4.5 16.5a8 8 0 1 1 15 0"/>'
        '<path d="M12 13l3.5-4"/>'
        '<circle cx="12" cy="13.5" r="1"/>'
    ),
    "target": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<circle cx="12" cy="12" r="4.5"/>'
        '<path d="M12 12h.01"/>'
    ),
    "chart": (
        '<path d="M3.5 3.5v17h17"/>'
        '<path d="M8 16.5v-4M12.5 16.5v-8M17 16.5v-6"/>'
    ),
    "donut": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<circle cx="12" cy="12" r="3.5"/>'
        '<path d="M12 3.5v5M20.5 12h-5"/>'
    ),
    "clock": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M12 7.5V12l3 2"/>'
    ),
    "sliders": (
        '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/>'
        '<circle cx="15" cy="7" r="2"/>'
        '<circle cx="9" cy="17" r="2"/>'
    ),
    "image": (
        '<rect x="3.5" y="4.5" width="17" height="15" rx="2"/>'
        '<circle cx="9" cy="10" r="1.6"/>'
        '<path d="M20.5 15.5 15.5 11 6 19.5"/>'
    ),
    "list": (
        '<path d="M9 6.5h11M9 12h11M9 17.5h11"/>'
        '<path d="M4.5 6.5h.01M4.5 12h.01M4.5 17.5h.01"/>'
    ),
    "tag": (
        '<path d="M20 13.4 13.4 20a1.9 1.9 0 0 1-2.7 0L3.5 12.8V3.5h9.3L20 10.7a1.9 1.9 0 0 1 0 2.7z"/>'
        '<path d="M8 8h.01"/>'
    ),
    "scale": (
        '<path d="M12 4v16M7.5 20h9"/>'
        '<path d="M5 7.5h14"/>'
        '<path d="M5 7.5 2.5 13a2.5 2.5 0 0 0 5 0z"/>'
        '<path d="M19 7.5 16.5 13a2.5 2.5 0 0 0 5 0z"/>'
    ),
    "gear": (
        '<circle cx="12" cy="12" r="3"/>'
        '<path d="M12 3v2.5M12 18.5V21M3 12h2.5M18.5 12H21M5.6 5.6l1.8 1.8M16.6 16.6l1.8 1.8'
        'M18.4 5.6l-1.8 1.8M7.4 16.6l-1.8 1.8"/>'
    ),
    "trend": (
        '<path d="M3.5 16.5l5.5-5.5 4 4 7.5-7.5"/>'
        '<path d="M15 7.5h5.5V13"/>'
    ),
    "folder": (
        '<path d="M3.5 7a2 2 0 0 1 2-2h3.8l2 2h7.2a2 2 0 0 1 2 2v8.5a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2z"/>'
    ),
    "file": (
        '<path d="M13.5 3.5H7a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V9z"/>'
        '<path d="M13.5 3.5V9H19"/>'
    ),
    "upload": (
        '<path d="M12 15.5V4"/>'
        '<path d="M7 8.5 12 3.5l5 5"/>'
        '<path d="M4 20h16"/>'
    ),
    "download": (
        '<path d="M12 4v11.5"/>'
        '<path d="M7 10.5l5 5 5-5"/>'
        '<path d="M4 20h16"/>'
    ),
    "video": (
        '<rect x="3" y="6" width="12.5" height="12" rx="2"/>'
        '<path d="M15.5 10.5 21 7.5v9l-5.5-3"/>'
    ),
    "camera": (
        '<path d="M4.5 7.5h2.8l1.7-2.5h6l1.7 2.5h2.8a2 2 0 0 1 2 2v8.5a2 2 0 0 1-2 2h-15a2 2 0 0 1-2-2V9.5a2 2 0 0 1 2-2z"/>'
        '<circle cx="12" cy="13.5" r="3.2"/>'
    ),
    "trash": (
        '<path d="M4 6.5h16"/>'
        '<path d="M9 6.5V4.5h6v2"/>'
        '<path d="M6.5 6.5l1 13a1.5 1.5 0 0 0 1.5 1.5h6a1.5 1.5 0 0 0 1.5-1.5l1-13"/>'
    ),
    "layers": (
        '<path d="M12 3.5 3.5 8 12 12.5 20.5 8z"/>'
        '<path d="M3.5 12 12 16.5 20.5 12"/>'
        '<path d="M3.5 16 12 20.5 20.5 16"/>'
    ),
}


def icon(
    name: str,
    size: int = 18,
    color: str = "currentColor",
    stroke_width: float = 1.5,
    class_name: str = "",
) -> str:
    """生成一个内联 SVG 图标字符串（单色线性风格）。"""
    inner = ICON_PATHS.get(name)
    if inner is None:
        raise KeyError(f"未知图标: {name}")
    cls = f' class="{class_name}"' if class_name else ""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{stroke_width}" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true"{cls}>{inner}</svg>'
    )


def logo_svg(size: int = 20, class_name: str = "", stroke_width: float = 1.5) -> str:
    """品牌 Logo SVG（逐笔独立 path，可配合 CSS 实现描边绘制动画）。"""
    cls = f' class="{class_name}"' if class_name else ""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="{stroke_width}" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true"{cls}>{"".join(LOGO_PATHS)}</svg>'
    )


def icon_data_uri(name: str, color: str = "#000000") -> str:
    """生成可用于 CSS mask 的 data URI 图标，配合 background: currentColor 着色。"""
    inner = ICON_PATHS.get(name)
    if inner is None:
        raise KeyError(f"未知图标: {name}")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="1.5" stroke-linecap="round" '
        f'stroke-linejoin="round">{inner}</svg>'
    )
    return f'url("data:image/svg+xml,{urllib.parse.quote(svg)}")'
