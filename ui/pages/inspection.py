"""ui.pages.inspection: 【图像/视频巡检】页面（图像、视频与可选实时摄像头）。

注意：本页面仅重构展示层，检测、阈值过滤、耗时统计、结果归档等业务逻辑与原实现保持一致。
"""

from __future__ import annotations

import uuid
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import List

import cv2
import numpy as np
import streamlit as st
from PIL import Image

from configs.settings import (
    DEFAULT_MODEL_KEY,
    INFERENCE_CONFIG,
    INSPECTION_META,
    MODEL_OPTIONS,
    OUTPUTS_VIDEOS_DIR,
    ensure_output_dirs,
    resolve_model_name,
    resolve_model_weights,
)
from core.detector import DetectionItem, RoadDamageDetector
from services.severity import annotate_detections_severity, has_severe_damage
from services.storage import save_annotated_image, save_inspection_record
from ui.components import (
    INFERENCE_STEPS,
    render_chips,
    render_detection_cards,
    render_empty_state,
    render_hero,
    render_section_title,
    render_severe_alert,
    render_spacer,
    render_step_flow,
)

MODEL_SELECTOR_KEY = "smartroad_model_selector"


def _get_detector(model_key: str) -> RoadDamageDetector:
    """按模型 key 在 session_state 中缓存检测器实例，避免重复加载权重。"""
    cache_key = f"smartroad_detector_{model_key}"
    if cache_key not in st.session_state:
        st.session_state[cache_key] = RoadDamageDetector(
            model_path=resolve_model_weights(model_key),
            auto_download=False,
        )
    return st.session_state[cache_key]


def _render_model_selector() -> str:
    """渲染检测模型切换下拉框，返回选中的模型 key。"""
    keys = [opt["key"] for opt in MODEL_OPTIONS]
    if not keys:
        return DEFAULT_MODEL_KEY
    default_index = keys.index(DEFAULT_MODEL_KEY) if DEFAULT_MODEL_KEY in keys else 0

    def _label(k: str) -> str:
        for opt in MODEL_OPTIONS:
            if opt.get("key") == k:
                return f"{opt.get('name', k)} · {opt.get('code', '')}"
        return k

    return st.selectbox(
        "检测模型",
        options=keys,
        index=default_index,
        format_func=_label,
        key=MODEL_SELECTOR_KEY,
        help="切换推理权重：中国路面模型（重训）/ 日本·印度路面模型（原始）",
    )


def _render_params_panel(prefix: str) -> dict:
    """巡检元数据与检测参数面板。"""
    render_section_title("巡检元数据与检测参数", "sliders", note="PARAMETERS")

    r1c1, r1c2, r1c3 = st.columns([1.2, 1.0, 0.9], gap="medium")
    with r1c1:
        road_name = st.text_input(
            "巡检路段名称",
            value=INSPECTION_META.get("default_road", "G104 京福线"),
            key=f"{prefix}_road_name",
        )
    with r1c2:
        stake_no = st.text_input(
            "桩号位置",
            value=INSPECTION_META.get("default_stake", "K128+500"),
            key=f"{prefix}_stake_no",
        )
    with r1c3:
        weather = st.selectbox(
            "天气状况",
            options=INSPECTION_META.get("weather_options", ["晴朗", "多云", "阴天", "小雨"]),
            key=f"{prefix}_weather",
        )

    r2c1, r2c2 = st.columns(2, gap="medium")
    with r2c1:
        conf_threshold = st.slider(
            "置信度阈值 (Confidence)",
            min_value=float(INFERENCE_CONFIG.get("min_conf", 0.05)),
            max_value=float(INFERENCE_CONFIG.get("max_conf", 1.0)),
            value=float(INFERENCE_CONFIG.get("default_conf", 0.45)),
            step=float(INFERENCE_CONFIG.get("step", 0.05)),
            key=f"{prefix}_conf",
        )
    with r2c2:
        iou_threshold = st.slider(
            "IoU 阈值 (NMS)",
            min_value=float(INFERENCE_CONFIG.get("min_iou", 0.1)),
            max_value=float(INFERENCE_CONFIG.get("max_iou", 0.95)),
            value=float(INFERENCE_CONFIG.get("default_iou", 0.45)),
            step=float(INFERENCE_CONFIG.get("step", 0.05)),
            key=f"{prefix}_iou",
        )

    return {
        "road_name": road_name,
        "stake_no": stake_no,
        "weather": weather,
        "conf": conf_threshold,
        "iou": iou_threshold,
    }


