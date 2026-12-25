# SmartRoad AI · 智慧交通路面缺陷智能巡检与分析平台

基于 **YOLOv8s** 深度学习目标检测模型与 **Streamlit** 构建的智慧交通路面缺陷智能巡检与分析平台。前端采用 **Manus 官网风格** 视觉语言（暖白纸感、深炭黑墨色、1px 发丝边框、衬线标题、定制极简 SVG 图标、首屏启动动画、零 Emoji）。

## 核心功能

- **首屏品牌启动动画**：每个会话首次进入时播放约 2.4s 的 Logo 线条逐笔绘制动画，播完自动淡出进入主界面。
- **系统总览**：4 张 KPI 指标卡、病害类型分布图、严重度占比图与最近巡检动态。
- **图像/视频巡检**：上传道路图片或视频，逐帧执行 YOLOv8 推理并可视化检测框；支持路段/桩号/天气元数据录入、置信度与 IoU 阈值调节、双模型切换。
- **严重度分级**：依据「病害类型风险权重 × 检测框面积占比」自动判定轻微/中度/严重，检出严重病害时弹出告警。
- **历史记录与导出**：巡检结果持久化为台账，支持筛选与 CSV/JSON 导出。
- **模型与参数说明**：规格书卡片展示模型结构、类别定义、训练超参数与评估曲线。

## 支持的路面病害类别

| 类别 ID | 编号 | 中文名称 | 英文名称 | 风险权重 |
| :---: | :---: | :---: | :---: | :---: |
| 0 | D00 | 纵向裂缝 | Longitudinal Crack | 1.0 |
| 1 | D10 | 横向裂缝 | Transverse Crack | 1.1 |
| 2 | D20 | 龟裂 | Alligator Crack | 1.35 |
| 3 | D40 | 坑槽 | Potholes | 1.6 |

## 数据集来源

本项目使用 **RDD2022（Crowdsensing-based Road Damage Detection Challenge 2022）** 公开数据集。

- **数据集论文**：Arya D, Maeda H, Ghosh S K, et al. *RDD2022: A multi-national image dataset for automatic road damage detection*. arXiv:2209.08538, 2022.
- **官方仓库**：[sekilab/RoadDamageDetector](https://github.com/sekilab/RoadDamageDetector)
- **数据规模**：覆盖 6 个国家（中国、日本、印度、捷克、挪威、美国）的路面图像，采用 Pascal VOC 格式 XML 标注。
- **本项目使用**：
  - **中国数据**（China_Drone 2401 张 + China_MotorBike 1977 张，划分出训练 3861 / 验证 429）用于重训「中国路面模型」。
  - **日本 + 印度数据**（日本 10506 张 + 印度 7706 张）作为「日本/印度路面模型」的原始训练域。

> 说明：原始数据集体积较大（约 12GB），未随本仓库上传，请从 RDD2022 官方渠道下载。

## 模型训练与评估

系统内置两个 YOLOv8s 模型，训练超参数对比如下：

| 超参数 | 中国路面模型 | 日本/印度路面模型 |
| :--- | :---: | :---: |
| 训练轮次 epochs | 80 | 100 |
| 批大小 batch_size | 16 | 32 |
| 输入尺寸 imgsz | 640 | 640 |
| 初始学习率 lr0 | 0.005 | 0.01 |
| 优化器 | auto | auto |
| 余弦退火 cos_lr | 开启 | 开启 |
| 预热轮次 | 5 | 5 |
| 早停耐心 | 20 | 50 |
| 训练设备 | GPU（RTX 4060） | GPU |

### 训练曲线（中国路面模型）

![中国模型训练曲线](resource/training_curve_china.png)

### 模型评估指标（各自训练域验证集）

| 模型 | 验证集 | 精确率 P | 召回率 R | mAP50 | mAP50-95 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| 中国路面模型 | 中国验证集（429 张） | 86.9% | 82.6% | 88.4% | 56.7% |
| 日本/印度路面模型 | 日印验证集（2222 张） | 72.9% | 70.5% | 76.0% | 42.6% |

### 混淆矩阵

**中国路面模型**

![中国模型混淆矩阵](resource/confusion_matrix_china.png)

**日本/印度路面模型**

![日印模型混淆矩阵](resource/confusion_matrix_japan_india.png)

### PR 曲线

**中国路面模型**

![中国模型PR曲线](resource/PR_curve_china.png)

**日本/印度路面模型**

![日印模型PR曲线](resource/PR_curve_japan_india.png)

## 项目结构

```text
道路损伤检测应用/
├── app.py                        # 主入口、启动动画与侧边栏导航
├── .streamlit/config.toml        # Streamlit 主题与上传大小配置
├── configs/                      # 系统与模型配置（YAML）
├── core/detector.py              # YOLOv8 检测器封装
├── services/                     # 严重度分级、存储、统计分析
├── ui/                           # Manus 风格前端界面
│   ├── components/               # 图标、组件、侧边栏、启动动画
│   ├── pages/                    # 系统总览/巡检/历史/模型说明
│   └── styles/                   # 主题样式
├── models/                       # 模型权重（见下方说明）
├── resource/                     # 训练曲线、混淆矩阵、PR 曲线
├── test_assets/                  # 测试素材（中国 + 日印样本）
├── training/                     # 训练/评估 Notebook 与数据准备脚本
├── outputs/                      # 运行期生成（已 gitignore）
├── requirements.txt
└── README.md
```

## 环境配置与启动

### 环境要求

- Windows 10/11
- NVIDIA GPU（CUDA 11.8，RTX 30/40 系列均可）
- Anaconda / Miniconda

### 1. 创建并激活 Conda 环境

```powershell
conda create -n road_yolo python=3.10
conda activate road_yolo
```

### 2. 安装 CUDA 版 PyTorch

```powershell
pip install torch==2.0.0+cu118 torchvision==0.15.1+cu118 --index-url https://download.pytorch.org/whl/cu118
```

### 3. 安装项目依赖

```powershell
pip install -r requirements.txt
```

### 4. 放置模型权重

由于体积限制，模型权重文件未随仓库上传。请将以下两个权重文件放置到 `models/` 目录：

- `models/YOLOv8_Small_RDD_China.pt`（约 21.5 MB）
- `models/YOLOv8_Small_RDD_JapanIndia.pt`（约 85.4 MB）

> 获取方式：从本仓库的 Release 页面下载，或参考 `training/` 目录下的 Notebook 基于 RDD2022 数据自行训练。

### 5. 启动平台

```powershell
streamlit run app.py
# 指定端口：streamlit run app.py --server.port 8080
```

浏览器访问 `http://localhost:8080`（默认 `http://localhost:8501`）。

## 严重度分级规则

综合风险分计算公式（阈值可在 `configs/app_config.yaml` 修改）：

```text
风险分 = 检测框占画面面积百分比 (%) × 病害类型权重
```

- **轻微**：`风险分 < 2.5`
- **中度**：`2.5 ≤ 风险分 < 8.0`
- **严重**：`风险分 ≥ 8.0`（自动触发高危养护告警）

---

*模型数据来源：Crowdsensing-based Road Damage Detection Challenge 2022 (RDD2022) · 检测框架：Ultralytics YOLOv8*
