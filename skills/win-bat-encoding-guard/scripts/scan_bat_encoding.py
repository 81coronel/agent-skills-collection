import os
import sys

# Default: scan the current directory. Pass one or more roots to widen it:
#   python scan_bat_encoding.py "C:\Tools" "D:\Scripts"
ROOTS = sys.argv[1:] or ["."]
SKIP_DIRS = {"node_modules", "__pycache__", ".git", "_archive", "codex-config-backup"}

def analyze(p):
    b = open(p, 'rb').read()
    if not b:
        return "EMPTY", []
    bom = b[:3] == b'\xef\xbb\xbf'
    crlf_present = b'\r\n' in b
    lf_only = (b'\n' in b.replace(b'\r\n', b'')) and not crlf_present
    try:
        b.decode('gbk'); gbk = True
    except Exception:
        gbk = False
    try:
        b.decode('utf-8'); u8 = True
    except Exception:
        u8 = False
    ascii_only = all(c < 128 for c in b)
    if ascii_only:
        v = "ASCII"
    elif gbk and not u8:
        v = "GBK"
    elif bom:
        v = "UTF8-BOM"
    elif u8 and not gbk:
        v = "UTF8"
    elif gbk and u8:
        v = "AMBIG"
    else:
        v = "UNKNOWN"
    flags = []
    if not ascii_only and v in ("UTF8-BOM", "UTF8", "AMBIG", "UNKNOWN"):
        flags.append("**需修**")
    if lf_only:
        flags.append("LF-only")
    if b'chcp 65001' in b:
        flags.append("chcp65001")
    return v, flags

rows = []
for root in ROOTS:
    if not os.path.isdir(root):
        continue
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.lower().endswith(('.cmd', '.bat')):
                p = os.path.join(dirpath, fn)
                try:
                    v, flags = analyze(p)
                except Exception as e:
                    v, flags = f"ERR({e})", []
                rows.append((v, ",".join(flags), os.path.getsize(p), p))

rows.sort(key=lambda r: (r[0], r[3]))
print(f"{'ENC':<10} {'FLAGS':<22} {'SIZE':>7}  PATH")
print("-" * 118)
for v, f, s, p in rows:
    mark = "  <<<<<" if "**需修**" in f else ""
    print(f"{v:<10} {f:<22} {s:>7}  {p}{mark}")
print("-" * 118)
bad = [r for r in rows if "**需修**" in r[1]]
print(f"总计 {len(rows)} 个 cmd/bat；需修 {len(bad)} 个")
for r in bad:
    print("   >>", r[3])
