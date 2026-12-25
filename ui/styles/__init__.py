"""ui.styles: Manus 风格设计系统注入。

样式表集中维护于 ui/styles/manus_theme.css，此模块负责读取并附加
侧边栏菜单的定制 SVG 图标（CSS mask 方式，颜色跟随文字 currentColor）。
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Sequence

import streamlit as st

from ui.components.icons import icon_data_uri

THEME_CSS_PATH = Path(__file__).resolve().parent / "manus_theme.css"

# 与侧边栏菜单顺序一一对应的图标
NAV_ICON_NAMES: Sequence[str] = ("dashboard", "scan", "archive", "chip")


@lru_cache(maxsize=1)
def _load_theme_css() -> str:
    return THEME_CSS_PATH.read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def _nav_icon_css() -> str:
    blocks = []
    for idx, name in enumerate(NAV_ICON_NAMES, start=1):
        uri = icon_data_uri(name)
        blocks.append(
            f'[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-of-type({idx}) p::before {{'
            ' content: ""; display: inline-block; width: 18px; height: 18px;'
            ' margin-right: 11px; flex-shrink: 0; background: currentColor;'
            f" -webkit-mask: {uri} no-repeat center / contain;"
            f" mask: {uri} no-repeat center / contain; }}"
        )
    return "\n".join(blocks)


def inject_theme() -> None:
    """向当前页面注入 Manus 主题 CSS（每次脚本运行调用一次）。"""
    st.markdown(
        f"<style>\n{_load_theme_css()}\n{_nav_icon_css()}\n</style>",
        unsafe_allow_html=True,
    )


__all__ = ["inject_theme", "THEME_CSS_PATH", "NAV_ICON_NAMES"]