def _render_image_tab(model_key: str) -> None:
    params = _render_params_panel("img")

    uploaded = st.file_uploader(
        "上传待检道路图片（支持 JPG / PNG / JPEG）",
        type=["png", "jpg", "jpeg"],
        key="img_uploader",
    )

    if uploaded is None:
        render_empty_state(
            "image",
            "拖入或选择一张道路巡检图片",
            "系统将自动执行 YOLOv8 推理、病害严重度分级，并归档保存至 outputs/ 目录。",
        )
        return

    flow = st.empty()
    title = "正在分析路面影像"
    try:
        render_step_flow(flow, 0, title, uploaded.name)
        detector = _get_detector(model_key)

        render_step_flow(flow, 1, title, uploaded.name)
        image = Image.open(uploaded).convert("RGB")
        image_np = np.array(image)

        render_step_flow(flow, 2, title, uploaded.name)
        result = detector.predict(
            image_np,
            conf=params["conf"],
            iou=params["iou"],
        )

        render_step_flow(flow, 3, title, uploaded.name)
        detections = annotate_detections_severity(result.detections)
    except Exception as exc:
        flow.empty()
        st.error(f"推理失败：{exc}")
        return

    render_step_flow(flow, 4, title, uploaded.name)
    # 避免相同图片与参数在每次刷新时重复写入历史
    dedup_key = (
        f"{uploaded.name}_{uploaded.size}_{params['conf']}_{params['iou']}_"
        f"{params['road_name']}_{params['stake_no']}_{params['weather']}_{model_key}"
    )
    if st.session_state.get("last_saved_img_key") != dedup_key:
        saved_img_path = save_annotated_image(result.annotated_image, prefix="img")
        save_inspection_record(
            source_type="图像",
            filename=uploaded.name,
            road_name=params["road_name"],
            stake_no=params["stake_no"],
            weather=params["weather"],
            conf_threshold=params["conf"],
            iou_threshold=params["iou"],
            inference_time_ms=result.inference_time_ms,
            detections=detections,
            result_image_path=saved_img_path,
            frames_processed=1,
            model_name=resolve_model_name(model_key),
        )
        st.session_state["last_saved_img_key"] = dedup_key

    render_step_flow(
        flow,
        len(INFERENCE_STEPS),
        "分析完成，结果已写入巡检档案",
        f"{result.inference_time_ms:.1f} ms · {len(detections)} 处病害",
    )

    severe_items = [d for d in detections if d.severity == "严重"]
    if has_severe_damage(detections):
        render_severe_alert(severe_items, params["road_name"], params["stake_no"])

    render_chips(
        [
            ("clock", f"推理耗时 {result.inference_time_ms:.1f} ms"),
            ("target", f"检出病害 {len(detections)} 处"),
            ("image", f"分辨率 {result.image_width} x {result.image_height}"),
            ("chip", resolve_model_name(model_key)),
        ]
    )

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        render_section_title("原始道路影像", "image", note="SOURCE")
        st.image(image_np, use_column_width=True)
    with col2:
        render_section_title("AI 病害检测结果", "scan", note="PREDICTION")
        st.image(result.annotated_image, use_column_width=True)

        buf = BytesIO()
        Image.fromarray(result.annotated_image).save(buf, format="PNG")
        st.download_button(
            label="下载检测结果图 (PNG)",
            data=buf.getvalue(),
            file_name=f"SmartRoad_{Path(uploaded.name).stem}_pred.png",
            mime="image/png",
            type="primary",
            use_container_width=True,
        )

    render_spacer(18)
    render_section_title("病害识别明细与严重度评估", "list", note=f"{len(detections)} ITEMS")
    render_detection_cards(detections)


