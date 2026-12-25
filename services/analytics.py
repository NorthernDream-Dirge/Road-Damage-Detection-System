"""services.analytics: 系统总览 KPI 与分布统计分析。"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from configs.settings import CLASS_DISPLAY_NAMES


def compute_overview_metrics(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """计算总览页核心 KPI 与图表数据。"""
    total_inspections = len(records)
    total_damages = sum(int(r.get("total_damages", 0)) for r in records)

    severe_count = sum(
        int(r.get("severity_counts", {}).get("严重", 0)) for r in records
    )
    moderate_count = sum(
        int(r.get("severity_counts", {}).get("中度", 0)) for r in records
    )
    mild_count = sum(
        int(r.get("severity_counts", {}).get("轻微", 0)) for r in records
    )

    severe_ratio = (severe_count / total_damages * 100.0) if total_damages > 0 else 0.0

    avg_latency_ms = (
        sum(float(r.get("inference_time_ms", 0.0)) for r in records) / total_inspections
        if total_inspections > 0
        else 0.0
    )

    # 病害类型分布（保证 4 大核心类别顺序一致）
    type_counts: Dict[str, int] = {name: 0 for name in CLASS_DISPLAY_NAMES}
    for r in records:
        for label, count in r.get("damage_counts", {}).items():
            type_counts[label] = type_counts.get(label, 0) + int(count)

    type_df = pd.DataFrame(
        [
            {"病害类型": k, "检出数量": v}
            for k, v in type_counts.items()
        ]
    )

    severity_df = pd.DataFrame(
        [
            {"严重度等级": "轻微", "数量": mild_count, "颜色": "#1E8E3E"},
            {"严重度等级": "中度", "数量": moderate_count, "颜色": "#F29900"},
            {"严重度等级": "严重", "数量": severe_count, "颜色": "#D93025"},
        ]
    )

    return {
        "total_inspections": total_inspections,
        "total_damages": total_damages,
        "severe_count": severe_count,
        "severe_ratio": round(severe_ratio, 1),
        "avg_latency_ms": round(avg_latency_ms, 1),
        "type_df": type_df,
        "severity_df": severity_df,
    }


def filter_history_records(
    records: List[Dict[str, Any]],
    road_keyword: str = "",
    selected_damage_types: List[str] | None = None,
    selected_severities: List[str] | None = None,
) -> List[Dict[str, Any]]:
    """按路段关键字、病害类型、最高严重度筛选历史记录。"""
    keyword = road_keyword.strip().lower()
    damage_filter = set(selected_damage_types or [])
    severity_filter = set(selected_severities or [])

    result: List[Dict[str, Any]] = []
    for r in records:
        if keyword:
            haystack = f"{r.get('road_name', '')} {r.get('stake_no', '')} {r.get('filename', '')}".lower()
            if keyword not in haystack:
                continue

        if damage_filter:
            rec_types = set(r.get("damage_counts", {}).keys())
            if not (rec_types & damage_filter):
                continue

        if severity_filter:
            if r.get("overall_severity", "无病害") not in severity_filter:
                continue

        result.append(r)

    return result
