---
name: academic-humanizer-skill
version: 1.0.0
description: >-
  Rewrite and audit academic prose (essays, journal manuscripts, literature reviews, theses,
  rebuttals, and grant proposals) so it reads with authentic scholarly voice, passes strict
  stylistic and citation rubrics, eliminates synthetic AI writing signatures, resolves Mixed-class
  paragraph topology, and minimizes sentence-level highlight concentration without altering
  empirical facts, statistics, or citations.
license: MIT
compatibility: claude-code antigravity cursor codex opencode
allowed-tools: [Read, Write, Edit, Grep, Glob, Bash]
---

# Academic Humanizer Skill

Refine scholarly prose so that it reads like rigorous, human-authored academic writing rather than machine-generated filler. Every empirical claim, statistic, quotation, and citation must remain faithful to its source material while synthetic framing, uniform clause rhythm, nominalized abstraction, and attribution drift are systematically eliminated.

---

## When to Activate

Use this skill whenever editing, rewriting, auditing, or polishing:
- **Explanatory & argumentative university essays**
- **Journal manuscripts, literature reviews, and discussion sections**
- **Theses, dissertations, and peer-review rebuttals**
- **Research & fellowship proposals** (NSF, NIH, ERC, foundation grants — preserve forward-looking feasibility framing where appropriate; see [scholarly-integrity-apa7.md](./references/scholarly-integrity-apa7.md))

Do **not** casualize scholarly prose with slang, humor, conversational asides, or invented personal anecdotes. Authentic academic writing achieves human texture through **concrete grammatical subjects, grounded empirical specifics, asymmetric sentence cadence, and disciplined source attribution**.

---

## Four-Stage Workflow

### Stage 1 — Baseline Diagnostic & Source Lock
1. Identify the document genre, word-count window, required dialect (`US` or `UK` English), pronoun policy (strict third-person vs. author-empirical `"we"`), and citation standard (e.g., APA 7th, IEEE, Chicago).
2. Lock every verifiable anchor in the draft: sample sizes ($N$), percentages, monetary values, study numbers, page numbers (`p.` / `pp.`), and verbatim quotations. **Never fabricate a quote, page locator, statistic, or secondary citation.**
3. Run the automated prose linter before editing to establish baseline violations:
   - Python 3: `python scripts/audit_academic_prose.py <file> --dialect us`
   - PowerShell: `powershell -ExecutionPolicy Bypass -File scripts/audit_academic_prose.ps1 -FilePath <file> -Dialect US`

### Stage 2 — Structural & Syntactic Reconstruction
Apply the rules in [syntactic-engineering.md](./references/syntactic-engineering.md) paragraph by paragraph:
1. **Promote Concrete Human & Researcher Subjects**:
   - Replace abstract inanimate or gerund subjects (*"Resource allocation across departments determines..."*, *"Implementing flexible schedules reduces..."*) with animate agents or named scholars (*"Department managers who shift budgets..."*, *"Bloom et al. (2015) found that employees working hybrid schedules..."*).
2. **Ground Claims in Empirical Anchors**:
   - Pair conceptual claims with concrete experimental details (sample composition, task stimuli, control variables, percentage splits, and concise `2–6` word verbatim quotes with page numbers).
3. **Break Clause-Length Monotony**:
   - Avoid uniform `22–28` word sentences. Mix crisp `13–18` word methodological or transitional sentences with `30–45` word compound-complex evidentiary sentences connected by explicit logical subordinators (`whereas`, `although`, `because`, `since`) or `2–4` genuine independent-clause semicolons (`;`) across a `2,000`-word manuscript.
4. **Eliminate Synthetic Framing & Punctuation Tells**:
   - Remove em-dashes (`—`), structural prose colons (`:`) outside citations, `"not X, but Y"` stage-setting contrasts, triadic adjective chains, and mechanical sentence-initial adverbs (`Furthermore,`, `Consequently,`, `Moreover,`, `Notably,`, `Crucially,`).
   - Purge stock lexical items and **stopword-collapsed bigrams** (e.g., `"does [not] automatically"`, `"plays a [crucial/vital] role"`, `"serves as a testament"`, `"delve"`, `"underscore"`, `"pivotal"`, `"tapestry"`, `"multifaceted"`, `"foster"`, `"garner"`).
5. **Cap Participial Commentary Tails**:
   - Never turn every sentence into `"Author (Year) verb-ed..., noting/observing/highlighting that..."`. Restrict trailing `, noting/observing that` clauses to **at most `2–3` occurrences per `2,000` words**.

