"""ui.pages: 四个核心业务页面。"""

from ui.pages.history import render_history_page
from ui.pages.inspection import MODEL_SELECTOR_KEY, render_inspection_page
from ui.pages.model_info import render_model_info_page
from ui.pages.overview import render_overview_page

__all__ = [
    "MODEL_SELECTOR_KEY",
    "render_history_page",
    "render_inspection_page",
    "render_model_info_page",
    "render_overview_page",
]
