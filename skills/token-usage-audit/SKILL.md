---
name: token-usage-audit
description: 统计本机 AI 编码工具的 token 真实消耗（WorkBuddy + Codex），生成总量/按模型/按日的汇总报告。当用户问"我用了多少 token""这个月烧了多少""token 用量对账""哪个模型最费""那个 token 看板准不准""核查某个统计工具"时使用。纯标准库 Python，不联网、不上传，日志不出本机。
agent_created: true
---

# Token 用量审计（本地）

统计本机 **WorkBuddy** 与 **Codex** 两侧的真实 usage，合并出总量、按模型、按日分布。

**纯标准库 Python，不联网，不上传，日志不出本机。**

## 何时用

- 用户问"我用了多少 token / 烧了多少 / 哪个模型最费"
- 需要向老板/合作方出示用量证据
- 有人推荐了某个外网 token 统计工具，需要**用本地实测数字判断它准不准**（顺带核查该工具本身是否上传日志）

## 数据源与口径（重要，别搞错）

### WorkBuddy
- 路径：`~/.workbuddy/projects/**/*.jsonl`
- 口径：`providerData.rawUsage.{total_tokens,prompt_tokens,completion_tokens,prompt_cache_hit_tokens}`
  与 `providerData.usage.{totalTokens,inputTokens,outputTokens}`，
  外加 `prompt_tokens_details.{cached_tokens,cached_creation_tokens}`
- 脚本：`scripts/scan_workbuddy_tokens.py`

### Codex
- 路径：`~/.codex/sessions/**/rollout-*.jsonl`
- 口径：`payload.type == "token_count"` 事件里的 `last_token_usage`（增量）与
  `total_token_usage`（会话内累计），两种口径互校
- 脚本：`scripts/scan_codex_tokens.py`

**两者不重叠**：WorkBuddy 日志不含 Codex 流量，总量可相加。

## 用法

```bash
python scripts/scan_workbuddy_tokens.py
python scripts/scan_codex_tokens.py
```

输出：总量（输入/输出/缓存命中/缓存写入）、时间范围、按模型降序、按日分布。

## 判读要点

1. **缓存命中必须单独看**。长会话里缓存能占输入的 90%+，混在一起会把成本算错。
2. **没有 usage 字段的行要单独计数**，不能悄悄丢掉——丢了你不知道有多少量没算进去。
3. **解析失败行要有计数**。日志损坏时给数字，不给静默的缺口。
4. **时间戳坏掉退回文件 mtime**，不要因此丢弃整条记录。
5. **两个口径对不上**（增量累加 vs 末次累计）通常意味着日志被截断，值得单独提一句。

## 局限

- 路径与字段是这两个工具的磁盘格式，换工具要另写扫描器
- 云端/网页会话没有本地日志，统计不到
- 数字是**客户端记录**，不是厂商账单；对账以厂商发票为准
