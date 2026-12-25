"""ui.pages.model_info: 【模型与参数说明】页面（规格书卡片形式，便于答辩展示）。"""

from __future__ import annotations

import streamlit as st
from PIL import Image

from configs.settings import (
    CLASS_INFO,
    MODEL_HYPERPARAMS,
    MODEL_LOCAL_PATH,
    MODEL_OPTIONS,
    PROJECT_ROOT,
    RESOURCE_DIR,
    SEVERITY_CONFIG,
)
from ui.components import (
    render_empty_state,
    render_hero,
    render_section_title,
    severity_badge_html,
)


def _spec(key: str, val: str, desc: str = "", extra_style: str = "", swatch: str = "") -> str:
    swatch_html = (
        f'<span class="sr-row-swatch" style="background:{swatch}; width:9px; height:9px;"></span>'
        if swatch
        else ""
    )
    desc_html = f'<div class="sr-spec-desc">{desc}</div>' if desc else ""
    return (
        f'<div class="sr-spec" style="{extra_style}">'
        f'<div class="sr-spec-key">{key}</div>'
        f'<div class="sr-spec-val">{swatch_html}{val}</div>'
        f'{desc_html}'
        '</div>'
    )


def _file_size_mb(path) -> str:
    return f"{path.stat().st_size / (1024 * 1024):.1f} MB" if path.exists() else "未找到"


def render_model_info_page() -> None:
    """渲染模型与参数说明页面。"""
    render_hero(
        title="模型与参数说明",
        subtitle="完整呈现 YOLOv8s 路面病害检测模型结构、类别定义、严重度分级算法与训练超参数配置。",
        eyebrow="MODEL CARD · 技术规格书",
        icon_name="chip",
    )

    model_cfg = MODEL_HYPERPARAMS.get("model", {})
    dataset_cfg = MODEL_HYPERPARAMS.get("dataset", {})
    train_cfg = MODEL_HYPERPARAMS.get("training", {})
    size = model_cfg.get("input_size", 640)

    # 1. 模型架构
    render_section_title("模型架构与输入规格", "chip", note="ARCHITECTURE")
    st.markdown(
        '<div class="sr-spec-grid">'
        + _spec("Architecture", model_cfg.get("architecture", "YOLOv8s"), "Anchor-Free 单阶段目标检测")
        + _spec("Input Size", f"{size} x {size}", "RGB 三通道等比缩放推理")
        + _spec("Params / FLOPs", model_cfg.get("parameters_approx", "11.2M"),
                f"约 {model_cfg.get('flops_approx', '28.6 GFLOPs')}")
        + _spec("Dataset", "RDD2022", dataset_cfg.get("name", "China"))
        + "</div>",
        unsafe_allow_html=True,
    )

    # 2. 类别定义
    render_section_title("路面病害类别定义", "tag", note="4 CLASSES")
    cards = []
    for cid in sorted(CLASS_INFO.keys()):
        info = CLASS_INFO[cid]
        desc = (
            f'{info["description"]}'
            f'<div style="margin-top:8px;"><strong>养护建议：</strong>{info["maintenance"]}</div>'
        )
        cards.append(
            _spec(
                f'Class {cid} · {info["code"]} · 权重 {info["weight"]}x',
                info["display_name"],
                desc,
                swatch=info.get("color", "#141413"),
            )
        )
    st.markdown('<div class="sr-spec-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)

    # 3. 严重度分级规则
    render_section_title("可配置病害严重度分级规则", "scale", note="SEVERITY")
    levels = SEVERITY_CONFIG["levels"]
    mild_max = levels["mild"]["max_score"]
    mod_max = levels["moderate"]["max_score"]
    st.markdown(
        '<div class="sr-card" style="margin-bottom:26px;">'
        '<div style="font-size:0.88rem; color:#575652; line-height:1.7;">'
        '综合风险分计算公式：<code>风险分 = 检测框占画面面积百分比 (%) x 病害类型权重</code>'
        '，阈值定义于 <code>configs/app_config.yaml</code>。'
        '</div>'
        '<div class="sr-rule-grid">'
        '<div class="sr-rule">'
        f'{severity_badge_html("轻微")}'
        f'<div class="sr-rule-expr">score &lt; {mild_max}</div>'
        f'<div class="sr-rule-advice">{levels["mild"]["advice"]}</div>'
        '</div>'
        '<div class="sr-rule">'
        f'{severity_badge_html("中度")}'
        f'<div class="sr-rule-expr">{mild_max} &le; score &lt; {mod_max}</div>'
        f'<div class="sr-rule-advice">{levels["moderate"]["advice"]}</div>'
        '</div>'
        '<div class="sr-rule">'
        f'{severity_badge_html("严重")}'
        f'<div class="sr-rule-expr">score &ge; {mod_max}</div>'
        f'<div class="sr-rule-advice">{levels["severe"]["advice"]}</div>'
        '</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # 4. 训练超参数与部署权重
    render_section_title("训练超参数配置", "gear", note="RDD2022 · YOLOv8s FINE-TUNE")
    weight_desc = " / ".join(
        f'{opt.get("name", opt.get("key", ""))} {_file_size_mb(PROJECT_ROOT / opt["weights"])}'
        for opt in MODEL_OPTIONS
        if opt.get("weights")
    ) or "YOLOv8_Small_RDD_China.pt"
    st.markdown(
        '<div class="sr-spec-grid">'
        + _spec("Epochs", str(train_cfg.get("epochs", 100)), f'预热轮次：{train_cfg.get("warmup_epochs", 5)}')
        + _spec("Batch Size", str(train_cfg.get("batch_size", 32)), f'随机种子：{train_cfg.get("seed", 1337)}')
        + _spec("LR Schedule", "余弦退火" if train_cfg.get("cos_lr") else "默认",
                f'Mosaic 增强：{train_cfg.get("mosaic", 0.0)}')
        + _spec("Deploy Weights", _file_size_mb(MODEL_LOCAL_PATH), weight_desc)
        + "</div>",
        unsafe_allow_html=True,
    )

    # 5. 评估曲线
    render_section_title("模型验证与评估曲线", "trend", note="EVALUATION")
    any_curve = False
    for opt in MODEL_OPTIONS:
        key = opt.get("key", "")
        name = opt.get("name", key)
        cm_path = RESOURCE_DIR / f"confusion_matrix_{key}.png"
        pr_path = RESOURCE_DIR / f"PR_curve_{key}.png"
        if not (cm_path.exists() or pr_path.exists()):
            continue
        any_curve = True
        render_section_title(name, "layers", note=opt.get("code", ""))
        ec1, ec2 = st.columns(2, gap="medium")
        with ec1:
            if cm_path.exists():
                st.caption("CONFUSION MATRIX · 混淆矩阵")
                st.image(Image.open(cm_path), use_column_width=True)
        with ec2:
            if pr_path.exists():
                st.caption("PRECISION-RECALL CURVE · PR 曲线")
                st.image(Image.open(pr_path), use_column_width=True)
    if not any_curve:
        render_empty_state(
            "trend",
            "评估曲线待生成",
            "运行模型验证后将自动展示两个模型的混淆矩阵与 PR 曲线。",
        )
