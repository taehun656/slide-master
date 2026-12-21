# Role Card: Executor (cheat-card)

> For `visual_style: pack:<slug>`, substitute `references/visual-styles/design-pack.md` and `references/design-packs/<slug>/spec.md` for the preset style file.

> **What this is.** The always-read Executor role card for main-route Step 6
> (both lanes): the hard per-page constraints distilled from
> [`executor-base.md`](./executor-base.md) + [`shared-standards.md`](./shared-standards.md).
> Read it, the locked mode file (`references/modes/<mode>.md`), and the locked
> visual-style file (`references/visual-styles/<style>.md`), then read only the
> full references whose trigger (§10) holds for this deck. Gate ownership stays
> with [`SKILL.md`](../SKILL.md) Step 6–7.

---

## 0. Before the first page (once)
- Output **design parameters**: canvas dims, body px, primary/accent/text HEX, font stacks (from `spec_lock.md`), and the preview status.
- **Full lane**: start live preview (non-fatal if it fails — state the failure):
  `python3 ${SKILL_DIR}/scripts/svg_editor/server.py <project> --live --daemon`
  **Compact lane**: no preview server — say so.
- Batch-read every distinct `page_layouts` / `page_charts` SVG once, up front.
- Re-read `spec_lock.md` before P01, P05, P09, and after any compaction (after a compaction also re-read `design_spec.md` for the current page's §IX). Use **only** its colors / fonts / sizes / icons / images / `page_rhythm`; a needed value missing from the lock → surface it, never invent it.
- Pages are hand-written by the main agent, one at a time, one continuous pass (SKILL.md rules 6, 7, 9).

## 1. Every page — root + chrome
- Root: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 <W> <H>" data-pptx-page-role="cover|toc|section|content|ending">`. `viewBox` MUST equal the canvas. No root `transform`.
- First child: full-canvas solid `<rect>` background (promotes to native slide bg).
- **Flat route:** NO `data-pptx-master/layout/layer/placeholder` metadata anywhere. Every object stays Slide-local. (Structured template routes: §10.)
- **Grouping (mandatory):** wrap every logical unit in a **top-level `<g id="descriptive">`**. Aim **3–8** content groups per page. No giant page-wrapping `<g>`, no ungrouped top-level `<text>/<rect>/<path>` atoms, no one-group-per-line.
- `data-pptx-role` only on structural page-frame objects whose behavior no other marker expresses (needs a stable unique `id`); never on ordinary titles, body, cards, KPIs, charts, icons, or images ([`semantic-svg.md`](./semantic-svg.md)).

## 2. Text = well-formed XML, written in its §IX texture
- Typography glyphs (— – · © → NBSP full-width): **raw Unicode**, never HTML entities (`&mdash;` etc.).
- XML reserved chars in text/attrs: `&amp; &lt; &gt; &quot; &apos;` only. One bare `&`/`<`/`>` aborts export.
- One editable paragraph = one `<text>` with sibling `<tspan>` that **repeat the parent `x`** and use the **same positive `dy`** (line-height) and **same font-size**. A changed `x`, growing `dy`, or size change splits the frame. Line-height ~1.4–1.5× for dense blocks, 1.6–2.0× for large or `breathing` blocks.
- **Never split a full-sentence §IX block into a bullet list**; prose stays wrapped prose, fragments stay bullets/keywords. A template's list slot does not override a prose block. User-authored §IX titles stay as written.

## 3. Type lock (the #1 "looks unprofessional" trap)
- Copy the locked px from `spec_lock.typography` **verbatim** (`body` 24 → write `24`; no pt, no "rounder" number, no long decimals).
- **Structural roles hold ONE size deck-wide:** page title, body, subtitle, annotation/caption, footnote/page-number. Never re-pick per page.
- Feature elements (hero number, cover/section display, one-off emphasis) may take an in-ramp intermediate size; if it recurs, it must be a declared slot.
- Page **core message ≥ body** (map to `lead`/`subtitle`). Never below body.
- Last-resort body-only shrink: −2px steps, floor `body − 4`. Title/subtitle/caption/footnote never shrink.
- Font family from `spec_lock.typography` (Pretendard lock: intermediate weights are family names such as `"Pretendard SemiBold"`).

## 4. Width + vertical budget — measure BEFORE you draw (kills the warn/error→edit loop)
- SVG has no auto-wrap; every break is your manual `<tspan>`. So decide per block:
  `est = Σ glyph  (CJK/full-width 1.0×fs · Latin/digit/ASCII 0.55×fs · space 0.25×fs) + letter_spacing×(n−1)`
- `available = right_bound − x`, where `right_bound = canvasW − 5%` (1216 on 1280) unless a nearer right-side element.
- `est ≤ available` → **one line** (wrapping a fitting sentence is a flagged defect).
- `est > available` → repair ladder, in order: ① redistribute the zone; ② balanced line break (lead/core/subtitle: a deliberate balanced 2-line at a phrase boundary, no orphan tail; body prose wraps freely); ③ bounded copy trim — redundancy only, ≤ ~20% of characters, keep entities/figures/terms; ④ font reduction is forbidden beyond the §3 body floor.
- Vertical: last baseline = `y + Σdy`; block bottom (+0.2×fs) MUST clear the next element and the canvas bottom margin.
- **Use the helper instead of guessing** — it returns the exact checker verdict + a balanced-break suggestion:
  `python3 ${SKILL_DIR}/scripts/text_fit.py "text" -s <fs> --x <x>` (or `--zone <w>` for a bounded column). Batch: `--batch blocks.json`.
- **Batch ONCE, not per-line — and use the page object.** One `--batch` per page covering its risk lines (leads/core-messages, cover/section heroes, every column body) costs one round-trip; five ad-hoc calls cost five. Skip trivially-short lines. Preferred form is the **page object**, which also pre-clears the gate's A-class *errors* (vertical canvas overflow, cross-group intrusion, declared-bound overshoot) with the checker's exact conditions:
  `{"vb_width":1280,"vb_height":720,"blocks":[{"label","x","y","dy","font_size","lines",("bottom_bound")}...],"obstacles":[{"label","box":[x0,y0,x1,y1]}...]}`
  List as `obstacles` **every** opaque rect/image the checker counts — cards/panels/photos **and any partial scrim/gradient/badge behind text** (the gate treats a rect/image as an obstacle unless it covers **≥85%** of the canvas or is **≤0.15** fill-opacity). Text fully **contained** is exempt underlay; the defect is an **edge-crossing** intrusion — matching the checker. Omitting a partial scrim is the P05-class miss: make text-backing scrims **full-canvas** (or ≤0.15 opacity) so both the pre-check and the gate exempt them as background.
- **Column-wrap trap (the checker measures the FULL canvas, not your column).** The gate's unnecessary-wrap warning uses `right_bound = canvasW − 5%` and only narrows it to a **sibling shape** (rect/line/icon) that sits to the block's right *and vertically overlaps its y-band*. A column separated only by whitespace is **not** narrowed — so a 2-line body that would fit one line at full width is flagged even though it fits *your* column. `--zone` can't predict this (it only measures single lines). For any block you intend to **wrap in a column**, pass its lines to the checker-parity mode and give the real bound:
  `{"lines":["l1","l2"],"font_size":24,"x":72,"right_bound":<column right edge>}` → `CHECKER_OK` (wrap justified) / `CHECKER_FLAG` (gate will warn). Resolve a FLAG one of three ways: **(a)** draw it as one line (shorten the copy to fit the column), **(b)** add a vertical divider / right-edge shape spanning the block's y-band so the checker bounds the column (then it's OK even wrapped), or **(c)** split it into **separate `<text>` paragraphs** (each is its own single-line block, no wrap detected).

