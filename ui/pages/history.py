"""ui.pages.history: 【历史记录与导出】页面。"""

from __future__ import annotations

import streamlit as st

from configs.settings import CLASS_DISPLAY_NAMES
from services.analytics import filter_history_records
from services.storage import (
    clear_history,
    export_records_to_csv_bytes,
    export_records_to_json_bytes,
    load_history,
    records_to_dataframe,
)
from ui.components import render_empty_state, render_hero, render_section_title, render_spacer


def render_history_page() -> None:
    """渲染历史记录与导出页面。"""
    render_hero(
        title="历史记录与报告导出",
        subtitle="统一检索历次巡检台账，支持按路段、病害类型与严重度组合筛选，一键导出 CSV（Excel 直接打开无乱码）或完整 JSON 档案。",
        eyebrow="ARCHIVE · 巡检数据中心",
        icon_name="archive",
    )

    records = load_history()

    render_section_title("巡检台账筛选", "search", note="FILTERS")
    f1, f2, f3 = st.columns([1.3, 1.2, 1.0], gap="medium")
    with f1:
        keyword = st.text_input("检索路段 / 桩号 / 文件名", placeholder="例如：G104、K128")
    with f2:
        selected_types = st.multiselect(
            "按病害类型筛选",
            options=CLASS_DISPLAY_NAMES,
            default=[],
            placeholder="全部类型",
        )
    with f3:
        selected_sev = st.multiselect(
            "按最高严重度筛选",
            options=["轻微", "中度", "严重", "无病害"],
            default=[],
            placeholder="全部等级",
        )
    filtered = filter_history_records(
        records,
        road_keyword=keyword,
        selected_damage_types=selected_types,
        selected_severities=selected_sev,
    )

    a1, a2, a3, a4 = st.columns([1.5, 1.0, 1.0, 0.7], gap="medium")
    with a1:
        st.markdown(
            f'<div class="sr-muted-line">共匹配 <strong>{len(filtered)}</strong> 条巡检记录'
            f'（总计 <strong>{len(records)}</strong> 条）</div>',
            unsafe_allow_html=True,
        )
    with a2:
        if filtered:
            csv_bytes, _ = export_records_to_csv_bytes(filtered, save_copy=False)
            st.download_button(
                label="导出 CSV 报告",
                data=csv_bytes,
                file_name="SmartRoad_巡检报告.csv",
                mime="text/csv",
                type="primary",
                use_container_width=True,
            )
    with a3:
        if filtered:
            json_bytes, _ = export_records_to_json_bytes(filtered, save_copy=False)
            st.download_button(
                label="导出 JSON 档案",
                data=json_bytes,
                file_name="SmartRoad_巡检档案.json",
                mime="application/json",
                use_container_width=True,
            )
    with a4:
        if records:
            if st.button("清空历史", use_container_width=True):
                clear_history()
                st.rerun()

    render_spacer(10)

    if not filtered:
        render_empty_state(
            "folder",
            "暂无匹配的巡检记录",
            "请调整筛选条件，或前往【图像/视频巡检】执行新的检测任务。",
        )
        return

    df = records_to_dataframe(filtered)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=440,
    )

    render_spacer(10)
    if st.button("归档一份报告快照至 outputs/reports/"):
        _, csv_path = export_records_to_csv_bytes(filtered, save_copy=True)
        _, json_path = export_records_to_json_bytes(filtered, save_copy=True)
        if csv_path and json_path:
            st.success(f"报告已归档：`{csv_path}` 与 `{json_path}`")