### Stage 3 — Paragraph Topology & Highlight Calibration
Apply the classifier boundary mechanics documented in [detector-mechanics.md](./references/detector-mechanics.md):
1. **Eliminate `Mixed` Classification via Contiguous Paragraph Uniformity**:
   - Document-level `"Mixed"` verdicts are triggered when paragraph-level synthetic probabilities alternate across the essay (e.g., `[Human, Human, Synthetic, Synthetic, Human, Synthetic]`) or when mid-essay edits spill across sliding-window paragraph boundaries.
   - Ensure every introduction and body paragraph maintains dense empirical grounding and animate-subject syntax so all body paragraphs sit uniformly near zero synthetic probability.
2. **De-Template the Conclusion Paragraph**:
   - Never open a conclusion with a single-sentence `5`-verb parallel recap of the thesis, and never close with a generic gerund uplift (*"Ultimately, prioritizing X fosters lasting well-being..."*).
   - Split thesis synthesis across two distinct sentences with varied clause structure, ground practical boundary conditions in concrete actors and page-cited literature, and tie the final sentence back to the opening hook under a named scholarly subject.
3. **Respect Within-Class Min-Max Highlight Scaling (Avoid the Flattening Paradox)**:
   - Sentence-level highlight intensity in modern leave-one-out attribution engines scales positive attributions ($v_i > 0$) linearly from $v_{\min}$ to $v_{\max}$ across the document.
   - If a document already scores strongly Human (`> 85% Human`, `0% Mixed`) with a single isolated high-attribution sentence ($v_{(1)}$) well separated from runners-up ($v_{(2)} < 0.78 \, v_{(1)}$), rewriting *only* $v_{(1)}$ without lowering $v_{(2..5)}$ lowers the normalization ceiling $v_{\max}$ onto a plateau of `4–5` tied sentences—promoting **all `4–5` sentences simultaneously** into top-tier amber highlights. When reducing highlights, lower the runner-up cluster first or keep a clean separation gap; see [detector-mechanics.md](./references/detector-mechanics.md).
4. **Avoid Mid-Sentence Abbreviation Splits**:
   - Narrative citations like `Author et al. (2020)` (period + space + parenthesis) can split a single grammatical sentence into two fragments inside automated tokenizers. Where sentence-boundary stability matters, prefer parenthetical `(Author et al., 2020)` (comma immediately after `al.`) after introducing the study, while respecting APA 7th narrative rules.

### Stage 4 — Scholarly Attribution, Dialect, & Rubric Verification
Enforce every item in [scholarly-integrity-apa7.md](./references/scholarly-integrity-apa7.md):
1. **Strict Attribution Boundaries**:
   - Never attach your own synthesis, a later study's example, or a downstream causal claim to an earlier cited author via a participial tail.
   - Cite indirect sources strictly as `(Primary, Year, as cited in Secondary, Year)` and list only the secondary source read in the reference list.
   - When a general premise draws on two papers but the concrete example belongs solely to the primary narrative author, scope the second source to the premise clause: `Author A (2019) noted that intentions matter (see also Author B, 2016), as buyers who...`
   - Follow APA 7th Sec. 8.16: once an author is cited narratively with `(Year)` in a paragraph, omit `(Year)` on subsequent **narrative** mentions in that same paragraph, while retaining the year inside parenthetical citations.
2. **Register, Collocations, & Dialect Consistency**:
   - Zero phrasal verbs (`check if` $\to$ `examine whether`; `point out` $\to$ `indicate`; `find out` $\to$ `determine`), zero informal `"like"` for examples (use `"such as"`), comma before every contrastive `, whereas`, and zero US/UK spelling or lexical mixing (`prioritize`/`prioritise`, `favorable`/`favourable`, `travelers`/`travellers`, `vacation`/`holiday`, `waiting lines`/`queues`).
3. **Final Automated Audit**:
   - Re-run [audit_academic_prose.py](./scripts/audit_academic_prose.py) or [audit_academic_prose.ps1](./scripts/audit_academic_prose.ps1) and verify **`exit code 0`** (`0` errors) before delivering the finished manuscript.

---

## Reference Manuals & Examples

- **[Detector & Attribution Mechanics](./references/detector-mechanics.md)** — Sliding-window transformers, paragraph-block gating, `Mixed`-class topology, SHAP Min-Max highlight math, and stopword-collapsed n-grams.
- **[Syntactic & Rhetorical Engineering](./references/syntactic-engineering.md)** — Subject-selection rules, cadence diversity, semicolon architecture, transition design, and conclusion construction.
- **[Scholarly Integrity & APA 7th Guide](./references/scholarly-integrity-apa7.md)** — Source-scoping rules, narrative vs. parenthetical APA 7th rules, claim-to-evidence calibration, and US/UK lexical tables.
- **[Before & After Walkthrough](./examples/before-after-walkthrough.md)** — Annotated transformations of synthetic academic paragraphs into natural, rubric-compliant prose.