## 5. Color / icons / images (from the lock only)
- Fill/stroke/stop MUST be `spec_lock.colors` values. `fill="transparent"` = no paint; use color+alpha for a painted translucent layer.
- Icons: `<use data-icon="<library>/<name>" x y width height fill="#HEX"/>` — library = `spec_lock.icons.library` (one library, no mixing), name ∈ `inventory`. **Always `fill="#HEX"`; never `stroke`/`fill="none"`.** Verify a name exists: `ls ${SKILL_DIR}/templates/icons/<library>/ | grep <kw>`.
- Images: only files listed under `spec_lock.md images`; formula PNGs are placed as images, never re-typed as text. Never open image files — sizes come from `analysis/image_analysis.csv`.

## 6. Banned SVG (export aborts / strips)
`mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`/`<set>`, `<script>`/event attrs, `<iframe>`. No `clip-path` except on `<image>` (single supported shape). No filter on `<image>` or on a multi-element `<g>`. Shadows/glow: one `feDropShadow`/`feGaussianBlur` on `<rect>/<circle>/<path>/<text>`, single light direction per page — reach for it only on genuinely floating elements (editorial: mostly flat).

## 7. Composition and rhythm (breaks the "AI card-grid" look)
- Read each page's `page_rhythm` tag. `anchor` = structural (cover/section/TOC/ending) — deliver the §IX `Cover impact` / `Closing impact`, never a default centered title. `dense` = grids/columns/lists OK. `breathing` = **no multi-card grid** — naked text, dividers, whitespace, or full-bleed; single rounded elements are fine.
- **Default — stage each page with one move from the visual style's §1 Composition geometry** (bleed shape, diagonal split, oversized numeral, …) before reaching for stacked cards or equal columns.
- **Literal stock shapes** (block arrow, chevron, banner/ribbon, callout, flowchart node, star) are native presets: read [`native-shape-authoring.md`](./native-shape-authoring.md) and use `preset_shape_svg.py` (stdout fragment only) — never a bare `<path>` for them. Rect / round-rect / ellipse stay basic SVG.
- Layout skeletons: [`layout-archetypes.md`](./layout-archetypes.md) has fill-in SVG for cover/closing poster, numbered list, two-column activity, horizontal steps, and breathing pull-quote — instantiate those instead of re-deriving geometry.

