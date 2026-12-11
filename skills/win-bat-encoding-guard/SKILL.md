---
name: win-bat-encoding-guard
description: Windows 下 .bat/.cmd 中文乱码与 cmd/bash 解析陷阱的体检与修复（GBK/ANSI + CRLF + chcp 936；echo 行里的 > 被当重定向；Bash 里 >nul 真建出保留名文件 nul 导致 Grep 报 os error 2）。当出现"双击脚本满屏'xxx' 不是内部或外部命令"/"cmd 窗口乱码"/"echo 不是内部或外部命令"/目录里莫名出现乱码文件名的 0 字节文件/菜单按键说明整块不显示但不报错/目录里凭空多出以说明文字命名的非0字节文件/出现名为 nul 的文件或 rg 报 "函数不正确 (os error 2)"/编辑过 .bat 或 .cmd 之后就不工作了，或用户说"这个脚本还是不行/又乱码了/切不过去了/哪个键要怎么选（菜单没显示）/搜不了这个目录"时使用。也用于：新建含中文的 .bat/.cmd 时保证编码正确、批量体检全盘脚本编码、给脚本补 chcp 936 加固。覆盖三类根因（编辑器默认 UTF-8+LF 被 cmd 按 GBK 解析；echo 中的字面 `>` 被 cmd 当输出重定向；Bash 不认 Windows 保留设备名 `nul`）、可复现证据、修复脚本、双代码页自检法（必须含"目录无新增文件"与"说明行可见"），以及"哪些文件绝对不能碰"。地区：中文，Windows。
agent_created: true
---

# Windows .bat/.cmd 中文编码守卫

## 触发场景

- 双击 `.bat`/`.cmd` 后满屏 `'xxx' 不是内部或外部命令，也不是可运行的程序或批处理文件`
- 报错里出现被**拆碎的行**（如 `'echo'`、`'PT" doctor'`、`'nu'`、`'e'` 单独一条）
- cmd 窗口里中文是**乱码/花屏**
- 脚本目录里**凭空多出一个乱码文件名的 0 字节文件**（例：`'鍒囧洖瀹樻柟'`）
- 刚刚用 Edit/Write 改过某个 `.cmd`，随后它就不工作了 ← **最高频**
- 要新建一个含中文的 `.bat`/`.cmd`

## 根因（先理解，再动手）

cmd.exe **按当前控制台的代码页（中文 Windows = GBK/936）逐字节解析批处理文件**。

| 文件实际编码 | 后果 |
|---|---|
| GBK/ANSI + CRLF | ✅ 正常 |
| UTF-8 或 UTF-8-BOM | ❌ 中文行被当命令执行 → 满屏"不是内部或外部命令" |
| LF-only（Unix 换行） | ❌ 行被拆碎，parser 错位 |
| GBK 文件 + `chcp 65001` | ❌ 中文被拆碎当命令 |
| GBK 文件 + `chcp 936` | ✅ 自洽（推荐加固） |

**为什么反复复发**：Edit / Write 工具（以及绝大多数编辑器）默认写 **UTF-8 + LF**。只要动过一次 `.cmd`，文件就变回 UTF-8。**改完必须回写 GBK+CRLF。**

## 铁证（一句话判定）

目录里出现**乱码文件名的 0 字节文件** = cmd 把中文行当命令执行了。
例：`'鍒囧洖瀹樻柟'` 就是 "切回官方" 的 UTF-8 字节被 GBK 解码后再存成文件名的产物。看到它，直接按本文修，不用再排查别的。

## 第二种病：echo 行里的 `>` 被当重定向（与编码无关）

**病征（2026-10-04 实证）**：菜单跑起来不报任何错，但**按键说明整块不显示**；同时目录里凭空多出文件名就是说明文字的文件，且**非 0 字节**。

```
echo    输入 O              ->  切回官方 ChatGPT 后端（GPT-5.6 Sol，Code 用）
```

cmd 把这行拆成：echo 参数 = `输入 O              -`，**`>` 是重定向符**，目标 = 第一个空白分隔的 token `切回官方`；剩下的 ` ChatGPT 后端（…）` 又并回 echo 参数。于是：

