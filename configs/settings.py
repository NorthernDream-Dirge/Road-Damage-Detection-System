"""配置加载模块：统一读取 configs/ 下的 YAML 配置文件。"""

from pathlib import Path
from typing import Any, Dict, List

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIGS_DIR = Path(__file__).resolve().parent
APP_CONFIG_PATH = CONFIGS_DIR / "app_config.yaml"
MODEL_HYPERPARAMS_PATH = CONFIGS_DIR / "model_hyperparams.yaml"


def _load_yaml(path: Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_app_config() -> Dict[str, Any]:
    return _load_yaml(APP_CONFIG_PATH)


def load_model_hyperparams() -> Dict[str, Any]:
    return _load_yaml(MODEL_HYPERPARAMS_PATH)


APP_CONFIG: Dict[str, Any] = load_app_config()
MODEL_HYPERPARAMS: Dict[str, Any] = load_model_hyperparams()

APP_NAME: str = APP_CONFIG["app"]["name"]
APP_SUBTITLE: str = APP_CONFIG["app"]["subtitle"]
APP_VERSION: str = APP_CONFIG["app"]["version"]

MODEL_LOCAL_PATH: Path = PROJECT_ROOT / APP_CONFIG["paths"]["model_weights"]
MODEL_URL: str = APP_CONFIG["paths"]["model_url"]
MODEL_EXPECTED_SIZE: int = int(APP_CONFIG["paths"]["model_expected_size"])

# 可切换模型清单（巡检页顶部切换）
MODEL_OPTIONS: List[Dict[str, str]] = APP_CONFIG.get("models", [])
DEFAULT_MODEL_KEY: str = MODEL_OPTIONS[0]["key"] if MODEL_OPTIONS else "china"

OUTPUTS_DIR: Path = PROJECT_ROOT / APP_CONFIG["paths"]["outputs_dir"]
OUTPUTS_IMAGES_DIR: Path = PROJECT_ROOT / APP_CONFIG["paths"]["outputs_images_dir"]
OUTPUTS_VIDEOS_DIR: Path = PROJECT_ROOT / APP_CONFIG["paths"]["outputs_videos_dir"]
OUTPUTS_REPORTS_DIR: Path = PROJECT_ROOT / APP_CONFIG["paths"]["outputs_reports_dir"]
HISTORY_JSON_PATH: Path = PROJECT_ROOT / APP_CONFIG["paths"]["history_json"]
RESOURCE_DIR: Path = PROJECT_ROOT / APP_CONFIG["paths"]["resource_dir"]

# 病害类别字典（int id -> dict）
CLASS_INFO: Dict[int, Dict[str, Any]] = {
    int(k): v for k, v in APP_CONFIG["classes"].items()
}

# 按顺序排列的显示名称列表，供检测器与图表使用
CLASS_DISPLAY_NAMES: List[str] = [
    CLASS_INFO[i]["display_name"] for i in sorted(CLASS_INFO.keys())
]

CLASS_COLOR_MAP: Dict[str, str] = {
    info["display_name"]: info["color"] for info in CLASS_INFO.values()
}

SEVERITY_CONFIG: Dict[str, Any] = APP_CONFIG["severity"]
INFERENCE_CONFIG: Dict[str, Any] = APP_CONFIG["inference"]
INSPECTION_META: Dict[str, Any] = APP_CONFIG["inspection_meta"]


def resolve_model_weights(key: str) -> Path:
    """根据模型 key 返回权重绝对路径；未匹配时回退到默认模型。"""
    for opt in MODEL_OPTIONS:
        if opt.get("key") == key:
            return PROJECT_ROOT / opt["weights"]
    return MODEL_LOCAL_PATH


def resolve_model_name(key: str) -> str:
    """根据模型 key 返回显示名；未匹配时返回 key 本身。"""
    for opt in MODEL_OPTIONS:
        if opt.get("key") == key:
            return opt.get("name", key)
    return key


def ensure_output_dirs() -> None:
    """确保输出目录结构存在。"""
    for directory in (
        OUTPUTS_DIR,
        OUTPUTS_IMAGES_DIR,
        OUTPUTS_VIDEOS_DIR,
        OUTPUTS_REPORTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
