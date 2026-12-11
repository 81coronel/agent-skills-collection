---
name: image-pdf-to-editable-pptx
description: 将图片型 PDF（每页本就是一张图、无文字层）精准转为可编辑 PPTX。流程：PyPDF2 抽嵌入原图 → RapidOCR 中文
  OCR 拿真实坐标 → 同色遮罩盖原字 + 可编辑文本框（坐标来自 OCR，非手估，不跑位）。用于需要改文字但保持原版式的场景：ChatGPT/image2
  生成的图册、扫描流程图、信息图、培训材料。
description_zh: 图片型PDF转可编辑PPTX（OCR坐标对齐+遮罩）
description_en: Convert image-only PDF to editable PPTX via RapidOCR
version: 1.0.0
agent_created: true
homepage: ""
allowed-tools: Read,Write,Bash,Edit,Glob
metadata:
  clawdbot:
    emoji: 📑
    requires:
      bins:
        - python3
        - pip
    install:
      - package-manager: pip
        command: pip install rapidocr-onnxruntime pillow python-pptx PyPDF2
display_name: 图片PDF→可编辑PPT
display_name_en: Image PDF to Editable PPT
visibility: public
---

# 图片型 PDF → 可编辑 PPTX（Route A）

把"整页就是一张图、没法直接选字编辑"的 PDF 转成 **可编辑 PPTX**——文字能改、版式不跑。

## 为什么用 RapidOCR 而不是 EasyOCR
- **EasyOCR** 依赖 torch（CPU 版近 1GB），Python 3.13 易踩编译/兼容坑，安装慢。
- **RapidOCR**（`rapidocr-onnxruntime`）基于 ONNX Runtime，无 torch 依赖、安装包小一个数量级、中文识别好，**优先用**。
- 图片型 PDF 每页是嵌入 XObject 图，**PyPDF2 直接抽内嵌原图**（如 2667×1500）比渲染器/WPS 导出更原汁原味。**不要让用户预处理。**

## 环境（WorkBuddy 托管 Python）
```
PY=C:\Users\eee30\.workbuddy\binaries\python\envs\default\Scripts/python.exe
$PY -m pip install rapidocr-onnxruntime pillow python-pptx PyPDF2
```

## 步骤
### 1. 抽嵌入图（选对页/图）
```
$PY extract_images.py <输入.pdf> <输出目录>
```
打印每页每张图尺寸。**一页多图时选像素最大的**（整页主视觉/流程图），装饰图/logo 较小，别选错。

### 2. OCR 拿真实坐标
```
$PY ocr_to_json.py <目标图.jpg> <输出.json>
```
RapidOCR 中英文，`[x,y,w,h,text,conf]`。关注低置信度块（<0.6）是否需人工校正。

### 3. 生成可编辑 PPTX（核心）
```
$PY build_editable_pptx.py <目标图.jpg> <ocr.json> <输出.pptx>
```
做法：底图全屏铺底 → 每文字块用**周边中位数色**作遮罩盖原字（抗文字像素干扰）
→ 同坐标放可编辑文本框；文字色按背景亮度自动深/白。**坐标来自 OCR 真实识别，
非手估**——这是解决"底图原字+浮层字错位重叠"的关键。

## 关键坑
1. **选错图**：一页多图务必选流程图本体（最大那张），否则 OCR 全空或盖错位置。
2. **遮罩色**：用中位数而非均值，padding 取 `max(4, h*0.25)`。
3. **文字色**：背景亮度 <128 用白字，否则黑字（自动适配深色步骤圈/浅色正文）。
4. **字号**：`h * (540/IH) * 0.95`，与 16:9 文字区比例一致；下限 8pt。
5. **步骤编号 1–9 常在圆圈里**，OCR 可能不单独识别 → 不遮罩、原字保留即可，无害。
6. **PyPDF2 vs pymupdf**：优先 PyPDF2（无需编译）；pymupdf 部分环境编译超时。

## 文件
- `extract_images.py` — 抽 PDF 内嵌图并列出尺寸
- `ocr_to_json.py` — RapidOCR → 坐标 JSON
- `build_editable_pptx.py` — 遮罩+可编辑文本框 → PPTX
