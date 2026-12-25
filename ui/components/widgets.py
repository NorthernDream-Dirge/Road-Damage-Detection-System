"""ui.components.widgets: Manus 风格可复用 HTML 组件（零 Emoji，图标全部来自 icons.py）。"""

from __future__ import annotations

import html
from typing import Iterable, List, Optional, Sequence, Tuple

import streamlit as st

from core.detector import DetectionItem
from ui.components.icons import icon

# YOLO 推理步骤流：加载权重 → 图像预处理 → 模型推理 → 严重度分级 → 写入档案
INFERENCE_STEPS: Tuple[str, ...] = (
    "加载权重",
    "图像预处理",
    "模型推理",
    "严重度分级",
    "写入档案",
)

_SEVERITY_CLASS = {
    "轻微": "sr-badge-mild",
    "中度": "sr-badge-moderate",
    "严重": "sr-badge-severe",
}


def _md(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def render_hero(title: str, subtitle: str, eyebrow: str = "SMARTROAD AI", icon_name: str = "logo") -> None:
    """页面主标题：等宽眉题 + 衬线大标题 + 次级说明。"""
    _md(
        '<div class="sr-hero">'
        f'<div class="sr-eyebrow">{icon(icon_name, size=14)}<span>{eyebrow}</span></div>'
        f'<div class="sr-hero-title">{title}</div>'
        f'<div class="sr-hero-sub">{subtitle}</div>'
        '</div>'
    )


def render_section_title(text: str, icon_name: str = "dot", note: str = "") -> None:
    """章节标题：18px 线性图标 + 文字，可选右侧等宽注记。"""
    note_html = f'<span class="sr-section-note">{note}</span>' if note else ""
    _md(f'<div class="sr-section">{icon(icon_name, size=18)}<span>{text}</span>{note_html}</div>')


def render_spacer(height: int = 22) -> None:
    _md(f'<div style="height:{int(height)}px;"></div>')


def render_kpi_card(
    label: str,
    value: str,
    unit: str = "",
    foot: str = "",
    icon_name: str = "dashboard",
    delay_idx: int = 1,
) -> None:
    """KPI 指标卡：白底发丝边框，数值等宽数字。"""
    delay_cls = f"sr-kpi-delay-{min(max(delay_idx, 1), 4)}"
    unit_html = f'<span class="sr-kpi-unit">{unit}</span>' if unit else ""
    foot_html = f'<div class="sr-kpi-foot">{foot}</div>' if foot else ""
    _md(
        f'<div class="sr-kpi {delay_cls}">'
        '<div class="sr-kpi-head">'
        f'<span class="sr-kpi-label">{label}</span>'
        f'<span class="sr-kpi-icon">{icon(icon_name, size=16)}</span>'
        '</div>'
        f'<div class="sr-kpi-value">{value}{unit_html}</div>'
        f'{foot_html}'
        '</div>'
    )


def severity_badge_html(level: str) -> str:
    """严重度徽章（低饱和底色 + 细边框）。"""
    cls = _SEVERITY_CLASS.get(level, "sr-badge-none")
    return f'<span class="sr-badge {cls}">{level}</span>'


def chip_html(text: str, icon_name: Optional[str] = None) -> str:
    """等宽元数据片。"""
    ico = icon(icon_name, size=13) if icon_name else ""
    return f'<span class="sr-chip">{ico}{text}</span>'


def render_chips(items: Iterable[Tuple[Optional[str], str]]) -> None:
    _md('<div class="sr-chips">' + "".join(chip_html(t, i) for i, t in items) + "</div>")


def render_empty_state(icon_name: str, title: str, body: str = "") -> None:
    body_html = f'<div class="sr-empty-body">{body}</div>' if body else ""
    _md(
        '<div class="sr-empty">'
        f'<div class="sr-empty-icon">{icon(icon_name, size=28, stroke_width=1.3)}</div>'
        f'<div class="sr-empty-title">{title}</div>'
        f'{body_html}'
        '</div>'
    )


def render_step_flow(
    placeholder,
    active: int,
    title: str = "正在执行巡检分析",
    meta: str = "",
    steps: Sequence[str] = INFERENCE_STEPS,
) -> None:
    """Manus 风格推理步骤流状态条。

    Args:
        placeholder: st.empty() 占位符。
        active: 当前进行中的步骤序号（0 起）；>= len(steps) 表示全部完成。
        title: 左上角状态标题。
        meta: 右上角等宽元数据（文件名、耗时等）。
    """
    total = len(steps)
    done_all = active >= total
    parts: List[str] = []
    for idx, name in enumerate(steps):
        if idx < active:
            state, mark = "is-done", icon("check", size=11, stroke_width=2.2)
        elif idx == active:
            state, mark = "is-active", '<span class="sr-step-pulse"></span>'
        else:
            state, mark = "", f"{idx + 1}"
        parts.append(
            f'<div class="sr-step {state}"><span class="sr-step-mark">{mark}</span><span>{name}</span></div>'
        )
    progress = 100.0 if done_all else (active + 0.5) / total * 100.0
    head_icon = icon("check_circle" if done_all else "scan", size=16)
    placeholder.markdown(
        '<div class="sr-steps">'
        '<div class="sr-steps-head">'
        f'<div class="sr-steps-title">{head_icon}<span>{title}</span></div>'
        f'<div class="sr-steps-meta">{html.escape(meta)}</div>'
        '</div>'
        f'<div class="sr-steps-track">{"".join(parts)}</div>'
        f'<div class="sr-steps-bar"><span style="width:{progress:.1f}%;"></span></div>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_severe_alert(severe_items: List[DetectionItem], road_name: str, stake_no: str) -> None:
    """检出【严重】病害时的高危养护告警卡片（极简三角警示 + 呼吸状态点）。"""
    unique_labels = "、".join(sorted({d.label for d in severe_items}))
    _md(
        '<div class="sr-alert">'
        f'<div class="sr-alert-icon">{icon("alert", size=20)}</div>'
        '<div>'
        '<div class="sr-alert-title"><span class="sr-dot is-off is-live"></span>'
        f'高危养护告警：检出 {len(severe_items)} 处严重级别路面病害</div>'
        '<div class="sr-alert-body">'
        f'巡检路段 <strong>{html.escape(road_name)}</strong>（桩号 <strong>{html.escape(stake_no)}</strong>）'
        f'发现高风险病害：<strong>{unique_labels}</strong>。'
        '存在行车安全隐患，建议立即设置临时警示围挡并调度养护班组优先处置。'
        '</div>'
        '</div>'
        '</div>'
    )


def render_detection_cards(detections: List[DetectionItem]) -> None:
    """逐条展示病害类别、置信度、面积占比与严重度徽章。"""
    if not detections:
        _md(f'<div class="sr-ok">{icon("check_circle", size=16)}当前画面未检出明显路面病害，路面状态良好。</div>')
        return

    rows = []
    for idx, det in enumerate(detections, start=1):
        delay = min(idx * 0.04, 0.4)
        rows.append(
            f'<div class="sr-row" style="animation-delay:{delay:.2f}s;">'
            '<div class="sr-row-main">'
            f'<span class="sr-row-idx">{idx:02d}</span>'
            f'<span class="sr-row-swatch" style="background:{det.color};"></span>'
            '<div>'
            f'<div class="sr-row-title">{det.label}</div>'
            '<div class="sr-row-meta">'
            f'BOX ({det.box[0]}, {det.box[1]}) - ({det.box[2]}, {det.box[3]})'
            f' · 占比 {det.area_ratio_pct:.2f}% · 风险分 {det.severity_score:.2f}'
            '</div>'
            '</div>'
            '</div>'
            '<div class="sr-row-side">'
            f'{chip_html(f"CONF {det.confidence * 100:.1f}%")}'
            f'{severity_badge_html(det.severity)}'
            '</div>'
            '</div>'
        )
    _md("".join(rows))
