---
name: ppt-master
description: >
  Browse 66 searchable PPT templates (템플릿 선택, 디자인 팩) through workflows/routing.md.
  Post-router owner for authoring or regenerating presentation visuals through
  the PPT Master SVG pipeline: new decks from source material or a topic, PPTX
  re-architecture, generation from an already-created reusable SVG-template
  workspace, and shared SVG steps only after a strict 1:1 beautify workflow
  explicitly hands off. Read
  workflows/routing.md first. Do not use for ambiguous existing-PPTX
  optimization, reusable-template creation, raw-PPTX native filling, or
  finished-PPTX native enhancement; those are pre-route or standalone
  workflow requests.
---

# PPT Master Skill

**Gallery font exception**. A confirmed non-null `font_pair` overrides Pretendard and pack defaults only for newly authored title/body/table text. Record both installed names in design_spec and spec_lock. Mark eligible SVG text with `data-font-role="title"`, `"body"` or `"table"`. Leave template chrome, fields, charts and locked content unmarked. Run `python ${SKILL_DIR}/scripts/font_pair.py <project_path>` before fit, SVG checks and export. Repeat after edits. Check rendered wrapping and glyphs. Null or absent keeps the original rules. See [usage](../../../docs/font-pairing.md).

**Entry precondition — route first**: Before loading this file,
[`workflows/routing.md`](workflows/routing.md) has selected the main SVG family,
or another workflow has explicitly handed off to shared SVG steps. Strict 1:1
selection loads `beautify-pptx.md` first and loads this file only at that
workflow's explicit handoff. Raw template fill and finished-PPTX native
enhancement do not load or inherit this file.

> AI-driven multi-format SVG content generation system. Converts source documents into high-quality SVG pages through multi-role collaboration and exports to PPTX.

**Main SVG Pipeline**: `Source Document → Create Project → [Template] → Strategist Structured Plan → [Image_Generator] → Executor → Quality Check → Post-processing → Export`

**Core + on-demand sections**: this always-read core owns Step 1–7 order, gates, lanes, and mandatory commands. Feature detail lives in [`sections/`](sections/), read only on its trigger (§ On-Demand Sections); a section carries detail for a gate named here and never adds one.

### SVG Page-Design Boundary

| Scope | Contract |
|---|---|
| SVG-authoring routes | `svg_output/` is the complete page-design source: every visible object of the exported slide is in that page SVG or referenced by it. |
| Templates, `design_spec.md`, `spec_lock.md` | Authoring inputs; MUST NOT supply visible content absent from the completed SVG. |
| `svg_final/` | On-demand derived preview (deferred by default — Step 7.2); not a PPTX source. |
| SVG-to-PPTX export | The only supported generated-PPTX route reads `svg_output/`; it MUST NOT invent visible content. |
| Direct PPTX / presentation-behavior workflows | Separate: `ppt-template-fill`, `native-enhance-pptx`, animations, transitions, notes, narration. |

**MUST — page-design closure**: For an SVG-authoring route, inspect the final page SVG to determine what the exported slide looks like. Do not reinterpret “SVG is the page-design language” as “SVG is the complete PPTX package description language.”