def _render_video_tab(model_key: str) -> None:
    params = _render_params_panel("vid")

    video_file = st.file_uploader(
        "上传待检道路视频（支持 MP4，建议不超过 1GB）",
        type=["mp4"],
        key="vid_uploader",
    )

    if video_file is None:
        render_empty_state(
            "video",
            "上传一段道路巡检视频",
            "逐帧执行病害检测，自动生成带标注的结果视频并写入巡检档案。",
        )
        return

    run_btn = st.button("开始 AI 视频逐帧巡检", type="primary", use_container_width=True)
    if not run_btn:
        return

    flow = st.empty()
    title = "正在逐帧分析道路视频"
    render_step_flow(flow, 0, title, video_file.name)
    try:
        detector = _get_detector(model_key)
    except Exception as exc:
        flow.empty()
        st.error(f"模型加载失败：{exc}")
        return

    render_step_flow(flow, 1, title, video_file.name)
    ensure_output_dirs()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    uid = uuid.uuid4().hex[:6]
    input_path = OUTPUTS_VIDEOS_DIR / f"input_{stamp}_{uid}.mp4"
    output_path = OUTPUTS_VIDEOS_DIR / f"pred_{Path(video_file.name).stem}_{stamp}.mp4"
    input_path.write_bytes(video_file.getbuffer())

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        flow.empty()
        st.error("无法打开视频文件，请确认视频编码格式正常。")
        return

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    frame_count = max(int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), 1)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

    video_meta = f"{width}x{height} · {fps:.1f} FPS · {frame_count} 帧"
    render_step_flow(flow, 2, title, f"0 / {frame_count} 帧 · {video_meta}")
    progress_bar = st.progress(0)
    frame_view = st.empty()

    all_detections: List[DetectionItem] = []
    latencies: List[float] = []
    processed = 0
    saved_preview_path = ""

    try:
        while cap.isOpened():
            ret, frame_bgr = cap.read()
            if not ret:
                break
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            res = detector.predict(
                frame_rgb,
                conf=params["conf"],
                iou=params["iou"],
            )
            dets = annotate_detections_severity(res.detections)
            latencies.append(res.inference_time_ms)
            all_detections.extend(dets)

            if processed == 0 and res.annotated_image is not None:
                saved_preview_path = save_annotated_image(
                    res.annotated_image, prefix="vid_preview"
                )

            out_bgr = cv2.cvtColor(res.annotated_image, cv2.COLOR_RGB2BGR)
            writer.write(out_bgr)
            frame_view.image(res.annotated_image, use_column_width=True)

            processed += 1
            progress_bar.progress(min(processed / frame_count, 1.0))
            if processed % 15 == 0:
                render_step_flow(flow, 2, title, f"{processed} / {frame_count} 帧 · {video_meta}")
    finally:
        cap.release()
        writer.release()
        progress_bar.empty()
        try:
            input_path.unlink(missing_ok=True)
        except OSError:
            pass

    render_step_flow(flow, 3, title, f"{processed} 帧 · {len(all_detections)} 个病害框")
    avg_latency = (sum(latencies) / len(latencies)) if latencies else 0.0

    render_step_flow(flow, 4, title, f"{processed} 帧 · {len(all_detections)} 个病害框")
    save_inspection_record(
        source_type="视频",
        filename=video_file.name,
        road_name=params["road_name"],
        stake_no=params["stake_no"],
        weather=params["weather"],
        conf_threshold=params["conf"],
        iou_threshold=params["iou"],
        inference_time_ms=round(avg_latency, 1),
        detections=all_detections,
        result_image_path=saved_preview_path,
        frames_processed=processed,
        model_name=resolve_model_name(model_key),
    )

    render_step_flow(
        flow,
        len(INFERENCE_STEPS),
        "视频巡检完成，结果已写入巡检档案",
        f"{processed} 帧 · 平均 {avg_latency:.1f} ms/帧 · {len(all_detections)} 个病害框",
    )

    severe_items = [d for d in all_detections if d.severity == "严重"]
    if severe_items:
        render_severe_alert(severe_items, params["road_name"], params["stake_no"])

    render_chips(
        [
            ("video", f"处理帧数 {processed}"),
            ("clock", f"平均单帧 {avg_latency:.1f} ms"),
            ("target", f"累计病害框 {len(all_detections)}"),
            ("chip", resolve_model_name(model_key)),
        ]
    )

    with open(output_path, "rb") as f:
        st.download_button(
            label="下载检测结果视频 (MP4)",
            data=f.read(),
            file_name=f"SmartRoad_{Path(video_file.name).stem}_pred.mp4",
            mime="video/mp4",
            type="primary",
            use_container_width=True,
        )


