"""步骤2：RapidOCR 中文 OCR，输出与 build_editable_pptx.py 兼容的坐标 JSON。"""
import sys, json
from PIL import Image
from rapidocr_onnxruntime import RapidOCR


def main(img_path, out_json):
    print("加载 RapidOCR (中英文) ...")
    engine = RapidOCR()
    print("识别中 ...")
    res, _ = engine(img_path)            # res: [[box, text, score], ...]
    W, H = Image.open(img_path).size
    blocks = []
    if res:
        for bbox, text, conf in res:
            xs = [p[0] for p in bbox]; ys = [p[1] for p in bbox]
            x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
            blocks.append({
                "x": round(x0, 1), "y": round(y0, 1),
                "w": round(x1 - x0, 1), "h": round(y1 - y0, 1),
                "text": text, "conf": round(float(conf), 3)
            })
    blocks.sort(key=lambda b: (round(b["y"] / 30), b["x"]))
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"size": [W, H], "blocks": blocks}, f, ensure_ascii=False, indent=2)
    low = [b["text"] for b in blocks if b["conf"] < 0.6]
    print(f"完成: {len(blocks)} 个文字块, 图片 {W}x{H} -> {out_json}")
    print(f"低置信度块(<0.6): {len(low)} 个 -> {low[:20]}")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("用法: ocr_to_json.py <目标图.jpg> <输出.json>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
