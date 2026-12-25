"""ui.components.sidebar: Manus 风格极简侧边栏（品牌区 + 菜单 + 状态脚注）。"""

from __future__ import annotations

import html
from typing import Sequence

import streamlit as st

from ui.components.icons import logo_svg


def render_sidebar(
    nav_options: Sequence[str],
    app_name: str,
    version: str,
    weights_name: str,
    weights_ready: bool,
    device: str,
) -> str:
    """渲染侧边栏并返回当前选中的页面名称。

    菜单仍使用 st.radio 承载状态（保证会话内导航稳定可靠），
    外观由 manus_theme.css 完全重绘：去除圆点，图标 + 中文标签，
    激活态为深炭黑圆角实底反白。
    """
    short_ver = ".".join(version.split(".")[:2]) if version else "1.0"
    st.markdown(
        '<div class="sr-rail-brand">'
        f'<div class="sr-rail-logo">{logo_svg(size=18)}</div>'
        '<div>'
        f'<div class="sr-rail-word">{app_name}<span class="sr-rail-ver">v{short_ver}</span></div>'
        '<div class="sr-rail-sub">路面缺陷智能巡检平台</div>'
        '</div>'
        '</div>'
        '<div class="sr-rail-label">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    selected = st.radio(
        label="功能导航",
        options=list(nav_options),
        index=0,
        key="main_nav_radio",
        label_visibility="collapsed",
    )

    dot_cls = "sr-dot is-live" if weights_ready else "sr-dot is-off"
    state_text = "READY" if weights_ready else "MISSING"
    st.markdown(
        '<div class="sr-rail-foot">'
        '<div class="sr-rail-foot-row">'
        '<span class="sr-rail-key">WEIGHTS</span>'
        f'<span class="sr-rail-val" title="{html.escape(weights_name)}">{html.escape(weights_name)}</span>'
        '</div>'
        '<div class="sr-rail-foot-row">'
        '<span class="sr-rail-key">DEVICE</span>'
        f'<span class="{dot_cls}"></span>'
        f'<span class="sr-rail-val">{html.escape(device)}</span>'
        f'<span class="sr-rail-key" style="margin-left:auto; min-width:0;">{state_text}</span>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    return selected
