"""SmartRoad AI - 智慧交通路面缺陷智能巡检与分析平台主入口。

启动命令：
    streamlit run app.py
"""

import streamlit as st

from configs.settings import (
    APP_NAME,
    APP_SUBTITLE,
    APP_VERSION,
    MODEL_LOCAL_PATH,
    ensure_output_dirs,
)
from ui.components import render_sidebar, render_splash_once
from ui.pages import (
    render_history_page,
    render_inspection_page,
    render_model_info_page,
    render_overview_page,
)
from ui.styles import inject_theme


def _detect_device() -> str:
    """检测当前运行设备（CUDA / CPU）。"""
    try:
        import torch

        return "CUDA" if torch.cuda.is_available() else "CPU"
    except Exception:
        return "CPU"


st.set_page_config(
    page_title=f"{APP_NAME} · {APP_SUBTITLE}",
    page_icon="resource/favicon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

ensure_output_dirs()
inject_theme()
render_splash_once()

NAV_OPTIONS = [
    "系统总览",
    "图像/视频巡检",
    "历史记录与导出",
    "模型与参数说明",
]

with st.sidebar:
    selected_page = render_sidebar(
        nav_options=NAV_OPTIONS,
        app_name=APP_NAME,
        version=APP_VERSION,
        weights_name=MODEL_LOCAL_PATH.name,
        weights_ready=MODEL_LOCAL_PATH.exists(),
        device=_detect_device(),
    )

if selected_page == NAV_OPTIONS[0]:
    render_overview_page()
elif selected_page == NAV_OPTIONS[1]:
    render_inspection_page()
elif selected_page == NAV_OPTIONS[2]:
    render_history_page()
elif selected_page == NAV_OPTIONS[3]:
    render_model_info_page()
