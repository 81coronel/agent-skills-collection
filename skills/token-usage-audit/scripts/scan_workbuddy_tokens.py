# -*- coding: utf-8 -*-
"""
复刻 token.daemedia.cn 的统计口径，在本机跑一遍：
数据源 ~/.workbuddy/projects/**/*.jsonl
口径   providerData.rawUsage.{total_tokens,prompt_tokens,completion_tokens,prompt_cache_hit_tokens}
       / providerData.usage.{totalTokens,inputTokens,outputTokens}
       + prompt_tokens_details.{cached_tokens,cached_creation_tokens}
"""
import os, json, glob, collections, datetime

BASE = os.path.join(os.path.expanduser("~"), ".workbuddy", "projects")

tot = dict(tt=0, it=0, ot=0, ch=0, cw=0)
per_model = collections.defaultdict(lambda: dict(tt=0, it=0, ot=0, ch=0, cw=0, n=0))
per_day = collections.defaultdict(int)
per_day_model = collections.defaultdict(lambda: collections.defaultdict(int))
sessions = 0
lines_total = 0
lines_bad = 0
recs_with_usage = 0
recs_no_usage = 0
no_usage_models = collections.Counter()
no_usage_samples = {}
ts_min, ts_max = None, None
files = []

for root, _, fs in os.walk(BASE):
    for f in fs:
        if f.endswith(".jsonl"):
            files.append(os.path.join(root, f))

for fp in files:
    sid = None
    try:
        with open(fp, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                lines_total += 1
                try:
                    o = json.loads(line)
                except Exception:
                    lines_bad += 1
                    continue
                if not isinstance(o, dict):
                    continue
                pd = o.get("providerData")
                if isinstance(pd, dict):
                    ru = pd.get("rawUsage") or {}
                    u = pd.get("usage") or {}
                    if isinstance(ru, dict) and isinstance(u, dict):
                        tt = ru.get("total_tokens") or u.get("totalTokens")
                        if tt:
                            recs_with_usage += 1
                            model = pd.get("model") or pd.get("requestModelId") or pd.get("requestModelName") or "unknown"
                            ptd = ru.get("prompt_tokens_details") or {}
                            ch = ru.get("prompt_cache_hit_tokens")
                            if ch is None:
                                ch = ptd.get("cached_tokens") or 0
                            cw = ptd.get("cached_creation_tokens") or ptd.get("cache_write_tokens") or 0
                            tt = int(tt)
                            it = int(ru.get("prompt_tokens") or u.get("inputTokens") or 0)
                            ot = int(ru.get("completion_tokens") or u.get("outputTokens") or 0)
                            tot["tt"] += tt; tot["it"] += it; tot["ot"] += ot
                            tot["ch"] += int(ch or 0); tot["cw"] += int(cw or 0)
                            m = per_model[model]
                            m["tt"] += tt; m["it"] += it; m["ot"] += ot; m["n"] += 1
                            m["ch"] += int(ch or 0); m["cw"] += int(cw or 0)
                            tsv = o.get("timestamp")
                            d = None
                            if isinstance(tsv, (int, float)):
                                tsv = tsv / 1000 if tsv > 1e11 else tsv
                                d = datetime.datetime.fromtimestamp(tsv).date().isoformat()
                                if ts_min is None or tsv < ts_min: ts_min = tsv
                                if ts_max is None or tsv > ts_max: ts_max = tsv
                            elif isinstance(tsv, str):
                                try:
                                    d = tsv[:10]
                                except Exception:
                                    d = None
                            if d:
                                per_day[d] += tt
                                per_day_model[d][model] += tt
                        else:
                            recs_no_usage += 1
                            mm = pd.get("model") or pd.get("requestModelId") or "unknown"
                            no_usage_models[mm] += 1
                            if mm not in no_usage_samples:
                                no_usage_samples[mm] = json.dumps(pd, ensure_ascii=False)[:400]
                    else:
                        recs_no_usage += 1
                else:
                    recs_no_usage += 1
            sessions += 1
    except Exception:
        pass

print("=" * 78)
print("文件数", len(files), "| 会话(文件)数", sessions)
print("总行数", lines_total, "| JSON 解析失败行", lines_bad)
print("有 usage 的请求记录", recs_with_usage, "| 无 usage 的行", recs_no_usage)
print("=" * 78)
print("合计 token :", f"{tot['tt']:,}")
print("  输入     :", f"{tot['it']:,}")
print("  输出     :", f"{tot['ot']:,}")
print("  缓存命中 :", f"{tot['ch']:,}")
print("  缓存写入 :", f"{tot['cw']:,}")
if ts_min and ts_max:
    print("时间范围   :", datetime.datetime.fromtimestamp(ts_min), "→", datetime.datetime.fromtimestamp(ts_max))
print()
print("=" * 78)
print("按模型（Token 降序）")
print("=" * 78)
print(f"{'模型':<34}{'总token':>14}{'输入':>14}{'输出':>12}{'次数':>8}")
for k, v in sorted(per_model.items(), key=lambda x: -x[1]["tt"]):
    print(f"{k[:33]:<34}{v['tt']:>14,}{v['it']:>14,}{v['ot']:>12,}{v['n']:>8}")

print()
print("=" * 78)
print("按日 token（最近 30 天）")
print("=" * 78)
for d in sorted(per_day)[-30:]:
    print(f"  {d}  {per_day[d]:>14,}")

print()
print("=" * 78)
print("无 usage 字段的模型（会被该工具漏计）")
print("=" * 78)
for k, v in no_usage_models.most_common(20):
    print(f"  {k[:50]:<52}{v:>8} 行")

print()
print("--- 无 usage 样本（前 3 条，看上游是否真没回 usage） ---")
for i, (k, s) in enumerate(list(no_usage_samples.items())[:3]):
    print(f"[{k}] {s}")
    print()

out = dict(
    files=len(files), sessions=sessions, lines=lines_total, bad=lines_bad,
    with_usage=recs_with_usage, without_usage=recs_no_usage,
    total=tot,
    models={k: v for k, v in sorted(per_model.items(), key=lambda x: -x[1]["tt"])},
    per_day=dict(sorted(per_day.items())),
    no_usage_models=dict(no_usage_models.most_common(50)),
)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "local_scan_result.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("\n已写出 local_scan_result.json")