> [!CAUTION]
> ## 🚨 Global Execution Discipline (MANDATORY)
>
> **This workflow is a strict serial pipeline. The following rules have the highest priority — violating any one of them constitutes execution failure:**
>
> 1. **SERIAL EXECUTION** — Steps MUST be executed in order; the output of each step is the input for the next. Non-BLOCKING adjacent steps may proceed continuously once prerequisites are met, without waiting for the user to say "continue"
> 2. **BLOCKING = HARD STOP** — Steps marked ⛔ BLOCKING require a full stop; the AI MUST wait for an explicit user response before proceeding and MUST NOT make any decisions on behalf of the user
> 3. **NO CROSS-PHASE BUNDLING** — Cross-phase bundling is FORBIDDEN. (Note: the Strategist confirmation stage in Step 4 is ⛔ BLOCKING — the AI MUST present recommendations and wait for explicit user confirmation before proceeding. Once the user confirms, all subsequent non-BLOCKING steps — design spec output, SVG generation, speaker notes, and post-processing — may proceed automatically without further user confirmation)
> 4. **GATE BEFORE ENTRY** — Each Step has prerequisites (🚧 GATE) listed at the top; these MUST be verified before starting that Step
> 5. **NO SPECULATIVE EXECUTION** — "Pre-preparing" content for subsequent Steps is FORBIDDEN (e.g., writing SVG code during the Strategist phase)
> 6. **NO SUB-AGENT SVG GENERATION** — Executor Step 6 SVG generation is context-dependent and MUST be completed by the current main agent end-to-end. Delegating page SVG generation to sub-agents is FORBIDDEN
> 7. **SEQUENTIAL PAGE GENERATION ONLY** — In Executor Step 6, after the global design context is confirmed, SVG pages MUST be generated sequentially page by page in one continuous pass. Grouped page batches (for example, 5 pages at a time) are FORBIDDEN
> 8. **SPEC_LOCK MILESTONE RE-READ** — Executor MUST `read_file <project_path>/spec_lock.md` before the first page of each 4-page block (P01, P05, P09, …) and immediately after any context compaction. All colors / fonts / icons / images MUST come from this file — no values from memory or invented on the fly; between re-reads the in-context copy from the last read is the working reference. Executor MUST also read `pptx_structure.mode`, the current page's `page_rhythm` (`anchor` / `dense` / `breathing`), and `page_charts`. Only a deck/layout template route (`mode: structured`) looks up `page_layouts` (the input template SVG), `pptx_masters`, `pptx_layouts`, and `template_adherence`; free-design and brand-only routes use `mode: flat` and omit those sections. This rule exists to resist context-compression drift on long decks and to break the uniform "every page is a card grid" default
> 9. **SVG MUST BE HAND-WRITTEN, NOT SCRIPT-GENERATED** — Every SVG page is written by the main agent directly, one page at a time (see rules 6 and 7). Writing or running a Python / Node / shell script that produces the SVG files in batch — looping over pages, templating from data, or emitting them via a generator — is FORBIDDEN, including under "save tokens", "quick draft", or "user is in a hurry" pretexts. The script-generation path was tried on a feature branch and abandoned: cross-page visual consistency depends on per-page authoring with full upstream context, which a generator script cannot reproduce. **Narrow exception**: `preset_shape_svg.py` may print one deterministic stock-shape fragment to stdout after the main agent has selected its semantic role, frame, and paint. It cannot write `svg_output/`, choose layout, batch shapes, or generate a page; the main agent reads the fragment and inserts it through the normal hand-authored page edit
> 10. **FOLLOW DETERMINISTIC ROUTING RULES** — Do not add blocking routing questions when this skill defines a route. If the user request violates a route precondition, state the required prerequisite and stop that route instead of asking the user to choose around the rule. Ordinary finite options, stylistic preferences, and recoverable details are surfaced with a recommended value plus alternatives at the next existing confirmation gate.

> [!IMPORTANT]
> ## 🌐 Language & Communication Rule
>
> - **Response language**: match the user's input and source materials; an explicit user override wins.
> - **User-facing option labels**: in the user's language; English enum IDs may appear in parentheses, never alone.
> - **Template format**: `design_spec.md` MUST follow its original English template structure (section headings, field names) regardless of conversation language. Content values may be in the user's language.

> [!IMPORTANT]
> ## 🔌 Compatibility With Generic Coding Skills
>
> - `ppt-master` is a repository-specific workflow, not a general application scaffold
> - Do NOT create `.worktrees/`, `tests/`, branch workflows, or generic engineering structure by default
> - On conflict with a generic coding skill, follow this skill unless the user explicitly says otherwise

**Rule labels**: `MUST` / `MUST NOT` = violation is workflow failure; `DEFAULT` = unless the user says otherwise; `OPTIONAL` = only when triggered; `FALLBACK` = recovery path; `GATE` = checkpoint before the next step.

## Cross-Cutting Authorities

| Concern | Authority |
|---|---|
| Main pipeline sequencing, gates, lanes | This `SKILL.md` |
| Route selection | [`workflows/routing.md`](workflows/routing.md) |
| Workflow registry | [`workflows/index.md`](workflows/index.md) |
| Artifact ownership | [`references/artifact-ownership.md`](references/artifact-ownership.md) |
| Failure recovery | [`workflows/failure-recovery.md`](workflows/failure-recovery.md) |
| Confirm UI | [`scripts/docs/confirm_ui.md`](scripts/docs/confirm_ui.md) |
| Scripts and template indexes | [`sections/scripts-index.md`](sections/scripts-index.md) |

