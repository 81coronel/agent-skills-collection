"""步骤2：把目标图（单页或整本多页）转成内嵌无损原图的 SVG（Route2b）。

单页：
    python build_embed_svg.py <目标图.jpg> <输出.svg>
整本（多图竖排合并为一页长 SVG，自动按最大宽度等比缩放）：
    python build_embed_svg.py <图1.jpg> <图2.jpg> ... <输出.svg>
"""
import sys, os, io, base64
from PIL import Image


def png_bytes(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def main(*paths):
    if len(paths) < 2:
        print("用法: build_embed_svg.py <图1.jpg> [图2.jpg ...] <输出.svg>")
        sys.exit(1)
    out_svg = paths[-1]
    img_paths = paths[:-1]
    imgs = [Image.open(p).convert("RGB") for p in img_paths]

    maxw = max(im.width for im in imgs)
    rows = []
    y = 0
    for im in imgs:
        if im.width != maxw:
            h = int(im.height * maxw / im.width)
            im = im.resize((maxw, h))
        rows.append((im, y))
        y += im.height
    total_h = y

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{maxw}" height="{total_h}" '
           f'viewBox="0 0 {maxw} {total_h}">']
    for im, yy in rows:
        b64 = base64.b64encode(png_bytes(im)).decode()
        svg.append(f'  <image y="{yy}" width="{im.width}" height="{im.height}" '
                   f'href="data:image/png;base64,{b64}"/>')
    svg.append('</svg>')

    with open(out_svg, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))
    size = os.path.getsize(out_svg)
    print(f"已生成: {out_svg}  ({maxw}x{total_h}, {len(imgs)} 页, 文件 {size} 字节)")


if __name__ == '__main__':
    main(*sys.argv[1:])
