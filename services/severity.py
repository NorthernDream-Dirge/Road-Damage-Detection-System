"""services.severity: 可配置的路面病害严重度分级规则。"""

from __future__ import annotations

from typing import Dict, List, Tuple

from configs.settings import CLASS_INFO, SEVERITY_CONFIG
from core.detector import DetectionItem

SEVERITY_RANK = {
    "无病害": 0,
    "轻微": 1,
    "中度": 2,
    "严重": 3,
}


def get_class_weight(class_id: int) -> float:
    """获取病害类别的严重度风险权重（如 D40 坑槽高于 D00 裂缝）。"""
    info = CLASS_INFO.get(int(class_id))
    if info:
        return float(info.get("weight", 1.0))
    return 1.0


def evaluate_severity(class_id: int, area_ratio_pct: float) -> Tuple[str, float]:
    """根据病害类型权重与检测框面积占比计算严重度等级与综合评分。

    公式：score = area_ratio_pct * class_weight
    阈值由 configs/app_config.yaml 中 severity.levels 控制。
    """
    weight = get_class_weight(class_id)
    score = round(max(0.0, float(area_ratio_pct)) * weight, 2)

    levels = SEVERITY_CONFIG["levels"]
    mild_max = float(levels["mild"]["max_score"])
    moderate_max = float(levels["moderate"]["max_score"])

    if score < mild_max:
        return levels["mild"]["label"], score
    if score < moderate_max:
        return levels["moderate"]["label"], score
    return levels["severe"]["label"], score


def annotate_detections_severity(detections: List[DetectionItem]) -> List[DetectionItem]:
    """批量为检测结果填充 severity 与 severity_score。"""
    for det in detections:
        level, score = evaluate_severity(det.class_id, det.area_ratio_pct)
        det.severity = level
        det.severity_score = score
    return detections


def summarize_overall_severity(detections: List[DetectionItem]) -> str:
    """取一批检测结果中的最高严重度作为整条巡检记录的综合等级。"""
    if not detections:
        return SEVERITY_CONFIG.get("none_label", "无病害")
    return max(
        (det.severity for det in detections),
        key=lambda lvl: SEVERITY_RANK.get(lvl, 0),
    )


def has_severe_damage(detections: List[DetectionItem]) -> bool:
    """是否存在严重级别病害。"""
    severe_label = SEVERITY_CONFIG["levels"]["severe"]["label"]
    return any(det.severity == severe_label for det in detections)


def get_severity_style(level: str) -> Dict[str, str]:
    """返回严重度对应的柔和胶囊徽章配色与养护建议。"""
    levels = SEVERITY_CONFIG["levels"]
    for key in ("mild", "moderate", "severe"):
        cfg = levels[key]
        if cfg["label"] == level:
            return {
                "label": cfg["label"],
                "bg_color": cfg["bg_color"],
                "text_color": cfg["text_color"],
                "border_color": cfg.get("border_color", "rgba(0,0,0,0.06)"),
                "advice": cfg.get("advice", ""),
            }
    return {
        "label": SEVERITY_CONFIG.get("none_label", "无病害"),
        "bg_color": SEVERITY_CONFIG.get("none_bg_color", "#F1F3F4"),
        "text_color": SEVERITY_CONFIG.get("none_text_color", "#5F6368"),
        "border_color": "rgba(0,0,0,0.06)",
        "advice": "路面状态良好，未检出明显病害。",
    }