> **Windows note**: if a `python3 ...` command fails (python.org installs provide `python.exe` only), rerun it with `python`.

---

## Lanes

Every main-route run takes exactly one lane. Decide it at Step 2 from the request and source volume; announce it in one line in the user's language.

| Lane | Eligibility |
|---|---|
| **Full** (default) | Everything not eligible for Compact |
| **Compact** | ALL hold: (1) planned deck ≤ 3 pages; (2) free design — no explicit template path, template-seeking intent, or `create-template` handoff; (3) no request for split mode, spec refinement, speaker notes / narration, or custom animation; (4) not a beautify / `resume-execute` entry. Its rows in Steps 3, 4, 6, 7 apply |

**Compact lane — skipped**: the Step 3 template card and disambiguation question; the Confirm UI page, `recommendations.json`, and its server; the split-mode and spec-refinement lines; the live-preview server; the selective pixel check.

**Compact lane — kept unchanged**: rules 1–10; the ⛔ BLOCKING Strategist confirmation (in chat); the Pretendard font lock; `design_spec.md` + `spec_lock.md` + `validate_spec.py`; hand-written SVG pages; `text_fit.py`; `svg_quality_checker.py` gates; `verify-charts` when the deck has data charts; `svg_to_pptx.py --no-merge`; `verify_deck.py` with its contact-sheet render.

**Leaving the lane**: when the confirmed page count exceeds 3, or the user adds a template, notes, narration, or split/refine request, switch to the Full lane at the current step. The user may ask for the Full lane at any size; never enter Compact above 3 pages. Images, formulas, charts, and icons are allowed in either lane (loaded on demand).

## On-Demand Sections

**Hard rule**: read a section file only when its trigger holds; never preload `sections/` "just in case". A trigger that fires mid-run loads the file once at that point.

| Trigger | Read |
|---|---|
| Explicit template path / template intent / `create-template` handoff / deck picked on the template card / `pptx_structure.mode: structured` | [`sections/templates.md`](sections/templates.md) |
| PPTX / Office / EMF-WMF sources, multiple source decks, or `analysis/` fact files present | [`sections/source-intake.md`](sections/source-intake.md) |
| Full-lane Step 4 confirmation | [`sections/confirmation.md`](sections/confirmation.md) + [`scripts/docs/confirm_ui_schema.md`](scripts/docs/confirm_ui_schema.md) |
| Formula-worthy expressions with policy `mixed` / `render-all` | [`sections/formulas.md`](sections/formulas.md) |
| `images/` non-empty, formula PNGs rendered, or confirmed `image_usage` ≠ `none` | [`sections/images.md`](sections/images.md) |
| Full-lane Step 6 start, pixel check, or any preview / annotation / browser-edit request | [`sections/preview.md`](sections/preview.md) |
| Native editable charts/tables, element animation, custom transitions, auto-advance, narration, structured export, or export media detail | [`sections/export-options.md`](sections/export-options.md) |
| A script or index not named in the current step | [`sections/scripts-index.md`](sections/scripts-index.md) |

---

## Workflow

### Step 1: Source Content Processing

🚧 **GATE**: User has provided source material (PDF / DOCX / EPUB / URL / Markdown file / text description / conversation content — any form is acceptable).

> **No source content?** When the user supplies only a topic name or requirements without any file or substantive description, run the [`topic-research`](workflows/topic-research.md) workflow first, then return here with its products as input.

| User Provides | Action |
|---------------|--------|
| PDF / DOCX / Office document / XLSX / XLSM / PPTX / EPUB / HTML / LaTeX / RST / web URL | `python3 ${SKILL_DIR}/scripts/source_to_md.py <file_or_URL_or_dir> [<file_or_URL_or_dir> ...]` |
| CSV / TSV / Markdown | Read directly |

PPTX / EMF-WMF (never convert to PNG) / `-t` / `-o`: [`sections/source-intake.md`](sections/source-intake.md).

**✅ Checkpoint — Confirm source content is ready, proceed to Step 2.**

---

### Step 2: Project Initialization

🚧 **GATE**: Step 1 complete; source content is ready (Markdown file, user-provided text, or requirements described in conversation are all valid).

```bash
python3 ${SKILL_DIR}/scripts/project_manager.py init <project_name> --format <format>
```

