import os, shutil, datetime, glob

TS = datetime.datetime.now().strftime("%Y%m%d-%H%M")
TARGETS = [
    r"C:\Users\eee30\.workbuddy\codex-tools\Codex切换模型.cmd",
    r"C:\Users\eee30\.workbuddy\codex-tools\添加ZenUnionAlpha到WorkBuddy.cmd",
    r"C:\Users\eee30\.workbuddy\litellm\start_gateway.bat",
]

def fix(p):
    b = open(p, 'rb').read()
    orig_bom = b[:3] == b'\xef\xbb\xbf'
    if orig_bom:
        b = b[3:]
    try:
        text = b.decode('utf-8')
        src_enc = 'utf-8'
    except Exception:
        text = b.decode('gbk')
        src_enc = 'gbk'

    lines = text.replace('\r\n', '\n').split('\n')
    out = []
    removed = []
    for ln in lines:
        s = ln.strip()
        if s.lower().startswith('chcp 65001'):
            removed.append(ln)
            continue
        out.append(ln)
    newtext = '\r\n'.join(out)
    newbytes = newtext.encode('gbk')

    bak = p + f".bak-{TS}-encfix"
    shutil.copy2(p, bak)
    with open(p, 'wb') as f:
        f.write(newbytes)
    return src_enc, len(b), len(newbytes), removed, bak

print("=" * 100)
for p in TARGETS:
    if not os.path.isfile(p):
        print(f"[SKIP] not found: {p}")
        continue
    src, n0, n1, removed, bak = fix(p)
    print(f"[FIX ] {os.path.basename(p)}")
    print(f"       src={src}  {n0}B -> {n1}B(GBK)  去掉chcp行={len(removed)}")
    print(f"       backup: {os.path.basename(bak)}")

print("=" * 100)
# 删掉乱码产物（cmd 把中文当命令执行时创建的 0 字节文件）
d = r"C:\Users\eee30\.workbuddy\codex-tools"
for n in os.listdir(d):
    p = os.path.join(d, n)
    if os.path.isfile(p) and os.path.getsize(p) == 0 and n != "desktop.ini":
        print(f"[DEL ] stray artifact: {n!r}")
        os.remove(p)
print("=" * 100)
print("done")
