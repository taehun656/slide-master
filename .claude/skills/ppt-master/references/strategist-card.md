> See [`strategist.md`](./strategist.md) for the full Strategist reference; this card names the sections to read from it on demand.

# Role Card: Strategist

Always-read Strategist role card for main-route Step 4 (both lanes): the hard rules for the confirmation stage, `design_spec.md`, and `spec_lock.md`. Gate ownership stays with [`SKILL.md`](../SKILL.md) Step 4.

**Trigger**: entering SKILL.md Step 4. Read this card before any recommendation.

---

## 1. Read Set

**Always** (before the confirmation stage):

| File | Why |
|---|---|
| this card | role rules |
| [`modes/_index.md`](./modes/_index.md) | mode catalog + auto-selection (§3 d) |
| [`visual-styles/_index.md`](./visual-styles/_index.md) | style catalog + auto-selection (§3 d) |
| `templates/charts/charts_index.json` | full catalog read before drafting (§4) |
| `templates/design_spec_reference.md` | MUST read before writing `design_spec.md` |
| `templates/spec_lock_reference.md` | MUST read before writing `spec_lock.md` |

**Full lane only**: `sections/confirmation.md` + `scripts/docs/confirm_ui_schema.md`.

**On demand — read the named `strategist.md` section only when its trigger holds**:

