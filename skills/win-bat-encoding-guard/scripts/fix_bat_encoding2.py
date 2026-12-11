import os, shutil, datetime

TS = datetime.datetime.now().strftime("%Y%m%d-%H%M")

# 只修「老刘可能双击/执行的活脚本」；备份与第三方文件一律不动
TARGETS = [
    r"D:\agent工作区\自定义模型接入\04_TOOLS\channels\激活小号首调StepPlan.cmd",
    r"D:\agent工作区\自定义模型接入\04_TOOLS\channels\验证StepPlan卖家key.cmd",
    r"D:\agent工作区\自定义模型接入\04_TOOLS\zen2openai\start.bat",
    r"D:\agent工作区\自定义模型接入\99_ARCHIVE\业务子项目\jev_test\jev.cmd",
    # 工作区里的旧快照副本：只修编码，内容不动（避免误双击时刷乱码，且不覆盖历史）
    r"D:\agent工作区\自定义模型接入\04_TOOLS\codex\Codex切换模型.cmd",
    r"D:\agent工作区\自定义模型接入\04_TOOLS\codex\添加ZenUnionAlpha到WorkBuddy.cmd",
]

def fix(p):
    b = open(p, 'rb').read()
    if b[:3] == b'\xef\xbb\xbf':
        b = b[3:]
    try:
        text = b.decode('utf-8'); src = 'utf-8'
    except Exception:
        text = b.decode('gbk'); src = 'gbk'
    if src == 'gbk' and b'chcp 65001' not in b:
        return None  # 已合规
    lines = text.replace('\r\n', '\n').split('\n')
    out, removed = [], 0
    for ln in lines:
        if ln.strip().lower().startswith('chcp 65001'):
            removed += 1
            continue
        out.append(ln)
    newbytes = '\r\n'.join(out).encode('gbk')
    bak = p + f".bak-{TS}-encfix"
    shutil.copy2(p, bak)
    with open(p, 'wb') as f:
        f.write(newbytes)
    return src, len(b), len(newbytes), removed

print("=" * 96)
for p in TARGETS:
    if not os.path.isfile(p):
        print(f"[SKIP] 不存在: {p}")
        continue
    r = fix(p)
    if r is None:
        print(f"[OK  ] 已合规: {os.path.basename(p)}")
        continue
    src, n0, n1, rm = r
    print(f"[FIX ] {os.path.basename(p)}  ({src} {n0}B -> GBK {n1}B, 去chcp={rm})")
print("=" * 96)
