# Agent Skills Collection

> A set of production-tested Agent Skills for document engineering, Windows tooling, local usage auditing, and strategic decision analysis — written in the SKILL.md format used by coding agents.

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Five self-contained skills, each with a `SKILL.md` instruction file plus supporting scripts, references, and examples. They are designed for agent runtimes that load skill instructions on demand (WorkBuddy, Claude Code, Codex CLI, and similar SKILL.md-compatible agents).

## Skills

| Skill | Category | What it does |
|---|---|---|
| [**stakeholder-war-room**](skills/stakeholder-war-room/) | Strategic analysis | Red-team review of business plans, deals, and negotiations. Maps stakeholders by incentives, power, veto rights, and BATNA; steelmans first, then attacks load-bearing assumptions; outputs conflict matrices, kill criteria, low-cost tests, incentive redesign, and a go/no-go decision. Six modes including Investor IC, Procurement, Regulatory/Clinical, and Negotiation War Room. |
| [**image-pdf-to-editable-pptx**](skills/image-pdf-to-editable-pptx/) | Document engineering | Converts image-only PDFs (no text layer) into fully editable PPTX — extracts page images, OCRs to structured JSON, rebuilds native editable shapes and text. |
| [**image-pdf-to-embed-svg**](skills/image-pdf-to-embed-svg/) | Document engineering | Converts image-only PDFs into fidelity-preserving, scalable SVG with embedded lossless originals. |
| [**token-usage-audit**](skills/token-usage-audit/) | Local auditing | Reconstructs real token consumption for local AI coding tools from their on-disk session logs — totals, per-model, per-day. Standard library only, nothing leaves the machine. Useful for checking whether a vendor dashboard or a third-party tracker is telling the truth. |
| [**win-bat-encoding-guard**](skills/win-bat-encoding-guard/) | Windows tooling | Detects and repairs Chinese-text mojibake in `.bat`/`.cmd` files, plus common `cmd` vs `bash` parsing traps (redirection, encoding, character splitting). Includes recursive scanners and hardening scripts. |

## The flagship: stakeholder-war-room

This is the most substantive skill in the collection. It turns "is this plan beautiful?" into "why would each party support, block, route around, or exit it — and how do we redesign it so supporting is worth it?"

**Structure** (9 files):

```
stakeholder-war-room/
├── SKILL.md                      # 8-step workflow, 6 modes, operating principles
├── README.md
├── agents/openai.yaml            # agent runtime manifest
├── references/
│   ├── stakeholder-roles.md      # role-modeling guide with omission checks
│   ├── cn-data-element-roles.md  # sector-specific role library (public data / healthcare)
│   ├── challenge-framework.md    # steelman → challenge → kill criteria → redesign → ranking
│   └── output-template.md        # mode-aware deliverable template
└── examples/
    ├── medical-ai.md             # full worked example (fictional)
    └── negotiation.md            # assumption-driven negotiation example (fictional)
```

**Eight-step workflow**: stakeholder map → incentives and power → per-role challenge → cross-role conflict matrix → load-bearing assumptions and tests → second-order game theory → redesign → ranking and decision.

**Design principles**:

- Separate **[F] sourced facts / [U] user claims / [A] analytical assumptions / [H] hypotheses** — user claims are not automatically verified facts.
- Steelman before attacking. Preserve valid strengths and counter-evidence; never manufacture objections.
- Treat the counterparty's interests and BATNA as models to validate, not as inferences from job titles.
- Give kill criteria, minimum-cost tests, and how results would change the decision — not just criticism.
- All examples are explicitly fictional. No real client, organization, or deal data is included.

## Format

Each skill follows the `SKILL.md` convention: YAML frontmatter (`name`, `description`) plus markdown instructions that an agent loads when the skill is triggered. Supporting files live in `references/`, `scripts/`, and `examples/` and are read only as needed. No runtime dependencies beyond Python 3 standard library for the script-based skills.

## Language

Skill instructions are primarily Chinese (the author's working language), with English summaries in this README and in several reference files. The conceptual frameworks are language-independent.

## License

MIT — see [LICENSE](LICENSE).
