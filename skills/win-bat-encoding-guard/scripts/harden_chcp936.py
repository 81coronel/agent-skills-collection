import os, shutil, datetime, subprocess

TS = datetime.datetime.now().strftime("%Y%m%d-%H%M")

FILES = [
    r"C:\Users\eee30\.workbuddy\codex-tools\Codex切换模型.cmd",
    r"C:\Users\eee30\.workbuddy\codex-tools\添加ZenUnionAlpha到WorkBuddy.cmd",
    r"C:\Users\eee30\.workbuddy\litellm\start_gateway.bat",
    r"D:\agent工作区\自定义模型接入\04_TOOLS\channels\激活小号首调StepPlan.cmd",
    r"D:\agent工作区\自定义模型接入\04_TOOLS\channels\验证StepPlan卖家key.cmd",
    r"D:\agent工作区\自定义模型接入\04_TOOLS\zen2openai\start.bat",
]

def harden(p):
    b = open(p, 'rb').read()
    txt = b.decode('gbk')
    lines = txt.replace('\r\n', '\n').split('\n')
    if any(l.strip().lower() == 'chcp 936 >nul' for l in lines):
        return "already"
    # 插到 @echo off 之后
    out = []
    inserted = False
    for i, l in enumerate(lines):
        out.append(l)
        if not inserted and l.strip().lower().startswith('@echo off'):
            out.append('chcp 936 >nul')
            inserted = True
    if not inserted:
        out = ['chcp 936 >nul'] + out
    bak = p + f".bak-{TS}-chcp936"
    shutil.copy2(p, bak)
    with open(p, 'wb') as f:
        f.write('\r\n'.join(out).encode('gbk'))
    return "ok"

print("=== 加固：插入 chcp 936 ===")
for p in FILES:
    if not os.path.isfile(p):
        print(f"  [SKIP] {p}"); continue
    print(f"  [{harden(p):<7}] {os.path.basename(p)}")

print()
print("=== 实测：CP=936 与 CP=65001 两种控制台 ===")
SCRIPT = r"C:\Users\eee30\.workbuddy\codex-tools\Codex切换模型.cmd"
for cp in ("936", "65001"):
    line = f"chcp {cp} >nul & {SCRIPT}"
    r = subprocess.run(["cmd", "/c", line], input=b"Q\n\n\n", capture_output=True, timeout=120)
    t = r.stdout.decode('gbk', 'replace')
    errs = [l for l in t.splitlines() if ("不是内部或外部命令" in l) or ("系统找不到指定的路径" in l)]
    titleok = any("LiteLLM" in l and "模型切换" in l for l in t.splitlines())
    print(f"  [CP={cp}] 报错行数={len(errs)}  标题中文可读={titleok}")
    if errs:
        for e in errs[:3]:
            print("      !!", e)
