"""扫描 .bat/.cmd 里的「重定向陷阱」——echo 行中被 cmd 当成 > 重定向符的字面箭头。

只读体检，不改任何文件。

病征（2026-10-04 实证，Codex切换模型.cmd）：
  echo    输入 O              ->  切回官方 ChatGPT 后端
cmd 解析成：echo 的参数 = "输入 O              -"，重定向目标 = "切回官方"
  → 按键说明**不出现在屏幕上**（被写进文件）
  → 目录里凭空多出一个文件名叫「切回官方」的文件，内容是被截断的说明文字

判据：echo 行里出现 > 且其后第一个 token 不是 nul → 判为陷阱。
修法：把 -> 换成全角箭头 → （GBK 可编码 A1FA，且不是 cmd 元字符）。
"""
import os
import sys

def decode(p):
    b = open(p, "rb").read()
    for enc in ("gbk", "utf-8"):
        try:
            return b.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return b.decode("gbk", "replace"), "gbk(replace)"


def is_trap(line):
    s = line.strip()
    if not s.lower().startswith("echo"):
        return False
    i = s.find(">")
    if i < 0:
        return False
    rest = s[i + 1:].strip()
    first = rest.split()[0] if rest.split() else ""
    # 合法：echo xxx >nul（几乎不存在但放行）
    if first.lower() == "nul":
        return False
    return True


def scan(paths):
    traps, junk = [], []
    for base in paths:
        for root, dirs, files in os.walk(base):
            # .bak-* 是留着当故障现场的历史快照；_trash_* 是已隔离的垃圾，均不参与判定
            dirs[:] = [d for d in dirs
                       if d not in ("__pycache__", ".git")
                       and ".bak-" not in d and not d.startswith("_trash")]
            for f in files:
                p = os.path.join(root, f)
                if f.lower().endswith((".cmd", ".bat")):
                    text, enc = decode(p)
                    for n, line in enumerate(text.splitlines(), 1):
                        if is_trap(line):
                            traps.append((p, n, enc, line.strip()))
                else:
                    # 无扩展名 + 含中文 + 很小 → 疑似被重定向吃出来的垃圾
                    stem, ext = os.path.splitext(f)
                    if ext == "" and stem and any("一" <= c <= "鿿" for c in f):
                        try:
                            sz = os.path.getsize(p)
                        except OSError:
                            continue
                        if sz < 400:
                            junk.append((p, sz))
    return traps, junk


if __name__ == "__main__":
    roots = sys.argv[1:] or [
        r"C:\Users\eee30\.workbuddy\codex-tools",
        r"D:\agent工作区\自定义模型接入",
    ]
    traps, junk = scan(roots)
    print("== 重定向陷阱（echo 行含 >）：", len(traps))
    for p, n, enc, line in traps:
        print(f"   {p}:{n}  [{enc}]\n      {line}")
    print("== 疑似重定向吃出来的垃圾文件（无扩展名+中文名）：", len(junk))
    for p, sz in junk:
        print(f"   {sz:>5} B  {p}")
    print("\n判据：两者都应为 0。修复：把 echo 里的 -> 换成全角 →，回写 GBK+CRLF。")
    sys.exit(1 if (traps or junk) else 0)