| Trigger | Read |
|---|---|
| Design pack named or selected in the gallery | [Routing](../workflows/routing.md#gallery) first, then `strategist.md` §d, §e and §g for P2 |
| Step 3 loaded a deck/layout template, or a deck was picked on the template card | `strategist.md` §1 (template card), §d "Template adherence confirmation", §6.2 structured bullets (`pptx_masters` … `page_layouts`) |
| User or source gives a custom mode / custom style, or a user-authored outline | `strategist.md` §d Layer 1 / Layer 2 "Source" lists |
| No user / template color and no fitting brand | `strategist.md` §e + §3 Color Knowledge Base |
| User names a font other than Pretendard, or a template declares font stacks | `strategist.md` §g (Font Combinations onward) |
| Formula-worthy expressions in the source | `strategist.md` §g Formula Rendering Policy + `sections/formulas.md` |
| `images/` non-empty, or recommending / confirmed `image_usage` other than `none` / `placeholder` | `strategist.md` §h + [`strategist-images.md`](./strategist-images.md) |
| Speaker notes / narration requested | `strategist.md` "Speaker Notes Requirements" |
| Beautify handoff | `strategist.md` in full (the beautify contract depends on it) |

---

## 2. Confirmation Bundle — Hard Rules

**Hard rule — one bundle, one wait**: author every field in one pass, in dependency order (direction anchors → design system → images / execution), present it once, then stop (⛔ BLOCKING). Full lane: Confirm UI page; Compact lane: one chat message (SKILL.md Step 4).

**Hard rule — real choice on creative fields**: visual style and color offer the recommendation plus alternatives. Full lane: ≥3 candidates each in `recommendations.json` (`visual_style_spectrum` safe / shifted / bold). Compact lane: recommendation + 2 alternatives, one line each. Honest shortfall only when constraints cannot yield more — never pad. A hard-locked field (Pretendard, template skin) presents one plan.

**Hard rule — confirmed value wins**: the user's confirmed values override your recommendations; reconcile untouched downstream fields after an anchor change (SKILL.md Step 4).

---

## 3. Fields a–h

| Item | Rule |
|---|---|
| **a. Canvas** | Recommend by scenario ([`canvas-formats.md`](./canvas-formats.md)). Default `ppt169`. |
| **b. Page count** | Derived, not an anchor: content volume × delivery purpose (`text` packs denser → fewer pages; `presentation` one idea per page → more). |
| **c. Key information** | Audience, occasion, core message. **Delivery purpose** (PPT only): `text` / `balanced` (default) / `presentation` — sets body px, density, page count. **`content_divergence`**: free text the user fills; do not recommend it; blank = balanced. Record it in `design_spec.md §I`; never in `spec_lock.md`. |
| **d. Mode** | Closed set `pyramid` / `narrative` / `instructional` / `showcase` / `briefing`, or `custom` + `mode_behavior` paragraph. A user-supplied outline is authoritative: transcribe page order and titles into §IX. |
| **d. Visual style** | MUST be a catalog `id` or genuine `custom` + `visual_style_behavior`. User-named style → map and lock, no spectrum. Generic words (`flat`, modern, clean, minimal) map to a preset (`swiss-minimal` / `soft-rounded` / `brutalist`), never `custom`. A style carries no color. Present a `custom` lock in plain words. |
| **Template adherence** | Only when Step 3 loaded a deck/layout template. Default `adaptive`; `strict` when the user asks to follow the template closely. |
| **e. Color** | User / template colors are truth — lock them, skip recommending. Otherwise: industry-fit palette, 60-30-10, text contrast ≥ 4.5:1, ≤ 4 colors per page. Lock the full neutral set the style implies (`surface` / `grid` for panel-and-chart styles; `scrim` / `overlay` for text over imagery or dark fields). |
| **f. Icons** | Built-in library (recommended): pick exactly ONE of `chunk-filled` / `tabler-filled` / `tabler-outline` / `phosphor-duotone`; `simple-icons` only for real brand marks. `tabler-outline` stroke ∈ {1.5, 2, 3}, default 2. Inventory comes after confirmation (§5). |
| **g. Typography** | **Pretendard lock** (install-local standing preference): stack `Pretendard, "Malgun Gothic", sans-serif`; Regular/Bold via `font-weight`; intermediate cuts as family names (`"Pretendard Light"`, `"Pretendard Medium"`, `"Pretendard SemiBold"`, `"Pretendard ExtraBold"`), authored at normal weight; declare each such stack the deck uses as its own `spec_lock.md` `*_family` line (e.g. `hero_family: "Pretendard ExtraBold", Pretendard, "Malgun Gothic", sans-serif`) or the checker flags drift. Realize the style's type character via weight span, size ramp, letter-spacing, casing, color — never by switching families. Present one plan. Formula policy `mixed` (default) / `render-all` / `text-only`. |
| **h. Images** | Sources: `none` / `provided` / `ai` / `web` / `placeholder` (`none` exclusive). If `images/` is non-empty, run `analyze_images.py` and read `analysis/image_analysis.csv` before recommending. Human-scale topics (personal finance, family, education, wellness, children) lean `ai` unless supplied assets carry the story. |

**Sizes — px only (Hard rule)**: no pt anywhere in recommendations, result, spec, lock, or SVG.

| Delivery purpose (PPT 16:9) | Body px |
|---|---:|
| `text` | 20 |
| `balanced` | 24 |
| `presentation` | 32 |

| Role | Ratio to body | At body 24 (clean even px) |
|---|---|---|
| Cover title | 2.5–5× | 60–120 |
| Page title | 1.5–2× | 42 |
| Subtitle | 1.2–1.5× | 32 |
| Lead / core message | 1.1–1.4×, never < body | 30 |
| Annotation / caption | 0.7–0.85× | 18 |
| Footnote / page number | 0.5–0.65× (~16 for a standard body) | 16 |

**Hard rule — slots**: scan §IX and declare a `spec_lock` slot for every role that recurs (`lead`, `footnote`, `chart_annotation`, `hero_number`, …). Structural roles hold one size deck-wide. Snap every size to a clean even px. Confirmed sizes are written verbatim.

**`image_usage` → §VIII `Acquire Via`**:

| Confirmed | §VIII rows | h.5 / Step 5 |
|---|---|---|
| `ai` | `ai` | run h.5 ([`strategist-images.md`](./strategist-images.md)); Step 5 generates |
| `web` | `web` | none |
| `provided` | **`user`** | never generate |
| `placeholder` | `placeholder` | none |
| `none` | no image rows | none |

≥ 3 same-family AI spot illustrations → one `ai` Illustration Sheet + `slice` rows, never one generation per spot.

---

## 4. Template Match — §VII

**Mandatory**: read all of `templates/charts/charts_index.json` before drafting the confirmation stage. It covers data charts **and** structural designs (agenda, team, principles, journey, roadmap, SWOT / BCG / Porter frameworks). Match each page's content shape against every `Pick for … Skip if …` summary; prefer the most specific; one primary visualization per page.

**§VII read-audit (Mandatory)**: `Catalog read: <N> templates`, then one table `| Page | Template | Path | Summary-quote (verbatim) | Usage |`. Quotes are copy-pasted from `charts_index.json`; every key must `grep` in it. Runners-up only for genuinely close calls (≥ 1 when any viz page exists). No fit after a second pass → mark `no-template-match` with the fallback (table / AI image / custom layout).

**Native-preset candidates**: on a §VII page that calls for a literal stock shape (chevron, block arrow, flowchart node, callout, banner, star), append `native-preset candidate: <shape>` to its Usage.

---

## 5. Writing `design_spec.md` and `spec_lock.md`

**Default — single pass for compact sources (may override for bulky multi-file sources)**: when the source is one in-context file of ≲ 300 lines, author the recommendations, `design_spec.md`, and `spec_lock.md` in one continuous pass with no source re-reads.

| Rule | Behavior |
|---|---|
| **Structure** | `design_spec.md` follows `design_spec_reference.md` I–X exactly (English headings). |
| **Concise prose (Hard rule)** | Command voice, tables first; at most one `> Note` line per §II–§VII section; omit sub-blocks that do not apply. §IX stays complete. |
| **§IX per page** | Layout, title, core message (one idea), content blocks written as the real sentences in the fitting texture (prose / bullet / keyword), visualization type. §IX is the only content copy the Executor re-reads after compaction. |
| **Lead budget (Mandatory)** | Each core-message line fits one line at the locked `lead` px: usable width ÷ lead px ≈ max CJK glyphs (≈ 26 full-width at 40px, ≈ 16 beside a side visual). Plan a full-width zone or a balanced two-line lead rather than stripping the sentence. |
| **Cover impact (Mandatory)** | P01 §IX names one concrete hook + one composition strategy; no multi-card grid or agenda bullets on the cover. |
| **Closing impact** | Only when the deck genuinely closes: one takeaway + one composition; never invent a closing page. |
| **Facts** | Stay sourced at every divergence level; no outside facts or invented math. |
| **Icons** | After confirmation: list needed concepts → `ls ${SKILL_DIR}/templates/icons/<library>/ \| grep <kw>` → `python3 ${SKILL_DIR}/scripts/icon_sync.py <project_path> <lib/name> …`; a non-zero exit means re-pick now. Names carry the library prefix. Record in §VI and `spec_lock.md icons`. |
| **`page_rhythm` (Mandatory)** | Every page gets `anchor` / `dense` / `breathing`; P01 is `anchor`. Rhythm follows narrative — no filler pages. |
| **`pptx_structure`** | Free design / brand-only: `mode: flat`; omit `pptx_masters`, `pptx_layouts`, `page_layouts`. Templates: see the on-demand trigger above. |
| **`page_charts`** | `P<NN>: <chart_name>` only for §VII pages whose path is a catalog template; never for `no-template-match`. Omit when no viz pages. |
| **Speaker notes** | Default `None requested` in §X — not a confirmation field. |
| **Lock wins** | `spec_lock.md` values MUST match `design_spec.md`; on divergence `spec_lock.md` wins. |

Then run `validate_spec.py` (SKILL.md Step 4) and fix every error.

---

## 6. Handoff

After both files pass validation, output (user's language):

```
✅ Design spec complete.
Next step:
- Images include AI generation → Invoke Image_Generator
- Otherwise → Invoke Executor
```

Add any anchor-change reconciliation note (SKILL.md Step 4) to this handoff.
