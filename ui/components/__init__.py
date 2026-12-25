"""ui.components: 可复用 UI 组件与图标系统。"""

from ui.components.icons import ICON_PATHS, icon, icon_data_uri, logo_svg
from ui.components.sidebar import render_sidebar
from ui.components.splash import render_splash_once
from ui.components.widgets import (
    INFERENCE_STEPS,
    chip_html,
    render_chips,
    render_detection_cards,
    render_empty_state,
    render_hero,
    render_kpi_card,
    render_section_title,
    render_severe_alert,
    render_spacer,
    render_step_flow,
    severity_badge_html,
)

__all__ = [
    "ICON_PATHS",
    "INFERENCE_STEPS",
    "chip_html",
    "icon",
    "icon_data_uri",
    "logo_svg",
    "render_chips",
    "render_detection_cards",
    "render_empty_state",
    "render_hero",
    "render_kpi_card",
    "render_section_title",
    "render_severe_alert",
    "render_sidebar",
    "render_spacer",
    "render_splash_once",
    "render_step_flow",
    "severity_badge_html",
]