def _render_realtime_tab(model_key: str) -> None:
    render_section_title("WebRTC 实时摄像头巡检", "camera", note="REALTIME")
    st.markdown(
        '<div class="sr-muted-line" style="padding-top:0; margin-bottom:14px;">'
        '通过本地 USB 摄像头或车载视频流实时检测路面病害，适合现场应急巡查场景。'
        '</div>',
        unsafe_allow_html=True,
    )

    try:
        import av
        from streamlit_webrtc import WebRtcMode, webrtc_streamer

        from core.network import get_stun_server
    except ImportError as exc:
        st.warning(f"当前环境未安装实时视频流依赖（{exc}），请使用图像或视频巡检功能。")
        return

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        rt_conf = st.slider("实时置信度阈值", 0.05, 1.0, 0.45, 0.05, key="rt_conf")
    with c2:
        rt_iou = st.slider("实时 IoU 阈值", 0.1, 0.95, 0.45, 0.05, key="rt_iou")

    detector = _get_detector(model_key)
    stun_server = [{"urls": [f"stun:{get_stun_server()}"]}]

    def video_frame_callback(frame: "av.VideoFrame") -> "av.VideoFrame":
        img_bgr = frame.to_ndarray(format="bgr24")
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        res = detector.predict(img_rgb, conf=rt_conf, iou=rt_iou)
        out_bgr = cv2.cvtColor(res.annotated_image, cv2.COLOR_RGB2BGR)
        return av.VideoFrame.from_ndarray(out_bgr, format="bgr24")

    webrtc_streamer(
        key="smartroad-realtime-stream",
        mode=WebRtcMode.SENDRECV,
        rtc_configuration={"iceServers": stun_server},
        video_frame_callback=video_frame_callback,
        media_stream_constraints={"video": {"width": {"ideal": 1280}}, "audio": False},
        async_processing=True,
    )


def render_inspection_page() -> None:
    """渲染图像/视频巡检页面。"""
    render_hero(
        title="图像 / 视频智能巡检",
        subtitle="上传道路影像或接入视频流，识别纵向裂缝 (D00)、横向裂缝 (D10)、龟裂 (D20) 与坑槽 (D40)，并自动完成严重度分级与归档。",
        eyebrow="INSPECTION · YOLOv8s 视觉检测工作台",
        icon_name="scan",
    )

    model_key = _render_model_selector()

    tab_img, tab_vid, tab_rt = st.tabs(["图像巡检", "视频巡检", "实时摄像头"])
    with tab_img:
        _render_image_tab(model_key)
    with tab_vid:
        _render_video_tab(model_key)
    with tab_rt:
        _render_realtime_tab(model_key)