Default format `ppt169` = `1280x720`, `viewBox="0 0 1280 720"`. Other formats: [`references/canvas-formats.md`](references/canvas-formats.md).

| Situation | Action |
|-----------|--------|
| Has source files (PDF/MD/etc.) | `python3 ${SKILL_DIR}/scripts/project_manager.py import-sources <project_path> <source_files_or_dirs...> --move` |
| User provided text directly in conversation | No import needed |

> ⚠️ **MUST use `--move`** (not copy): all source files — Step 1's generated Markdown and the originals — go into `sources/`. PPTX intake runs automatically on import (details: [`sections/source-intake.md`](sections/source-intake.md)).

**Environment preflight (recommended)** — resolve any FAIL before Step 4:

```bash
python3 ${SKILL_DIR}/scripts/preflight.py            # add --needs-images when the deck will generate AI images
```

**Lane decision**: pick Full or Compact per § Lanes and state it in one line.

**✅ Checkpoint — Project structure created, `sources/` contains all source files, lane announced. Proceed to Step 3.**

---

### Step 3: Template Option

For the unified gallery, follow [routing](workflows/routing.md#gallery). Use Full for gallery requests and pack picks. Read a confirmed pack choice before any deferred deck install.

🚧 **GATE**: Step 2 complete; project directory structure is ready.

**Default — free design.** Proceed directly to Step 4. Do NOT query any `*_index.json` unless triggered. Do NOT ask the user. Do NOT proactively suggest, hint at, or fuzzy-match any template based on content, slug-like words, or vague style descriptions.

| User input contains | Step 3 action |
|---|---|
| One or more explicit template workspace paths, or a just-validated `create-template` project workspace | Full lane. Read [`sections/templates.md`](sections/templates.md) and follow its preflight, kind matrix, fusion, and atomic install |
| Explicit template-seeking intent without a path, or a bare name matching a **deck** id | Full lane. Ask the single narrow disambiguation question in [`sections/templates.md`](sections/templates.md) |
| Anything else — bare layout/brand names, style descriptions, silence | Skip Step 3, free design |

**Hard boundary**: a raw PPTX is never a Step 3 template ([`routing.md`](workflows/routing.md)).

**Compact lane**: Step 3 is always the free-design default; no template card is offered later.

**✅ Checkpoint — Default path proceeds to Step 4 without user interaction. Explicit template paths are installed or fused into `<project_path>/templates/` before advancing.**

---

### Step 4: Strategist Phase (MANDATORY — cannot be skipped)

🚧 **GATE**: Step 3 complete; default free-design path taken, or (if triggered) template files copied or confirmed in place in the project.

**Role read**:

| Lane | Read |
|---|---|
| Both | [`references/strategist-card.md`](references/strategist-card.md) (role card — its trigger table names the `strategist.md` sections to read on demand); `references/modes/_index.md`; `references/visual-styles/_index.md`; `templates/charts/charts_index.json` |
| Full | + [`sections/confirmation.md`](sections/confirmation.md) + [`scripts/docs/confirm_ui_schema.md`](scripts/docs/confirm_ui_schema.md) |

> ⚠️ **Mandatory gate**: before writing `design_spec.md`, Strategist MUST `read_file templates/design_spec_reference.md` and follow its full I–X section structure; before writing `spec_lock.md`, read `templates/spec_lock_reference.md`.

**Source facts**: the content contract is the content-type files in `sources/`. When `analysis/` holds `source_profile.json` (PPTX intake), read it before the confirmation stage — channel ownership rules: [`sections/source-intake.md`](sections/source-intake.md). Artifact ownership: [`references/artifact-ownership.md`](references/artifact-ownership.md).

Include Korean body choice in the existing confirmation (both lanes and chat): 윤문 (default), 검토만, 건너뛰기. Preserve gallery choice.

**Strategist confirmation stage** — ⛔ **BLOCKING**: present the confirmation fields and **wait for explicit user confirmation or modification** before outputting Design Specification & Content Outline. This is the single core confirmation gate — once it lands, all subsequent steps proceed automatically.

1. Canvas format
2. Page count range
3. Target audience (+ core message, `content_divergence`, delivery purpose)
4. Style objective (mode + visual style)
5. Template adherence — `strict` / `adaptive` (only when Step 3 loaded a deck/layout template)
6. Color scheme
7. Icon usage approach
8. Typography plan, including formula rendering policy (Pretendard lock — one plan)
9. Image usage approach

| Lane | Confirmation surface |
|---|---|
| **Full** | Confirm UI single-pass page: write `confirm_ui/recommendations.json`, launch `python3 ${SKILL_DIR}/scripts/confirm_ui/server.py <project_path> --daemon --wait` (tool timeout 600000 ms), reconcile `result.json`, then always `--shutdown`. Chat bundle is the always-valid fallback. Append the mandatory 💡 split-mode line and 💡 spec-refinement line. Full procedure: [`sections/confirmation.md`](sections/confirmation.md) |
| **Compact** | One chat message, in the user's language, carrying all fields in one bundle: one recommended value per field; for visual style and color, the recommendation plus 2 alternatives on one line each (color as HEX for background / primary / accent / body text); typography as the single locked Pretendard plan with the body px for the delivery purpose. Then stop and wait. No `recommendations.json`, no server, no split-mode or spec-refinement line |

**Opt-out (Full lane)**: if the user does not want the page, present the same bundle in chat; the reconciliation rules still apply.

**Honoring the confirmation (both lanes)**: confirmed values override your recommendations in `design_spec.md` / `spec_lock.md`. When the user changed an anchor (template, visual style, mode, delivery purpose, audience, color HEX), re-derive only the downstream fields the user left at your recommendation, without a new blocking wait, and state the adjustment in the next-step handoff. Map `image_usage` to §VIII `Acquire Via` per [`references/strategist-card.md`](references/strategist-card.md); write no `ai` rows unless the confirmed usage includes `ai`.

**After confirmation, before writing the spec** (each only when triggered):

| Trigger | Action |
|---|---|
| Deck picked on the Full-lane template card | Deferred install per [`sections/templates.md`](sections/templates.md) |
| Formula policy `mixed` / `render-all` with formula-worthy content | Formula manifest + `latex_render.py` per [`sections/formulas.md`](sections/formulas.md) |
| User images exist or formulas were rendered | `python3 ${SKILL_DIR}/scripts/analyze_images.py <project_path>/images`, then read `analysis/image_analysis.csv` — [`sections/images.md`](sections/images.md) |
| Confirmed `image_usage` includes `ai` and/or `web` | Early background image launch per [`sections/images.md`](sections/images.md) |

> ⚠️ **Image handling**: NEVER directly read / open / view image files. All image info comes from `analysis/image_analysis.csv` or the Design Spec's Image Resource List.

**Output**:
- `<project_path>/design_spec.md` — human-readable design narrative
- `<project_path>/spec_lock.md` — machine-readable execution contract; Executor re-reads it on the milestone cadence

**Spec validation (Mandatory — run immediately after writing both files)**:

```bash
python3 ${SKILL_DIR}/scripts/validate_spec.py <project_path>
```

**✅ Checkpoint — auto-proceed to next step**:
```markdown
## ✅ Strategist Phase Complete
- [x] `analysis/` facts read (when present); confirmation done (Full: Confirm UI or chat fallback + 💡 lines; Compact: chat bundle)
- [x] Background image launch (only for confirmed `ai`/`web`); design_spec.md + spec_lock.md written; validate_spec.py 0 errors
- [ ] **Next**: Auto-proceed to [Image_Generator / Executor] phase
```

---

### Step 4a: Korean body copy (both lanes)

After drafting page text and before authoring SVGs, run [the local copy handoff](../../../docs/slide-copy.md). Use the returned slide text verbatim in Step 6. Strict preservation routes always skip.

### Step 5: Image Acquisition Phase (Conditional)

🚧 **GATE**: Step 4 complete; Design Specification & Content Outline generated and user confirmed.

> **Trigger**: at least one §VIII row has `Acquire Via: ai`, `web`, and/or `slice`. Otherwise skip to Step 6.

Follow the Step 5 procedure in [`sections/images.md`](sections/images.md); failures per [`workflows/failure-recovery.md`](workflows/failure-recovery.md).

**Default — auto-proceed to Step 6.** Only an explicit split-mode opt-in (Full lane) stops here with the planning-session handoff in [`sections/images.md`](sections/images.md) and the [`resume-execute`](workflows/resume-execute.md) workflow.

---

### Step 6: Executor Phase

🚧 **GATE**: Step 4 complete, and Step 5 (if triggered) either complete or reduced to a still-running Step-4 background acquisition (then follow the deferred-image-pages rule in [`sections/images.md`](sections/images.md)).

**Role read** — always:

```
Read references/executor-cheatcard.md             # REQUIRED: Executor role card (hard per-page constraints + trigger table)
Read references/modes/<locked-mode>.md            # narrative skeleton (spec_lock.md `mode`)
Read references/visual-styles/<locked-style>.md   # aesthetic (spec_lock.md `visual_style`)
```

For `pack:<slug>`, replace the style file with `references/visual-styles/design-pack.md` and `references/design-packs/<slug>/spec.md`. For `custom` mode/style, follow `mode_behavior` / `visual_style_behavior` from `spec_lock.md`; never glob `modes/` or `visual-styles/`. Then read only the full references the card's **trigger table** names for this deck.

**Design Parameter Confirmation (Mandatory)**: before the first SVG, output key design parameters from the spec (canvas dimensions, color scheme, font plan, body font size) and the preview status.

| Lane | Preview |
|---|---|
| **Full** | Live Preview Auto-Startup (Mandatory) before the first SVG: `python3 ${SKILL_DIR}/scripts/svg_editor/server.py <project_path> --live --daemon`; report the actual URL or the launch failure. Lifecycle rules: [`sections/preview.md`](sections/preview.md) |
| **Compact** | No preview server. State "compact lane — no live preview" in the parameter confirmation |

**Pre-generation Batch Read (Mandatory)**: before the first SVG, batch-read every distinct layout SVG in `spec_lock.page_layouts` and every distinct chart SVG in `spec_lock.page_charts` (plus any §VII backup charts). One read per file, up front.

**Milestone spec_lock re-read (Mandatory)** per rule 8. ⚠️ Main agent only, one page at a time, one continuous pass (rules 6, 7, 9).

**Visual Construction Phase**: generate SVG pages sequentially → `<project_path>/svg_output/`. Each completed SVG MUST be a standalone, complete representation of that slide's visible design. Free-design and brand-only pages use `pptx_structure.mode: flat`: no Master/Layout identity, no `data-pptx-layer` / `data-pptx-placeholder` metadata, logical content grouped in top-level `<g id>` elements. Template pages follow [`sections/templates.md`](sections/templates.md). Before each non-trivial page, pre-check its text with one `python3 ${SKILL_DIR}/scripts/text_fit.py --batch <page.json>` page object.

**Milestone gate (Mandatory)** — after page 1, and after every 4th page thereafter (P04, P08, …):
```bash
python3 ${SKILL_DIR}/scripts/svg_quality_checker.py <project_path>                    # P01 gate: full run
python3 ${SKILL_DIR}/scripts/svg_quality_checker.py <project_path> --pages 2-4        # later gates: ONLY the block authored since the last gate
```
Fix every `error` before drawing the next page; disposition each `text geometry:` warning immediately. Clean block = silent pass.

**Quality Check Gate (Mandatory)** — after all SVGs, BEFORE annotation handling and speaker notes:
```bash
python3 ${SKILL_DIR}/scripts/svg_quality_checker.py <project_path>
```
- Any `error` MUST be fixed before proceeding — regenerate that page, re-run check.
- `warning` entries: fix when straightforward, otherwise acknowledge and release.
- **Text-geometry warnings are never acknowledge-and-release.** One disposition line each: the fix applied (unwrap, redistribute the zone, balanced re-break, or a bounded copy trim per the executor repair ladder) or why the flagged break is intended. Default is fix.
- Structured template routes: disposition each PPTX-structure warning per [`sections/templates.md`](sections/templates.md).
- Run against `svg_output/` (not after `finalize_svg.py`).

**Selective pixel check (Full lane only, automatic, non-blocking)**: per [`sections/preview.md`](sections/preview.md). Compact lane skips it; the static gate and the Step 7 contact sheet stand.

**Logic Construction Phase (opt-in)**: only when `design_spec.md §X` records a speaker-notes request, generate `<project_path>/notes/total.md` ([`references/speaker-notes.md`](references/speaker-notes.md)). Default — skip; write no `notes/` files.

**✅ Checkpoint — Run the applicable conditional gates below, then proceed to Step 7**:
```markdown
## ✅ Executor Phase Complete
- [x] Preview started (Full) or "no preview" stated (Compact); text_fit.py run per non-trivial page
- [x] Milestone gates run; all SVGs in svg_output/; final svg_quality_checker.py 0 errors
- [x] Text-geometry (and structured-template) warnings dispositioned; notes only when requested
```

> **Chart pages?** If this deck contains data charts (bar / line / pie / radar / etc.), run the standalone [`verify-charts`](workflows/verify-charts.md) workflow before Step 7 to calibrate coordinates — in both lanes. Skip if no chart pages.

> **Visual self-check (opt-in)?** Only on explicit user request, run [`visual-review`](workflows/visual-review.md) before Step 7.

---

### Step 7: Post-processing & Export

🚧 **GATE**: Step 6 complete; all SVGs generated to `svg_output/`; speaker notes `notes/total.md` generated when the user requested them.

🚧 **Image readiness GATE** (when Step 5 left rows in `Needs-Manual`): every expected file exists in `project/images/` — procedure in [`sections/images.md`](sections/images.md).

**Failure recovery**: fix the owning source artifact and resume from the failed sub-step per [`workflows/failure-recovery.md`](workflows/failure-recovery.md).

> ⚠️ Run the sub-steps **one at a time** — each must complete successfully before the next.
> ❌ **NEVER** combine them into a single code block or shell invocation.

**Step 7.1** — Split speaker notes (only when `notes/total.md` exists):
```bash
python3 ${SKILL_DIR}/scripts/total_md_split.py <project_path>
```

**Step 7.2** — SVG post-processing — **on-demand, deferred by default**. The native export reads `svg_output/` directly. Run it only when the user asks for self-contained SVG previews or a workflow needs `svg_final/` (`verify_deck.py` treats an absent `svg_final/` as deferred finalize):
```bash
python3 ${SKILL_DIR}/scripts/finalize_svg.py <project_path>
```

**Step 7.3** — Export PPTX:

| Lane | Command |
|---|---|
| **Full** | `python3 ${SKILL_DIR}/scripts/svg_to_pptx.py <project_path>` (paragraph merge default; add `--no-merge` per [`sections/export-options.md`](sections/export-options.md)) |
| **Compact** | `python3 ${SKILL_DIR}/scripts/svg_to_pptx.py <project_path> --no-merge` (keeps authored Pretendard line breaks) |

Output: `exports/<title>_ver<N>.pptx` + `backup/<timestamp>/svg_output/`. Transitions default `fade`; element animation `none`. `--native-objects`, animation flags, custom animations, and narration run only on user request — read [`sections/export-options.md`](sections/export-options.md) first.

> ❌ **NEVER** substitute `cp` for `finalize_svg.py`; **NEVER** use `-s final` for a release export.

**Final deck verification (mandatory — before declaring the deck done)**: stage freshness, PPTX integrity, planning artifacts, SVG quality; with OfficeCLI also OpenXML validation and a contact sheet at `<project_path>/_pptx_render/<stem>-grid.png`:

```bash
python3 ${SKILL_DIR}/scripts/verify_deck.py <project_path>
```

> Exit 0 is required before completion is reported. Iteration speed path: while re-exporting repeatedly, add `--no-render` to skip the render; drop it for the final run so the deck is never delivered without one look at the converted pixels.

**Lightweight exported-PPTX visual sanity check (DEFAULT — one pass)**: read the contact sheet once for obvious text overflow/collision, missing assets, or font substitution; open only visibly suspect pages at full resolution.

- Clean: deliver and state that the lightweight check passed; the full [`verify-pptx-export`](workflows/verify-pptx-export.md) workflow was not run.
- Suspicion or no usable render: name the page/finding and recommend [`verify-pptx-export`](workflows/verify-pptx-export.md). **Do not auto-enter it.** Run it only after explicit user approval.

> Annotations, browser edits, and "preview" requests after export: [`sections/preview.md`](sections/preview.md).

---

## Role Switching Protocol

Before switching roles, **MUST first read** the corresponding role card (or reference file). Output marker:

```markdown
## [Role Switch: <Role Name>]
📖 Reading role definition: references/<filename>.md
📋 Current task: <brief description>
```

Role cards: Strategist `references/strategist-card.md`; Executor `references/executor-cheatcard.md` (each names its full references by trigger). Image_Generator: `references/image-base.md` per [`sections/images.md`](sections/images.md).

**Troubleshooting**: check `docs/faq.md` for known solutions.
