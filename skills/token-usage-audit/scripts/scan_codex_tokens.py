# -*- coding: utf-8 -*-
"""统计 Codex（~/.codex/sessions/**/rollout-*.jsonl）的 token 用量。
数据源：payload.type == 'token_count' 事件里的 last_token_usage（增量）与 total_token_usage（会话内累计）。
两种口径都算，互相校验。
"""
import os, json, glob, collections

SESS = glob.glob(os.path.join(os.path.expanduser("~"), ".codex", "sessions", "**", "rollout-*.jsonl"), recursive=True)

inc = collections.Counter()          # 增量累加
fin = collections.Counter()          # 每会话末次累计相加
per_day = collections.defaultdict(int)
per_day_model = collections.defaultdict(lambda: collections.defaultdict(int))
n_ev = 0
n_files = 0
sessions_detail = []

KEYS = ("total_tokens", "input_tokens", "output_tokens", "cached_input_tokens", "cache_write_input_tokens")

for fp in SESS:
    n_files += 1
    last_tot = None
    day_sum = collections.Counter()
    model = "unknown"
    try:
        with open(fp, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if "token_count" not in line:
                    continue
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                p = o.get("payload") or {}
                if p.get("type") != "token_count":
                    continue
                n_ev += 1
                info = p.get("info") or {}
                r = info.get("last_token_usage") or {}
                c = info.get("total_token_usage") or {}
                model = info.get("model") or p.get("model") or model
                if c:
                    last_tot = c
                if r:
                    for k in KEYS:
                        inc[k] += int(r.get(k) or 0)
                    d = (o.get("timestamp") or "")[:10]
                    if d:
                        per_day[d] += int(r.get("total_tokens") or 0)
                        per_day_model[d]["codex"] += int(r.get("total_tokens") or 0)
    except Exception as e:
        pass
    if last_tot:
        for k in KEYS:
            fin[k] += int(last_tot.get(k) or 0)
    if last_tot or True:
        sessions_detail.append((os.path.basename(fp), dict(last_tot or {})))

print("=" * 76)
print("Codex 侧统计：%d 个 rollout 会话，token_count 事件 %d 条" % (n_files, n_ev))
print("=" * 76)
for tag, c in (("口径A 增量累加 last_token_usage", inc), ("口径B 会话末累计 total_token_usage", fin)):
    print(tag)
    for k in KEYS:
        print("   %-26s %18s" % (k, f"{c.get(k, 0):,}"))
    print()
print("按日（口径A，最近 25 天）")
for d in sorted(per_day)[-25:]:
    print("   %s  %16s" % (d, f"{per_day[d]:,}"))

out = dict(n_files=n_files, n_events=n_ev, incremental=dict(inc), final=dict(fin),
           per_day=dict(sorted(per_day.items())))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "codex_usage.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("\n已写出 codex_usage.json")