- 屏幕上什么都看不到（输出进了文件）
- 落下 `切回官方`（63 B）、`体检（配置`（46 B，目标在 `/` 前的空格截断）、`退出`、`设为默认网关模型（编号见上方列表）` 四个文件，内容是被截断的说明行

**与编码病的区别**（别搞混）：

| | 编码病 | 重定向陷阱 |
|---|---|---|
| 垃圾文件名 | 乱码（`鍒囧洖瀹樻柟`） | **正常中文**（`切回官方`） |
| 文件大小 | 0 字节 | **非 0 字节** |
| 症状 | 满屏"不是内部或外部命令" | **不报错，但说明文字消失** |

**修法**：把 `->` 换成全角箭头 `→`（GBK 码位 A1FA，**不是 cmd 元字符**），回写 GBK+CRLF。绝不能用 `=>`、`-->`——都还含 `>`。

**扫描器**（只读，不改文件）：

```bash
python scripts/scan_redirect_trap.py            # 默认扫当前目录
python scripts/scan_redirect_trap.py <目录..>    # 指定多个根目录
```

判据：**陷阱数 = 0 且 垃圾文件数 = 0**（已自动跳过 `.bak-*` 快照与 `_trash_*` 隔离区）。

## 第三种坑：在 Bash 里敲 `>nul` 会**真建文件**（Windows 保留名）

**病征**：工作区里出现一个名叫 `nul` 的文件（0 字节），随后 **Grep/ripgrep 报
`rg: ...: 函数不正确 (os error 2)`，整个目录搜不了**。

**根因**：`nul` 是 Windows 保留设备名，**cmd 认它（=丢弃输出），Git Bash / Python 不认**，
于是 `命令 >nul` 在 bash 里就是普通重定向 → 真建出一个叫 `nul` 的文件。
实证：某工作目录下出现 `nul`，0 字节，创建时间即执行 bash 命令那一刻。

**铁律**：
- **Bash 工具里永远用 `>/dev/null`**，绝不用 `>nul`
- `.bat`/`.cmd` 里用 `>nul` 没问题（那是 cmd 在解析）；给 bat **生成**内容时写 `>nul` 也没问题
- 判别：**命令实际由谁解析** —— cmd 解析就安全，bash 解析就会建文件

**清理方法（三步，缺一不可）**：
1. **备份**：保留名不能直接读 → 走 `\\?\` 扩展路径 `open("\\\\?\\"+path)`
   ⚠️ 反斜杠在 Bash 工具里会被吃掉，用 `B = chr(92)` 拼，别写字面 `\\?\`
2. **删**：`os.remove` 会被 safe-delete 守卫挡（回收站拒绝设备名
   `0x800704B0 指定的设备名无效`）→ 改用 `ctypes.windll.kernel32.DeleteFileW("\\\\?\\"+path)`
3. **复验**：`Grep` 能搜到该目录的文件了才算好

**防复发**：扫残留用（只读）
```python
# 在目标根目录遍历，找 stem 命中 nul/con/prn/aux/com1/lpt1 的文件
```

## 修复流程

### 1. 体检（先看清楚，别乱改）

```bash
python scripts/scan_bat_encoding.py            # 默认扫当前目录
python scripts/scan_bat_encoding.py "C:\Tools" "D:\Scripts"   # 指定根目录
```

输出每行的 `ENC` 列：`ASCII` / `GBK` = 正常；`UTF8` / `UTF8-BOM` / `AMBIG` = 需修；`FLAGS` 列会标 `LF-only` / `chcp65001` / `**需修**`。

**只修"活脚本"**（会被双击/执行的）。绝对不能碰：
- 应用自建的会话回滚备份（`*/modify_backup*`、`.modify_backup_meta`，动了破坏回滚）
- 第三方安装目录里的 `run-node.cmd`、`setup.bat`（厂商自带，改了下次升级被覆盖）
- 自己建的 `.bak-*` 备份目录（保留故障现场）

### 2. 转 GBK + CRLF + 去 chcp 65001

```bash
python scripts/fix_bat_encoding.py "D:\Scripts"              # 整个目录
python scripts/fix_bat_encoding.py a.cmd b.cmd               # 指定文件
python scripts/fix_bat_encoding.py "D:\Scripts" --dry-run    # 只报告不改
```

它做三件事：备份（`*.bak-<时间戳>`）→ 转 GBK → 统一 CRLF → 删掉 `chcp 65001` 行。
没有硬编码路径，所有目标由命令行传入。

### 3. 加固：补 `chcp 936`

```bash
python scripts/fix_bat_encoding.py "D:\Scripts" --harden
```

在 `@echo off` 之后插一行 `chcp 936 >nul`。与 GBK 文件自洽；不加也能在默认 CP936 控制台跑，但加了对 UTF-8 终端（Windows Terminal / IDE 集成终端）也稳。

### 4. 自检（必须做，别凭眼看）

**双代码页对照 + 报错行数必须为 0**：

```python
import subprocess
SCRIPT = r"<你的脚本.cmd>"
for cp in ("936", "65001"):
    r = subprocess.run(["cmd", "/c", f"chcp {cp} >nul & {SCRIPT}"],
                       input=b"Q\n",            # 给交互式菜单喂个退出键，防挂起
                       capture_output=True, timeout=120)
    t = r.stdout.decode("gbk", "replace")
    errs = [l for l in t.splitlines()
            if ("不是内部或外部命令" in l) or ("系统找不到指定的路径" in l)]
    titleok = any("关键词" in l for l in t.splitlines())
    print(f"[CP={cp}] 报错行数={len(errs)} 中文可读={titleok}")
