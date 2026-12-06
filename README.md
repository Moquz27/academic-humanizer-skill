# Academic Humanizer Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Skill Spec](https://img.shields.io/badge/Skill-SKILL.md%201.0-success.svg)](./SKILL.md)
[![Linter](https://img.shields.io/badge/CLI%20Linter-Python%203%20%7C%20PowerShell-informational.svg)](./scripts/)
[![Style](https://img.shields.io/badge/Citations-APA%207th%20%7C%20IEEE%20%7C%20Chicago-purple.svg)](./references/scholarly-integrity-apa7.md)

**Academic Humanizer Skill** is a precision editorial workflow, technical reference suite, and deterministic CLI linter for scholarly writing. It transforms stiff, template-bound academic drafts—essays, literature reviews, journal manuscripts, theses, peer-review rebuttals, and grant proposals—into natural, publication-grade prose while preserving **100% of empirical claims, statistics, quotations, and citations**.

Unlike generic text rewriters that flatten scholarly precision or introduce casual filler, this skill targets the structural, syntactic, and topological root causes of synthetic-sounding academic prose while enforcing university and journal style rubrics.

---

## Key Capabilities

| Layer | What It Solves | Reference |
| :--- | :--- | :--- |
| **1. Syntactic Reconstruction** | Replaces nominalized/gerund subjects with animate actors and named researchers; breaks uniform `24–28`w sentence cadence; eliminates em-dashes, prose colons, and participial-tail stacks (`, noting/observing that` capped at `<= 3` per `2,000`w). | [syntactic-engineering.md](./references/syntactic-engineering.md) |
| **2. Paragraph Topology & `0% Mixed` Calibration** | Eliminates bimodal `[Human, Synthetic, Human, Synthetic]` paragraph profiles and cross-paragraph window spillover that trigger `"Mixed"` classifications; de-templates formulaic conclusion paragraphs. | [detector-mechanics.md](./references/detector-mechanics.md) |
| **3. Highlight Distribution Control** | Accounts for within-class Min-Max leave-one-out attribution scaling to prevent the *Flattening Paradox* (where editing a single top sentence promotes `4–5` tied runners-up into high-intensity amber highlights) and clears stopword-collapsed synthetic bigrams. | [detector-mechanics.md](./references/detector-mechanics.md) |
| **4. Scholarly & APA 7th Integrity** | Prevents source-attribution drift, chronological participial tangles, and dangling modifiers; enforces APA 7th Sec. 8.16 narrative year rules, `(Primary, Year, as cited in Secondary, Year)`, `(see also ...)` scoping, and strict US vs. UK dialect consistency. | [scholarly-integrity-apa7.md](./references/scholarly-integrity-apa7.md) |
| **5. Deterministic CLI Auditing** | Zero-dependency Python 3 and PowerShell linters verify dialect purity, synthetic lexicons/bigrams, phrasal verbs, punctuation ratios, sentence-length CV, and alphabetical parenthetical citations (`exit code 0` / `1`). | [scripts/](./scripts/) |

---

## Architecture & Workflow

```mermaid
flowchart LR
    A["Input Draft + Source Texts"] --> B["Stage 1: Baseline CLI Audit & Fact Lock"]
    B --> C["Stage 2: Subject & Cadence Reconstruction"]
    C --> D["Stage 3: Paragraph Topology & Highlight Calibration"]
    D --> E["Stage 4: Attribution, Dialect & APA 7th Verification"]
    E --> F["Verified Manuscript (Exit Code 0)"]
```

### Why Standard Edits Fail on Academic Manuscripts
1. **Paragraph-Block Thresholding**: Block-gated classifiers evaluate `\n\n` paragraphs holistically; if nominalized subjects and uniform clause lengths push a block past its internal threshold, every sentence inside that paragraph is flagged—even sentences that score cleanly in isolation.
2. **Bimodal `Mixed` Verdicts**: Alternating clean empirical paragraphs with ungrounded transitional or summary paragraphs produces high inter-paragraph variance, triggering `"Mixed"` verdicts rather than `"Human"`. Driving all contiguous body paragraphs below `2%` synthetic probability collapses `Mixed` to `0%`.
3. **Within-Class Min-Max Rescaling**: Sentence-breakdown views normalize positive marginal attributions ($v_i > 0$) between $v_{\min}$ and $v_{\max}$ across the document. Lowering the runner-up cluster before touching an isolated maximum prevents promoting multiple tied sentences into top-tier amber highlights simultaneously.
4. **Mechanical Reporting Loops**: Replacing every sentence with `"Author (Year) verb-ed..., noting that..."` creates repetitive syntax and falsely attributes the writer's own synthesis to cited scholars.

---

## Installation

### Antigravity
Clone into your workspace `.agents/skills/` directory (project-scoped) or global `~/.gemini/config/skills/` directory:

```bash
git clone https://github.com/Moquz27/academic-humanizer-skill.git .agents/skills/academic-humanizer-skill
```

### Claude Code
Install directly into `.claude/skills/` (project) or `~/.claude/skills/` (user):

```bash
git clone https://github.com/Moquz27/academic-humanizer-skill.git ~/.claude/skills/academic-humanizer-skill
```

### Cursor / Codex / OpenCode
Copy or symlink [`SKILL.md`](./SKILL.md) and [`references/`](./references/) into your workspace agent skills or rules folder (`.agents/skills/academic-humanizer-skill/` or `.cursor/rules/`).

---

## Standalone CLI Linter

Run the deterministic prose auditor before and after editing any manuscript to enforce dialect consistency, register rules, punctuation bounds, and synthetic-phrase removal.

### Python 3 (Cross-Platform, Zero Dependencies)
```bash
# Audit an American English third-person essay (1,700–2,500 words)
python scripts/audit_academic_prose.py path/to/manuscript.txt --dialect us --min-words 1700 --max-words 2500

# Audit a British English empirical paper where authorial "we" is permitted
python scripts/audit_academic_prose.py path/to/paper.md --dialect uk --allow-we

# Emit machine-readable JSON diagnostics
python scripts/audit_academic_prose.py path/to/manuscript.txt --json
```

### Windows PowerShell 5.1+ / PowerShell 7+
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\audit_academic_prose.ps1 `
  -FilePath .\manuscript.txt `
  -Dialect US `
  -MinWords 1700 `
  -MaxWords 2500
```

### Sample Output
```text
=== ACADEMIC PROSE AUDIT: examples/clean_sample.txt ===
Words: 2253 | Chars: 14979 | Paragraphs: 7 | Sentences: 60 (mean=37.5w, SD=11.4w, CV=0.30)
Clause semicolons: 3 | Prose colons: 0 | Participial tails: 2
AUDIT PASSED (0 errors).
```

### CLI Options

| Flag (Python / PowerShell) | Default | Description |
| :--- | :--- | :--- |
| `--dialect us\|uk` / `-Dialect US\|UK` | `us` / `US` | Enforces 100% American or British spelling and lexical choices across 40+ pairs. |
| `--allow-we` / `-AllowWe` | `false` | Permits first-person plural (`we`, `our`, `us`) for empirical primary-research papers while still blocking `I` and `you`. |
| `--min-words N` / `-MinWords N` | `0` | Fails with exit code `1` if total word count falls below `N`. |
| `--max-words N` / `-MaxWords N` | `0` | Fails with exit code `1` if total word count exceeds `N`. |
| `--json` *(Python)* | `false` | Outputs structured JSON statistics, warnings, and hard errors for CI/agent pipelines. |

---

## Repository Layout

```text
academic-humanizer-skill/
├── SKILL.md                                # Agent skill entrypoint & 4-stage runbook
├── README.md                               # Documentation, installation, and CLI guide
├── LICENSE                                 # MIT License
├── .claude-plugin/
│   └── plugin.json                         # Plugin manifest
├── references/
│   ├── detector-mechanics.md               # Window coupling, block gating, 0% Mixed topology & Min-Max highlight math
│   ├── syntactic-engineering.md            # Subject selection, cadence variance, semicolon rules & conclusion design
│   └── scholarly-integrity-apa7.md         # Attribution scoping, APA 7th Sec. 8.16, verb calibration & US/UK lexicons
├── scripts/
│   ├── audit_academic_prose.py             # Zero-dependency Python 3 CLI prose auditor
│   └── audit_academic_prose.ps1            # Native PowerShell CLI prose auditor
└── examples/
    └── before-after-walkthrough.md         # Annotated scholarly before/after rewrites
```

---

## Editorial Non-Negotiables

1. **Zero Fabricated Scholarship**: Never invent citations, secondary attributions, sample sizes, $p$-values, or page numbers.
2. **Exact Claim-to-Evidence Calibration**: Keep correlational verbs for observational designs and causal verbs strictly for experimental manipulations.
3. **Preserved Discipline Structure**: Retain section structure, paragraph count, technical terminology, and every required thesis pillar.
4. **Verifiable Clean Exit**: Every edited manuscript must pass `audit_academic_prose` with `0` hard errors before completion.

---

## License

Released under the [MIT License](./LICENSE).
