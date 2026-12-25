"""services.storage: 巡检历史记录持久化（JSON）与结果图/CSV 报表导出。"""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from PIL import Image
import numpy as np

from configs.settings import (
    HISTORY_JSON_PATH,
    OUTPUTS_IMAGES_DIR,
    OUTPUTS_REPORTS_DIR,
    ensure_output_dirs,
)
from core.detector import DetectionItem
from services.severity import summarize_overall_severity


def _read_history_raw() -> List[Dict[str, Any]]:
    ensure_output_dirs()
    if not HISTORY_JSON_PATH.exists():
        return []
    try:
        with open(HISTORY_JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def _write_history_raw(records: List[Dict[str, Any]]) -> None:
    ensure_output_dirs()
    with open(HISTORY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def load_history() -> List[Dict[str, Any]]:
    """读取全部历史巡检记录（按时间倒序）。"""
    records = _read_history_raw()
    records.sort(key=lambda r: r.get("timestamp", ""), reverse=True)
    return records


def save_annotated_image(image_rgb: np.ndarray, prefix: str = "inspection") -> str:
    """将检测结果图保存至 outputs/images/，返回相对路径字符串。"""
    ensure_output_dirs()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{prefix}_{stamp}_{uuid.uuid4().hex[:6]}.png"
    out_path = OUTPUTS_IMAGES_DIR / filename
    Image.fromarray(image_rgb).save(out_path, format="PNG")
    return str(out_path)


def save_inspection_record(
    *,
    source_type: str,
    filename: str,
    road_name: str,
    stake_no: str,
    weather: str,
    conf_threshold: float,
    iou_threshold: float,
    inference_time_ms: float,
    detections: List[DetectionItem],
    result_image_path: str = "",
    frames_processed: int = 1,
    model_name: str = "",
) -> Dict[str, Any]:
    """追加一条巡检记录至 outputs/history.json 并返回该记录。"""
    overall_severity = summarize_overall_severity(detections)
    damage_counts: Dict[str, int] = {}
    severity_counts: Dict[str, int] = {"轻微": 0, "中度": 0, "严重": 0}
    det_payload: List[Dict[str, Any]] = []

    for det in detections:
        damage_counts[det.label] = damage_counts.get(det.label, 0) + 1
        if det.severity in severity_counts:
            severity_counts[det.severity] += 1
        det_payload.append(
            {
                "class_id": det.class_id,
                "code": det.code,
                "label": det.label,
                "confidence": round(det.confidence, 4),
                "area_ratio_pct": det.area_ratio_pct,
                "severity": det.severity,
                "severity_score": det.severity_score,
                "box": list(det.box),
            }
        )

    record: Dict[str, Any] = {
        "id": uuid.uuid4().hex[:10].upper(),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_type": source_type,  # 图像 / 视频
        "model_name": model_name or "默认模型",
        "filename": filename,
        "road_name": road_name.strip() or "未命名路段",
        "stake_no": stake_no.strip() or "-",
        "weather": weather,
        "conf_threshold": round(float(conf_threshold), 2),
        "iou_threshold": round(float(iou_threshold), 2),
        "inference_time_ms": round(float(inference_time_ms), 1),
        "frames_processed": int(frames_processed),
        "total_damages": len(detections),
        "overall_severity": overall_severity,
        "damage_counts": damage_counts,
        "severity_counts": severity_counts,
        "result_image_path": result_image_path,
        "detections": det_payload,
    }

    records = _read_history_raw()
    records.append(record)
    _write_history_raw(records)
    return record


def clear_history() -> None:
    """清空历史记录文件。"""
    _write_history_raw([])


def records_to_dataframe(records: List[Dict[str, Any]]) -> pd.DataFrame:
    """将历史记录列表转换为便于展示与导出 CSV 的中文表头 DataFrame。"""
    rows = []
    for r in records:
        damage_summary = (
            "、".join(f"{k}×{v}" for k, v in r.get("damage_counts", {}).items())
            if r.get("damage_counts")
            else "未检出病害"
        )
        rows.append(
            {
                "记录编号": r.get("id", ""),
                "巡检时间": r.get("timestamp", ""),
                "输入类型": r.get("source_type", "图像"),
                "检测模型": r.get("model_name", "默认模型"),
                "巡检路段": r.get("road_name", ""),
                "桩号": r.get("stake_no", ""),
                "天气状况": r.get("weather", ""),
                "文件名": r.get("filename", ""),
                "病害总数": int(r.get("total_damages", 0)),
                "病害明细": damage_summary,
                "最高严重度": r.get("overall_severity", "无病害"),
                "严重病害数": int(r.get("severity_counts", {}).get("严重", 0)),
                "推理耗时(ms)": float(r.get("inference_time_ms", 0.0)),
                "置信度阈值": float(r.get("conf_threshold", 0.45)),
                "IoU阈值": float(r.get("iou_threshold", 0.45)),
            }
        )
    return pd.DataFrame(rows)


def export_records_to_csv_bytes(
    records: List[Dict[str, Any]], save_copy: bool = True
) -> tuple[bytes, Optional[Path]]:
    """导出带 UTF-8 BOM 的 CSV 字节流（Excel 可直接打开无乱码），并可选保存至 outputs/reports/。"""
    df = records_to_dataframe(records)
    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    saved_path: Optional[Path] = None
    if save_copy:
        ensure_output_dirs()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        saved_path = OUTPUTS_REPORTS_DIR / f"SmartRoad_巡检报告_{stamp}.csv"
        saved_path.write_bytes(csv_bytes)
    return csv_bytes, saved_path


def export_records_to_json_bytes(
    records: List[Dict[str, Any]], save_copy: bool = False
) -> tuple[bytes, Optional[Path]]:
    """导出完整巡检记录为 UTF-8 JSON（含逐条病害明细），并可选保存至 outputs/reports/。"""
    json_bytes = json.dumps(records, ensure_ascii=False, indent=2).encode("utf-8")
    saved_path: Optional[Path] = None
    if save_copy:
        ensure_output_dirs()
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        saved_path = OUTPUTS_REPORTS_DIR / f"SmartRoad_巡检报告_{stamp}.json"
        saved_path.write_bytes(json_bytes)
    return json_bytes, saved_path