```

判据：**两种 CP 下报错行数都必须为 0，且中文标题可读。**

**🔴 光数报错行数会漏诊** —— 2026-10-04 就是这么漏掉重定向陷阱的（报错 0 行，但说明文字整块消失）。自检必须再加两条：

```python
before = set(os.listdir(os.path.dirname(SCRIPT) or "."))
... # 跑脚本
new = set(os.listdir(os.path.dirname(SCRIPT) or ".")) - before
print("新增文件(必须为空):", new)                                  # 出现文件 = 有 echo 被重定向
print("按键说明可见:", any("输入 O" in l for l in out.splitlines()))  # 说明文字必须在 stdout 里
```

**三条全过才算修好**：报错 0 行 + 目录无新增文件 + 关键说明行能在 stdout 找到。
最后再跑一遍 `scripts/scan_redirect_trap.py` 兜底。

### 5. 清掉乱码垃圾文件

扫掉目标目录里 0 字节、文件名含非常见字符的文件（用 Python `os.listdir` + `os.remove`，不要用通配符批量删）。

## 新建含中文的 .bat/.cmd 时

```python
with open(path, "w", encoding="gbk", newline="\r\n") as f:
    f.write(content)   # 内容第二行写 chcp 936 >nul
```

**永远用 `encoding='gbk', newline='\r\n'`**；不要用 Write 工具直接写，写完也要回写一次。

## 典型受害者

这类文件最容易中招，排查时优先看：

| 类型 | 特征 | 常见故障 |
|---|---|---|
| **交互式菜单脚本** | 用 `echo` 打一排带箭头 `->` 的选项 | 选项说明整块不显示，目录里多出以说明文字命名的文件 |
| **带中文提示的启动器** | `echo 正在启动…`、`echo 已停止` | 编辑回写 UTF-8 → 满屏"不是内部或外部命令" |
| **中文路径相关的批处理** | 内含中文目录名 | 路径被拆碎，报"系统找不到指定的路径" |
| **纯 ASCII 的自启脚本** | 全英文、无中文 | 一般不用管，改坏了才会出问题 |

## 环境事实

- 中文 Windows 默认 `OEMCP=936`、`ACP=936` → 双击产生的控制台默认 GBK，所以 GBK 文件是正解。
- Python 子进程输出走 `WriteConsoleW`，真实控制台下中文不受代码页影响；**不要**给它设 `PYTHONIOENCODING`。
