"""步骤3：Route A 核心 —— 底图铺底 + 同色遮罩盖原字 + 可编辑文本框（坐标来自 OCR JSON）。"""
import sys, json
from PIL import Image
from statistics import median
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


def median_bg(img, x, y, w, h):
    """文字块周边区域中位数色作遮罩/底色，抗文字像素干扰。"""
    W, H = img.size
    pad = max(4, int(h * 0.25))
    crop = img.crop((max(0, int(x - pad)), max(0, int(y - pad)),
                     min(W, int(x + w + pad)), min(H, int(y + h + pad))))
    px = list(crop.getdata())
    return (int(median(p[0] for p in px)), int(median(p[1] for p in px)), int(median(p[2] for p in px)))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def main(img_path, json_path, out_pptx, sw=12192000, sh=6858000):
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    IW, IH = data["size"]
    blocks = data["blocks"]
    img = Image.open(img_path).convert("RGB")

    prs = Presentation()
    prs.slide_width = Emu(sw)
    prs.slide_height = Emu(sh)
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白

    # 1. 底图铺满
    slide.shapes.add_picture(img_path, 0, 0, width=Emu(sw), height=Emu(sh))

    sx = sw / IW
    sy = sh / IH
    pt_per_px = 540.0 / IH  # 图片高 -> 540pt 文字区

    placed = 0
    for b in blocks:
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        text = b["text"].strip()
        if not text:
            continue
        left = int(x * sx); top = int(y * sy)
        width = int(w * sx); height = int(h * sy)
        bg = median_bg(img, x, y, w, h)

        # 2. 遮罩盖原字（略大于文字框确保覆盖）
        mw = max(width + 9525, 9525); mh = max(height + 9525, 9525)
        shp = slide.shapes.add_shape(1, left, top, mw, mh)
        shp.fill.solid(); shp.fill.fore_color.rgb = RGBColor(*bg)
        shp.line.fill.background(); shp.shadow.inherit = False

        # 3. 可编辑文本框（同坐标）
        tb = slide.shapes.add_textbox(left, top, mw, mh)
        tf = tb.text_frame; tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        run = p.add_run(); run.text = text
        run.font.size = Pt(max(8, min(72, h * pt_per_px * 0.95)))
        run.font.name = "Microsoft YaHei"
        run.font.color.rgb = RGBColor(255, 255, 255) if lum(bg) < 128 else RGBColor(0x22, 0x22, 0x22)
        placed += 1

    prs.save(out_pptx)
    print(f"已生成: {out_pptx}  文字块 {len(blocks)} 已放置 {placed}")


if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("用法: build_editable_pptx.py <目标图.jpg> <ocr.json> <输出.pptx>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
