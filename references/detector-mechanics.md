# Classifier & Attribution Mechanics in Academic Prose

Understanding why formal scholarly writing triggers false-positive synthetic flags requires examining how modern multi-stage prose classifiers score sentences, paragraphs, and full manuscripts.

---

## 1. Sliding-Window Context Classifiers vs. Legacy Perplexity

Modern sequence-level classifiers no longer rely on standalone token perplexity or raw sentence-length burstiness alone. Instead, they evaluate overlapping multi-sentence transformer windows across the manuscript:

- **Context Window Coupling**: A sentence with low intrinsic synthetic probability can still receive a high window probability if it sits between two formulaic transitions or nominalized summary sentences. Conversely, anchoring a paragraph with concrete experimental specifics—sample sizes, numeric breakdowns, control variables, and brief verbatim quotes—pulls neighboring analytical sentences into the human distribution.
- **Cross-Paragraph Boundary Spillover**: Because sliding windows cross paragraph breaks (`\n\n`), introducing a synthetic opener at the start of Paragraph $k+1$ (or removing an explicit human researcher subject in the middle of Paragraph $k$) can elevate synthetic probabilities in **both** Paragraph $k$ and Paragraph $k+1$.

---

## 2. Paragraph-Block Threshold Gating

Block-gated classifiers segment input text by double newlines (`\n\n`) and compute a composite block logit before populating sentence-level highlight arrays:

1. **All-or-Nothing Block Flooding**: When a paragraph's composite score crosses the internal classification threshold, the detector flags nearly every sentence inside that paragraph—including sentences that score `0%` synthetic when tested in isolation.
2. **Breaking the Block Gate**: Lowering a flagged paragraph below the block threshold requires replacing **two** structural features simultaneously:
   - Convert inanimate/abstract grammatical subjects into animate actors or named researchers.
   - Replace symmetric `24–28` word clauses connected by generic conjunctive adverbs (`Furthermore,`, `Consequently,`, `Moreover,`) with asymmetric sentence lengths (`14–18` words paired with `32–45` words) and explicit subordinators (`whereas`, `although`, `since`, `because`).

---

## 3. Resolving `Mixed` Verdicts (`37%–91% Mixed` $\to$ `0% Mixed`)

Document-level `"Mixed"` classifications arise from **bimodal paragraph probability topology**, not from individual word choices:

| Paragraph Probability Profile (`P1 .. P7`) | Typical Document Verdict | Confidence Category |
| :--- | :--- | :--- |
| `[0.001, 0.001, 0.69, 0.73, 0.003, 0.001, 0.90]` | `Mixed` (`40%–91%`) | `Low` ("Uncertain") |
| `[0.001, 0.11, 0.12, 0.18, 0.001, 0.002, 0.90]` | `Mixed` (`35%–45%`) | `Low` ("Uncertain") |
| `[0.001, 0.011, 0.001, 0.000, 0.000, 0.001, 0.90]` | **`Human` (`88%+`), `Mixed 0%`** | **`High`** |
| `[0.001, 0.002, 0.001, 0.000, 0.001, 0.001, 0.01]` | **`Human` (`96%–99%`), `Mixed 0%`** | **`High`** |

### Actionable Rule for `0% Mixed`
- Never leave two interior body paragraphs in the `0.12–0.85` range while surrounding paragraphs sit near `0.001`.
- Audit paragraph probabilities sequentially from `P1` through `P_{n-1}`. Driving every introduction and body paragraph below `0.02` (`2%`) eliminates bimodal variance, collapses `Mixed` to **`0%`**, and upgrades document confidence to **`High`**.

---

## 4. Leave-One-Out Attribution & Within-Class Min-Max Highlighting

Advanced sentence-breakdown views compute a signed marginal attribution score $v_i$ (leave-one-out / SHAP-style logit delta) for each sentence segment $i$:

- $v_i \le 0 \implies$ **Human designation** (rendered as white or mint-green shading proportional to $|v_i|$).
- $v_i > 0 \implies$ **Synthetic designation** (rendered across three discrete yellow/amber tiers based on normalized `alpha`).

