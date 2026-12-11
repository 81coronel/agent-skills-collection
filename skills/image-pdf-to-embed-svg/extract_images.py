"""步骤1：从图片型 PDF 抽出所有内嵌图像，并打印尺寸，便于挑选目标页/图。"""
import sys, os
from PIL import Image
from PyPDF2 import PdfReader


def main(pdf_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    reader = PdfReader(pdf_path)
    print(f"PDF: {pdf_path}  页数: {len(reader.pages)}")
    for pi, page in enumerate(reader.pages, 1):
        for ri, img in enumerate(page.images):
            data = img.data
            ext = img.name.split('.')[-1].lower() if '.' in img.name else 'jpg'
            fn = os.path.join(out_dir, f"page{pi}_img{ri}.{ext}")
            with open(fn, 'wb') as f:
                f.write(data)
            im = Image.open(fn)
            print(f"  p{pi} img{ri}: {os.path.basename(fn)}  {im.size} {im.mode}")
    print("\n完成。若一页有多张图，选像素最大的（通常是整页主视觉/流程图）；装饰图/logo 较小，勿选错。")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: extract_images.py <输入.pdf> [输出目录]")
        sys.exit(1)
    out = sys.argv[2] if len(sys.argv) > 2 else 'extracted_imgs'
    main(sys.argv[1], out)
