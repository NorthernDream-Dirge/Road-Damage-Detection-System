"""ui.components.splash: 首屏品牌启动动画（Splash Screen）。

- 每个浏览器会话仅播放一次：由 st.session_state["intro_shown"] 控制，
  切换菜单、点击检测按钮等重新运行脚本时不会重复触发；
- 纯 CSS + 内联 SVG 实现，约 2.4s 后自动淡出，并以 visibility: hidden
  结束（隐藏元素不再接收鼠标事件），绝不阻塞主流程与按钮点击；
- 单击画面即可跳过（tabindex 获得焦点后立即淡出）；
- 系统开启“减弱动态效果”（prefers-reduced-motion）时直接跳过。
"""

from __future__ import annotations

import streamlit as st

from ui.components.icons import logo_svg

SESSION_FLAG = "intro_shown"


def _splash_markup(brand: str, tagline: str) -> str:
    return (
        '<div class="sr-splash" tabindex="0" role="presentation" aria-hidden="true">'
        '<div class="sr-splash-inner">'
        f'{logo_svg(size=64, class_name="sr-splash-logo", stroke_width=1.2)}'
        f'<div class="sr-splash-word">{brand}</div>'
        f'<div class="sr-splash-sub">{tagline}</div>'
        '</div>'
        '<div class="sr-splash-skip">CLICK ANYWHERE TO SKIP</div>'
        '<div class="sr-splash-progress"></div>'
        '</div>'
    )


def render_splash_once(brand: str = "SmartRoad AI", tagline: str = "PAVEMENT INTELLIGENCE") -> None:
    """首次进入会话时渲染启动动画覆盖层；之后的每次重运行均不再输出。"""
    if st.session_state.get(SESSION_FLAG):
        return
    st.session_state[SESSION_FLAG] = True
    st.markdown(_splash_markup(brand, tagline), unsafe_allow_html=True)
