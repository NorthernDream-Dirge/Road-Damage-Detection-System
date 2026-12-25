"""core.detector: YOLOv8 路面病害检测器封装。

支持：
- 本地权重加载与按需自动下载（保留原始 YOLOv8_Small_RDD.pt 加载逻辑）
- 可配置置信度阈值 (conf) 与 IoU 阈值 (iou)
- 单帧/单图推理耗时统计 (ms)
- 统一的中文名称 + 英文编号标签输出与可视化绘制
"""

from __future__ import annotations

import logging
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from ultralytics import YOLO

from configs.settings import (
    CLASS_INFO,
    INFERENCE_CONFIG,
    MODEL_EXPECTED_SIZE,
    MODEL_LOCAL_PATH,
    MODEL_URL,
)

logger = logging.getLogger(__name__)


def download_model_weights(
    url: str = MODEL_URL,
    download_to: Path = MODEL_LOCAL_PATH,
    expected_size: Optional[int] = MODEL_EXPECTED_SIZE,
) -> Path:
    """若本地权重不存在或大小不匹配，则从远程地址下载。"""
    download_to = Path(download_to)
    if download_to.exists():
        if expected_size is None or download_to.stat().st_size == expected_size:
            return download_to

    download_to.parent.mkdir(parents=True, exist_ok=True)
    logger.info("Downloading model weights from %s to %s", url, download_to)
    with open(download_to, "wb") as output_file:
        with urllib.request.urlopen(url) as response:
            while True:
                chunk = response.read(8192)
                if not chunk:
                    break
                output_file.write(chunk)
    return download_to


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


@dataclass
class DetectionItem:
    """单条病害检测结果。"""

    class_id: int
    code: str
    label: str  # 统一展示：中文名称 (英文编号)
    zh_name: str
    en_name: str
    confidence: float
    box: Tuple[int, int, int, int]  # 原图坐标 (x1, y1, x2, y2)
    area_ratio_pct: float  # 检测框占画面面积百分比 (%)
    severity: str = "轻微"
    severity_score: float = 0.0
    color: str = "#4285F4"


@dataclass
class InferenceResult:
    """单次推理汇总结果。"""

    detections: List[DetectionItem] = field(default_factory=list)
    annotated_image: Optional[np.ndarray] = None  # RGB numpy array (与原图同尺寸)
    inference_time_ms: float = 0.0
    image_width: int = 0
    image_height: int = 0


