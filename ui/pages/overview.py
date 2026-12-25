"""ui.pages.overview: 【系统总览】页面。"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from configs.settings import CLASS_COLOR_MAP, CLASS_DISPLAY_NAMES
from services.analytics import compute_overview_metrics
from services.storage import load_history
from ui.components import (
    chip_html,
    render_empty_state,
    render_hero,
    render_kpi_card,
    render_section_title,
    render_spacer,
    severity_badge_html,
)

try:
    import plotly.express as px  # type: ignore

    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

import altair as alt

INK = "#141413"
INK_SECONDARY = "#575652"
INK_MUTED = "#8A8882"
HAIRLINE = "rgba(20,20,19,0.08)"
FONT_FAMILY = "Inter, PingFang SC, Microsoft YaHei, sans-serif"
SEVERITY_CHART_COLORS = {"轻微": "#5E8B6E", "中度": "#C09245", "严重": "#A23B3B"}


def _minimal_layout(fig, height: int = 300) -> None:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=18, b=10),
        height=height,
        font=dict(family=FONT_FAMILY, size=12, color=INK_SECONDARY),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=HAIRLINE, font=dict(color=INK, family=FONT_FAMILY)),
    )


def _render_type_chart(type_df: pd.DataFrame) -> None:
    """病害类型分布柱状图（优先 Plotly，缺省回退至同风格 Altair）。"""
    palette = [CLASS_COLOR_MAP.get(name, INK) for name in CLASS_DISPLAY_NAMES]
    if HAS_PLOTLY:
        fig = px.bar(
            type_df,
            x="病害类型",
            y="检出数量",
            color="病害类型",
            color_discrete_map=CLASS_COLOR_MAP,
            text="检出数量",
        )
        fig.update_traces(
            textposition="outside",
            textfont=dict(color=INK, size=12),
            marker_line_width=0,
            width=0.42,
            cliponaxis=False,
            hovertemplate="%{x}<br>检出数量：%{y} 处<extra></extra>",
        )
        _minimal_layout(fig)
        fig.update_layout(
            showlegend=False,
            bargap=0.5,
            xaxis=dict(title="", showgrid=False, linecolor=HAIRLINE, tickfont=dict(color=INK_SECONDARY)),
            yaxis=dict(title="", showgrid=True, gridcolor=HAIRLINE, zeroline=False, tickfont=dict(color=INK_MUTED)),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        chart = (
            alt.Chart(type_df)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, size=36)
            .encode(
                x=alt.X("病害类型:N", sort=CLASS_DISPLAY_NAMES, title=None,
                        axis=alt.Axis(labelAngle=0, labelColor=INK_SECONDARY)),
                y=alt.Y("检出数量:Q", title=None, axis=alt.Axis(gridColor=HAIRLINE, labelColor=INK_MUTED)),
                color=alt.Color("病害类型:N", scale=alt.Scale(domain=CLASS_DISPLAY_NAMES, range=palette), legend=None),
                tooltip=["病害类型:N", "检出数量:Q"],
            )
            .properties(height=300)
            .configure_view(strokeWidth=0, fill="transparent")
            .configure(background="transparent")
        )
        st.altair_chart(chart, use_container_width=True)


def _render_severity_chart(severity_df: pd.DataFrame) -> None:
    """严重度占比环形图。"""
    total = int(severity_df["数量"].sum())
    if total == 0:
        render_empty_state(
            "donut",
            "暂无病害分级数据",
            "前往【图像/视频巡检】上传样本即可自动生成分析图表。",
        )
        return

    if HAS_PLOTLY:
        fig = px.pie(
            severity_df,
            names="严重度等级",
            values="数量",
            hole=0.68,
            color="严重度等级",
            color_discrete_map=SEVERITY_CHART_COLORS,
        )
        fig.update_traces(
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            marker=dict(line=dict(color="#FFFFFF", width=2)),
            sort=False,
            hovertemplate="%{label}：%{value} 处 (%{percent})<extra></extra>",
        )
        _minimal_layout(fig)
        fig.update_layout(
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5,
                        font=dict(color=INK_SECONDARY)),
            annotations=[dict(text=f"<b>{total}</b><br><span style='font-size:11px;color:{INK_MUTED}'>处病害</span>",
                              x=0.5, y=0.5, showarrow=False, font=dict(size=22, color=INK, family=FONT_FAMILY))],
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        chart = (
            alt.Chart(severity_df)
            .mark_arc(innerRadius=72, outerRadius=110, padAngle=0.02)
            .encode(
                theta=alt.Theta("数量:Q"),
                color=alt.Color(
                    "严重度等级:N",
                    scale=alt.Scale(domain=list(SEVERITY_CHART_COLORS), range=list(SEVERITY_CHART_COLORS.values())),
                    legend=alt.Legend(orient="bottom", title=None),
                ),
                tooltip=["严重度等级:N", "数量:Q"],
            )
            .properties(height=300)
            .configure_view(strokeWidth=0, fill="transparent")
            .configure(background="transparent")
        )
        st.altair_chart(chart, use_container_width=True)


def render_overview_page() -> None:
    """渲染系统总览页面。"""
    render_hero(
        title="路面健康，一目了然",
        subtitle="基于 YOLOv8 深度视觉的智慧交通路面缺陷智能巡检与分析平台，持续汇总每一次巡检的检出结果、严重度分级与推理性能。",
        eyebrow="OVERVIEW · 系统总览",
        icon_name="dashboard",
    )

    records = load_history()
    metrics = compute_overview_metrics(records)

    col1, col2, col3, col4 = st.columns(4, gap="medium")
    with col1:
        render_kpi_card("累计巡检次数", f"{metrics['total_inspections']}", "次",
                        "涵盖图像与视频智能巡检", icon_name="road", delay_idx=1)
    with col2:
        render_kpi_card("累计检出病害", f"{metrics['total_damages']}", "处",
                        "自动归类为 4 大核心病害", icon_name="search", delay_idx=2)
    with col3:
        render_kpi_card("高危病害占比", f"{metrics['severe_ratio']:.1f}", "%",
                        f"其中严重等级共 {metrics['severe_count']} 处", icon_name="alert", delay_idx=3)
    with col4:
        render_kpi_card("平均推理耗时", f"{metrics['avg_latency_ms']:.1f}", "ms",
                        "YOLOv8s 单图 / 单帧端到端耗时", icon_name="gauge", delay_idx=4)

    render_spacer(26)

    c_left, c_right = st.columns([1.35, 1], gap="medium")
    with c_left:
        render_section_title("病害类型分布", "chart", note="BY CLASS")
        _render_type_chart(metrics["type_df"])
    with c_right:
        render_section_title("严重度等级占比", "donut", note="BY SEVERITY")
        _render_severity_chart(metrics["severity_df"])

    render_spacer(18)
    render_section_title("最近巡检动态", "archive", note=f"LATEST {min(len(records), 5)}")
    if not records:
        render_empty_state(
            "scan",
            "开启首次智慧巡检",
            "在左侧切换至【图像/视频巡检】，上传道路图片或视频即可自动完成病害识别、分级评估与入库分析。",
        )
        return

    rows = []
    for idx, r in enumerate(records[:5], start=1):
        meta = " · ".join(
            str(x) for x in (r.get("timestamp", ""), r.get("source_type", "图像"),
                             r.get("weather", ""), r.get("filename", "")) if x
        )
        damages_chip = chip_html("检出 {} 处".format(r.get("total_damages", 0)))
        latency_chip = chip_html("{} ms".format(r.get("inference_time_ms", 0)), "clock")
        road = html.escape(str(r.get("road_name", "-")))
        stake = html.escape(str(r.get("stake_no", "-")))
        rows.append(
            f'<div class="sr-row" style="animation-delay:{idx * 0.04:.2f}s;">'
            '<div class="sr-row-main">'
            f'<span class="sr-row-idx">{idx:02d}</span>'
            '<div>'
            f'<div class="sr-row-title">{road} · {stake}</div>'
            f'<div class="sr-row-meta">{html.escape(meta)}</div>'
            '</div>'
            '</div>'
            '<div class="sr-row-side">'
            f'{damages_chip}{latency_chip}'
            f'{severity_badge_html(r.get("overall_severity", "无病害"))}'
            '</div>'
            '</div>'
        )
    st.markdown("".join(rows), unsafe_allow_html=True)