### Within-Class Min-Max Normalization Law
For all positive-attribution segments $\{i : v_i > 0\}$ in a document, visual intensity $\alpha_i$ is min-max normalized onto a quantized `[0.0068, 0.7950]` scale:

$$\alpha_i \approx 0.0068 + 0.00788 \times \text{round}\!\left(100 \times \frac{v_i - v_{\min}}{v_{\max} - v_{\min}}\right)$$

Visual highlight tiers map directly to $\alpha_i$:
1. **Pale Cream (`#FDEFD5`)**: $0 < \alpha_i < 0.40$ (*Low impact*)
2. **Medium Warm Yellow (`#FBE3B4`)**: $0.40 \le \alpha_i < 0.65$ (*Medium impact*)
3. **Dark Amber (`#F0C05C`)**: $\alpha_i \ge 0.65$ (*High impact*)

### The Min-Max Flattening Paradox (Critical!)
For the single highest-attribution sentence $i^* = \arg\max_i v_i$, the fraction $\frac{v_{\max} - v_{\min}}{v_{\max} - v_{\min}}$ equals $1.00$ identically ($\alpha_{i^*} \approx 0.795 \ge 0.65$) whenever at least two distinct positive-attribution sentences exist in the document.

- **What goes wrong during naive editing**: Suppose an essay already achieves `88% Human / 0% Mixed` with **only `1` Dark Amber sentence** ($v_{(1)} = +0.145$) and five mild sentences clustered around $v_{(2..6)} \in [+0.052, +0.060]$ (all Pale Cream because $0.060 / 0.145 < 0.42$). If an editor rewrites *only* $v_{(1)}$ so it turns green, the new maximum drops to $v_{\max} = +0.060$. Under min-max rescaling, **all five sentences in $[+0.052, +0.060]$ rescale simultaneously to $\alpha \in [0.68, 0.80]$, multiplying Dark Amber sentences from `1` to `5`!**
- **Correct Highlight-Minimization Strategy**:
  1. Maximize the share of sentences with $v_i \le 0$ (`60%+` green/white across the manuscript).
  2. Lower the runner-up cluster $v_{(2..k)}$ **first** so that $v_{(2)} < 0.75 \, v_{(1)}$, confining `High impact` (`#F0C05C`) strictly to the theoretical `1`-sentence floor while keeping `6` out of `7` paragraphs completely free of Dark Amber.

---

## 5. Stopword-Collapsed N-Gram Vocabulary Scanners

Dedicated AI-vocabulary sub-scanners strip common stopwords (`not`, `a`, `an`, `the`, `very`, `quite`) before matching n-grams against high-ratio synthetic phrase tables:

- Example: Writing `"does not automatically"` collapses internally to the bigram **`"does automatically"`** (`ai_to_human_ratio > 5.7`), triggering an AI-vocabulary flag even when every individual word looks ordinary.
- Similarly, `"plays a vital role"` collapses to `"plays vital role"`, and `"serves as a clear reminder"` collapses to `"serves reminder"`.
- **Fix**: Replace auxiliary + adverbial intensifier templates with direct lexical verbs (`"rarely brings"`, `"shapes"`, `"illustrates"`, `"limits"`).

---

## 6. Tokenizer Sentence-Boundary Splits

Automated sentence splitters frequently break a single grammatical sentence into two fragments when encountering period-terminated abbreviations followed by a space and opening parenthesis or capital letter:
- `Patel et al. (2021) conducted...` $\to$ Fragment A: `"Patel et al."` + Fragment B: `"(2021) conducted..."`
- `...commuters (34%; Cervero, 2013, pp. 214–215).` $\to$ splits at `pp.` into `"214–215)."`

When an abbreviation fragment lands inside a high-probability window, it inflates raw segment counts. Keep citations accurate to style rules, and avoid stacking multiple mid-sentence `et al. (Year)` splits inside short 5–6 sentence conclusions.
