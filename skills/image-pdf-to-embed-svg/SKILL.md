---
name: image-pdf-to-embed-svg
description: 将图片型 PDF 转为保真可缩放 SVG（内嵌无损原图，Route2b）。流程：PyPDF2 抽嵌入原图 → 转 PNG 无损 →
  base64 内嵌 <image>。像素 100% 原图清晰、文件最小、格局可缩放；不矢量化（vtracer
  只会把模糊像素固化成色块）。用于只要保真缩放、不关心文字可编辑的场景：图片 PDF 整本导出、信息图归档、需要矢量容器但保持原像素。
description_zh: 图片型PDF转内嵌原图SVG（保真·可缩放）
description_en: Convert image-only PDF to embedded-original-image SVG (lossless, scalable)
version: 1.0.0
agent_created: true
homepage: ""
allowed-tools: Read,Write,Bash,Edit,Glob
metadata:
  clawdbot:
    emoji: 🖼️
    requires:
      bins:
        - python3
        - pip
    install:
      - package-manager: pip
        command: pip install pillow PyPDF2
display_name: 图片PDF→保真SVG
display_name_en: Image PDF to Embedded SVG
visibility: public
---

# 图片型 PDF → 内嵌原图 SVG（Route2b）

把图片型 PDF 转成 **保真可缩放 SVG**：原图无损内嵌，100% 像素清晰、格局可任意缩放、文件最小。

## 为什么内嵌原图而不是矢量化
- **vtracer / 矢量化**：把有损压缩的模糊像素"固化"成色块路径，清晰度**不会提升**，反而文件暴涨（数 MB→数十 MB），且文字不可编辑。
- **内嵌原图（Route2b）**：JPG→PNG 无损转码后 base64 内嵌 `<image>`，保留 SVG 的"可缩放容器"优势，但像素就是原图本质清晰度的上限。要"比原图更清楚"需先用超分（Real-ESRGAN），不在此 skill 范围。

## 环境（WorkBuddy 托管 Python）
```
PY=C:\Users\eee30\.workbuddy\binaries\python\envs\default\Scripts/python.exe
$PY -m pip install pillow PyPDF2
```

## 步骤
### 1. 抽嵌入图（选对页/图）
```
$PY extract_images.py <输入.pdf> <输出目录>
```
打印每页每张图尺寸。**一页多图时选像素最大的**（整页主视觉）。

### 2. 生成内嵌原图 SVG
```
# 单页
$PY build_embed_svg.py <目标图.jpg> <输出.svg>
# 整本（多图竖排合并为一页长 SVG）
$PY build_embed_svg.py <图1.jpg> <图2.jpg> ... <输出.svg>
```
脚本：源图转 PNG 无损 → base64 内嵌；多图时统一缩放到最大宽度后竖排拼接成整本。

## 关键坑
1. **选错图**：一页多图务必选流程图本体（最大那张）。
2. **格式**：SVG 内嵌推荐 PNG（无损、base64 友好）；直接嵌 JPG 也可但要保证源图本身清晰。
3. **多页拼接**：各页宽度不一致时脚本自动按最大宽度等比缩放，避免错位；如要保持原始比例请确认源图尺寸一致。
4. **与 Route A（可编辑 PPTX）的区别**：本路线文字**不可编辑**，只保真缩放。要改字请用 image-pdf-to-editable-pptx。通用设计稿（图片/HTML/SVG）重建为可编辑 PPT 用 bggg-creator-image2ppt。三技能分工：editable-pptx=精准改字保版式，embed-svg=保真归档缩放，bggg=通用设计稿重建。

## 文件
- `extract_images.py` — 抽 PDF 内嵌图并列出尺寸
- `build_embed_svg.py` — 单页/多页内嵌原图 SVG