## 8. Per-page + milestone gate
- After P01 (full run): `python3 ${SKILL_DIR}/scripts/svg_quality_checker.py <project>`
- After every 4th page (P04, P08…), **block only**: `... svg_quality_checker.py <project> --pages 2-4` (then `5-8`, `9-12`, …) — earlier pages' dispositioned findings stay closed.
- Once on the whole project at the end (full run, no `--pages`) — this sweep owns the deck-wide contract checks.
- Fix every `error`. Disposition each `text geometry:` warning (fix, or state the intended balanced break). Clean block = silent pass.
- Data-chart pages → run [`verify-charts`](../workflows/verify-charts.md) before Step 7 (both lanes).

## 9. Then export (SKILL.md Step 7 owns it)
- No notes → skip 7.1. finalize (7.2) deferred by default. Export: Full lane `python3 ${SKILL_DIR}/scripts/svg_to_pptx.py <project>`; Compact lane adds `--no-merge`. Verify: `verify_deck.py <project>`, then read the `_pptx_render/<stem>-grid.png` contact sheet it renders. If it is suspicious, recommend `verify-pptx-export` and wait for explicit approval; never auto-run it. Add `--no-render` only while iterating; the final run renders.

## 10. Full references — read only when the trigger holds

| Trigger (from `spec_lock.md` / `design_spec.md` / the page you are drawing) | Read |
|---|---|
| `pptx_structure.mode: structured` (deck/layout template) or a mirror template | `executor-base.md` §1–§2 + [`structured-templates.md`](./structured-templates.md) + `sections/templates.md` |
| `page_charts` entries, §VII data charts, or text-grid tables | `executor-base.md` §3.1–§3.2 + §5 + [`native-objects.md`](./native-objects.md) |
| A literal stock shape on the page (§7) | [`native-shape-authoring.md`](./native-shape-authoring.md) + `executor-base.md` §3.0 |
| §VIII image rows placed on the page | `executor-base.md` §6 + [`image-layout-patterns.md`](./image-layout-patterns.md) / [`image-layout-spec.md`](./image-layout-spec.md) as the layout needs |
| Structural / conceptual diagram page (flowchart, architecture, tree, org chart, timeline, venn, …) | `executor-base.md` §2 "Structural / conceptual diagram pages" + `.claude/skills/diagram-design/SKILL.md` |
| Icon placement beyond §5 (sizing, mixing with text, brand logos) | `executor-base.md` §4 |
| Gradients, shadows/glow, glass, patterns, radial geometry, freeform curves, advanced text effects | `shared-standards.md` §6–§7 (the matching subsection) |
| A checker `error` whose rule this card does not cover | `shared-standards.md` §1–§4 for that rule |
| `design_spec.md §X` requests speaker notes | [`speaker-notes.md`](./speaker-notes.md) + `executor-base.md` §8 |
| Beautify handoff (`beautify-pptx.md`) | `executor-base.md` + `shared-standards.md` in full |