class RoadDamageDetector:
    """YOLOv8 路面病害检测器。"""

    def __init__(
        self,
        model_path: Path | str = MODEL_LOCAL_PATH,
        imgsz: int = int(INFERENCE_CONFIG.get("imgsz", 640)),
        auto_download: bool = True,
    ) -> None:
        self.model_path = Path(model_path)
        self.imgsz = imgsz
        if auto_download and not self.model_path.exists():
            download_model_weights(MODEL_URL, self.model_path, MODEL_EXPECTED_SIZE)
        if not self.model_path.exists():
            raise FileNotFoundError(f"未找到模型权重文件: {self.model_path}")
        self.model = YOLO(str(self.model_path))

    @staticmethod
    def get_class_meta(class_id: int) -> Dict[str, str]:
        info = CLASS_INFO.get(int(class_id))
        if info:
            return {
                "code": info["code"],
                "zh_name": info["zh_name"],
                "en_name": info["en_name"],
                "display_name": info["display_name"],
                "color": info.get("color", "#4285F4"),
            }
        return {
            "code": f"C{class_id}",
            "zh_name": f"未知病害{class_id}",
            "en_name": f"Class {class_id}",
            "display_name": f"未知病害{class_id} (C{class_id})",
            "color": "#5F6368",
        }

    def predict(
        self,
        image_rgb: np.ndarray,
        conf: float = float(INFERENCE_CONFIG.get("default_conf", 0.45)),
        iou: float = float(INFERENCE_CONFIG.get("default_iou", 0.45)),
    ) -> InferenceResult:
        """对 RGB 图像执行检测，返回原图坐标检测框、可视化结果图及推理耗时(ms)。"""
        if image_rgb.ndim == 2:
            image_rgb = cv2.cvtColor(image_rgb, cv2.COLOR_GRAY2RGB)
        elif image_rgb.shape[2] == 4:
            image_rgb = cv2.cvtColor(image_rgb, cv2.COLOR_RGBA2RGB)

        h_ori, w_ori = image_rgb.shape[:2]
        image_resized = cv2.resize(
            image_rgb, (self.imgsz, self.imgsz), interpolation=cv2.INTER_AREA
        )

        scale_x = w_ori / float(self.imgsz)
        scale_y = h_ori / float(self.imgsz)
        total_area = max(float(w_ori * h_ori), 1.0)

        t_start = time.perf_counter()
        results = self.model.predict(
            image_resized,
            conf=conf,
            iou=iou,
            imgsz=self.imgsz,
            verbose=False,
        )
        inference_time_ms = (time.perf_counter() - t_start) * 1000.0

        detections: List[DetectionItem] = []
        for result in results:
            boxes = result.boxes
            if boxes is None or len(boxes) == 0:
                continue
            boxes_np = boxes.cpu().numpy()
            for box in boxes_np:
                cls_id = int(box.cls[0])
                score = float(box.conf[0])
                rx1, ry1, rx2, ry2 = box.xyxy[0]
                x1 = int(max(0, min(w_ori - 1, round(rx1 * scale_x))))
                y1 = int(max(0, min(h_ori - 1, round(ry1 * scale_y))))
                x2 = int(max(0, min(w_ori, round(rx2 * scale_x))))
                y2 = int(max(0, min(h_ori, round(ry2 * scale_y))))

                box_area = max(0, x2 - x1) * max(0, y2 - y1)
                area_ratio_pct = round((box_area / total_area) * 100.0, 2)
                meta = self.get_class_meta(cls_id)

                detections.append(
                    DetectionItem(
                        class_id=cls_id,
                        code=meta["code"],
                        label=meta["display_name"],
                        zh_name=meta["zh_name"],
                        en_name=meta["en_name"],
                        confidence=round(score, 4),
                        box=(x1, y1, x2, y2),
                        area_ratio_pct=area_ratio_pct,
                        color=meta["color"],
                    )
                )

        annotated = self._draw_detections(image_rgb, detections)
        return InferenceResult(
            detections=detections,
            annotated_image=annotated,
            inference_time_ms=round(inference_time_ms, 1),
            image_width=w_ori,
            image_height=h_ori,
        )

    @staticmethod
    def _draw_detections(
        image_rgb: np.ndarray, detections: List[DetectionItem]
    ) -> np.ndarray:
        """在原图上绘制现代风格检测框与英文编号+置信度标签（避免 OpenCV 中文乱码）。"""
        canvas = image_rgb.copy()
        h, w = canvas.shape[:2]
        thickness = max(2, int(round(min(h, w) / 280)))
        font_scale = max(0.5, min(h, w) / 900.0)
        font_thickness = max(1, thickness - 1)

        for det in detections:
            x1, y1, x2, y2 = det.box
            color_rgb = _hex_to_rgb(det.color)

            # 框体
            cv2.rectangle(canvas, (x1, y1), (x2, y2), color_rgb, thickness)

            # 标签文字（使用编号 + 英文简称保证 cv2 字体清晰无方块）
            short_en = det.en_name.split()[0]
            text = f"{det.code} {short_en} {det.confidence * 100:.0f}%"
            (tw, th), baseline = cv2.getTextSize(
                text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_thickness
            )
            pad_x, pad_y = 6, 4
            label_y1 = max(0, y1 - th - baseline - pad_y * 2)
            label_y2 = label_y1 + th + baseline + pad_y * 2
            label_x2 = min(w, x1 + tw + pad_x * 2)

            cv2.rectangle(canvas, (x1, label_y1), (label_x2, label_y2), color_rgb, -1)
            cv2.putText(
                canvas,
                text,
                (x1 + pad_x, label_y2 - baseline - pad_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                (255, 255, 255),
                font_thickness,
                cv2.LINE_AA,
            )

        return canvas
