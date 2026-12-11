# Stakeholder War Room

可复用 Agent Skill：从多利益相关方立场审视商业计划、创业方案、企业采购、医疗 AI 与合作谈判。它把批评转成有来源的风险判断、可观测的退出条件和可验证的利益重设计。

## 文件结构

```text
stakeholder-war-room/
├── SKILL.md
├── agents/openai.yaml
├── references/
│   ├── stakeholder-roles.md
│   ├── cn-data-element-roles.md
│   ├── challenge-framework.md
│   └── output-template.md
├── examples/
│   ├── medical-ai.md
│   └── negotiation.md
└── README.md
```

`SKILL.md` 使用标准 YAML frontmatter，包含 `name` 与 `description`。引用均为包内相对路径。`agents/openai.yaml` 是 Codex 可选界面元数据；其他兼容 Agent Skills 的工具可使用核心目录。无脚本、无外部依赖、无必需账号或联网要求。

`references/cn-data-element-roles.md` 为中国数据要素与医疗数据场景的角色库补充（数交所、卫健委、伦理委员会、数据出口、确权与入表相关方等），其他场景可忽略，不影响主流程。

## 使用与安装

1. 解压 ZIP，保留完整 `stakeholder-war-room` 文件夹，不要只复制 `SKILL.md`。
2. 在 Codex 中，可把文件夹放入 `$CODEX_HOME/skills/`；未设置该变量时使用 `~/.codex/skills/`。Windows 默认对应 `%USERPROFILE%\.codex\skills\stakeholder-war-room\SKILL.md`。若已有同名技能，先备份再替换。
3. 重新打开会话；如尚未发现技能，重启应用后调用 `$stakeholder-war-room`。其他 Agent Skills 宿主请使用其技能加载目录。
4. 也可在当前会话提供解压目录路径，明确要求读取其 `SKILL.md` 并按指引分析。这不等于完成持久安装。

本文件包的交付不包含自动安装，也不会修改个人配置。

## 直接可用的提示词

### 最快开始

```text
使用 $stakeholder-war-room，Quick Scan 模式。
方案：[粘贴方案]
现在要决定：[是否投入/卖给谁/是否签约等]
请先 steelman，再找前三个承重风险。
一次只在必要时问一个问题；信息不足做显式假设继续。
```

### 董事会 / 投委会

```text
使用 $stakeholder-war-room，Boardroom 模式，叠加 Investor IC。
我们要决定未来六个月是否投入这个方案：[材料]
已知约束：[预算、时间、团队、不能改变的条件]
请区分用户陈述与已验证事实，给出各方否决机制、冲突矩阵、
退出条件、最便宜的有效测试和分阶段资源承诺。
```

### 医疗 AI / 企业采购

```text
使用 $stakeholder-war-room，Regulatory/Clinical 模式。
预期用途：[例如出院记录草稿，不自动提交、不提供诊疗建议]
地区与阶段：[地区；概念/离线验证/试点/生产]
购买和使用流程：[已知信息]
请重点检查医院、临床人员、患者、IT和质量团队之间的成本与责任错配。
未知适用要求请列为待核实，不把假设写成合规结论。
```

### 合作谈判

```text
使用 $stakeholder-war-room，Negotiation War Room 模式。
对方提议：[价格、分成、排他、交付、数据等条款]
我方目标与替代方案：[已知信息]
请用区间假设处理对方未知底线，推演二阶反应，
提出可交换的条款组合、条件让步顺序与退出线。
```

## 模式选择

Quick Scan 用于早期快速筛查；Boardroom 用于多方执行与资源决策；Investor IC 聚焦可投性；Customer/Procurement 聚焦购买和采用；Regulatory/Clinical 聚焦用途、证据及责任；Negotiation War Room 聚焦交易和反应。

模式内的角色数量与篇幅是建议，可由用户调整。输出使用 S/E/R/T 四个独立评级，含义见挑战框架；不使用伪精确的总风险分数。

## 案例与质量边界

两个示例均为虚构演示，阈值是提议值，不是行业基准。医疗示例展示全流程，谈判示例展示在底线未知时如何继续。技能可在无联网环境分析已有材料，但不能因此获得真实访谈、临床证据或对方内部信息。

复核时应能从角色 S-ID 追到冲突 C-ID、假设 H-ID 和重设计 D-ID；每个关键测试应明确结果如何改变决策。若只是列了一堆尖锐问题而没有证据路径和改造方案，任务尚未完成。
