# Export Options and Contracts (Step 7)

> On-demand section of [`SKILL.md`](../SKILL.md). Load it only when the trigger below holds. Paths in commands are relative to the skill root (`${SKILL_DIR}`). Moved verbatim from the former monolithic `SKILL.md`; the gate owner is still `SKILL.md`.

**Trigger**: the user asks for native editable charts/tables, element animation, custom transitions, auto-advance, or narration; a structured template route exports; or you need the export media/structure contract.

---

## Step 7.2: finalize detail (on-demand only)

This step writes self-contained visual-preview SVGs to `svg_final/`. Those files may be opened directly or manually inserted into PowerPoint as SVG pictures. Default raster handling embeds images at the rendered SVG size budget (`--image-scale 2`, `--max-dimension 2560`); opaque PNG photos may be written as JPEG, and transparent assets remain PNG. The existing EMF/WMF exception still applies: Office vector assets stay externally referenced for lossless native-PPTX passthrough, so the native PPTX remains the source of truth for pages that use them. Use `--no-compress` or a higher `--max-dimension` only for diagnostic / high-fidelity SVG previews.

## Step 7.3: Output files

```bash
python3 ${SKILL_DIR}/scripts/svg_to_pptx.py <project_path>
# Output (default-flow mode):
#   exports/<title>_ver<N>.pptx                       ← native pptx (canonical output, reads svg_output/; verN auto-increments per export)
#   backup/<timestamp>/svg_output/                    ← Executor SVG source backup (always written)
# Add --native-objects to emit real editable chart/table objects instead of flattened shapes:
#   exports/<title>_ver<N>_native_charts.pptx         ← native chart/table objects (data-pptx-native markers)
# Re-export with --recorded-narration audio (generate-audio workflow) embeds per-slide narration:
#   exports/<title>_ver<N>_narrated.pptx              ← narrated pptx (embedded audio + auto-advance timings)
```

> ❌ **NEVER** substitute `cp` for `finalize_svg.py` — finalize performs multiple critical processing steps
> ❌ **NEVER** use `-s final` for a release export. It is a diagnostic comparison only; the supported native route reads `svg_output/`.

> **`verify_deck.py`** — exit 0 is required before completion is reported. The contact-sheet render is the only part `--no-render` turns off; every other check runs either way.

## Step 7.3: Export contracts and options

> The native pptx consumes `svg_output/` directly so the converter can preserve
> high-fidelity primitives (icon `<use>` placeholders, image `preserveAspectRatio`
> → native picture crop metadata, rounded rect `rx/ry` → `prstGeom roundRect`).
> Native raster images are optimized by default before writing `ppt/media`
> (`--image-sizing cap`, `--image-max-dimension 2560`, `--image-quality 85`).
> This optimization downscales only oversized full source images; it does not
> crop pixels out of embedded PPTX media, and it does not reduce a small
> placement image merely because it is currently displayed small. Display
> cropping remains editable PPT picture-crop metadata. Add `--no-image-optimize`
> only when the deck must retain original image bytes. Use
> `--image-sizing display --image-scale 2` only for aggressive size reduction.
> The `svg_output/`
> snapshot in `backup/<timestamp>/` is always written so the project can be
> re-exported from frozen SVG sources without re-running the LLM. The SVG-rendered
> preview remains the on-demand `svg_final/` artifact from Step 7.2 (generate it
> before relying on it — it is deferred by default); it is not
> packaged as a second PPTX. Use the default source selection for release
> exports. `-s final` is diagnostic-only
> when comparing conversion behavior against the post-processed SVGs; it does
> not change `svg_output/` ownership or establish a supported release route.

> **Supported PPTX boundary** — the only supported generated-PPTX path is
> `svg_output/` → the project SVG-to-DrawingML converter → native PPTX. The
> project does not emit an SVG-image PPTX and does not support PowerPoint's
> manual **Convert to Shape** operation on `svg_final/`. Inserted `svg_final/`
> pages remain ordinary SVG pictures unless the user independently accepts the
> results of an unsupported Office conversion.

> **PPTX structure mode** — release export reads the explicit route from
> `spec_lock.md`. Free-design and brand-only projects use
> `pptx_structure.mode: flat`, omit `pptx_masters` / `pptx_layouts` /
> `page_layouts`, and author no Master/Layout/layer/placeholder metadata in
> SVG. Export keeps every represented object Slide-local under PowerPoint's
> default Master and Blank Layout.
>
> Deck/layout template projects use `pptx_structure.mode: structured`, a
> complete `pptx_masters` roster, and exactly one `pptx_layouts` row per page
> in `<master_key> | <layout_key> | <PowerPoint layout name>` form. Every SVG
> root repeats the Master/Layout keys and picker names. Master/Layout fixed
> visuals are direct root atoms; a `<g data-pptx-layer="master|layout">` is
> forbidden. Reusable slots are direct root `<g id>` elements with positive
> design-zone bounds and exactly one compatible carrier. A composite region
> uses only the explicit `object` + `proxy` fallback, and a Layout may
> intentionally have zero slots.
>
> Structured template export creates the declared Masters and Layouts,
> promotes the represented
> atoms, binds slot carriers, installs the locked theme/text defaults, and
> reopens the candidate package to verify Presentation → Master → Layout →
> Slide registration, picker names, static-object rosters, placeholder
> type/index/bounds, carrier bindings, hidden proxies, and zero-slot Layouts.
> It never selects pages, clusters visuals, promotes repeated chrome by
> heuristic, or invents missing structure. Legacy structured/template projects
> using `baseline`, `template`,
> `preserve`, `layout_strategy`, `data-pptx-layout-kind`,
> `distilled`/`utility`, direct atomic placeholders, or incomplete Master
> identity must run
> [`restore-pptx-structure`](../workflows/restore-pptx-structure.md) before
> export.


> **Template structured export** — `page_layouts` records the complete
> input prototype per page while `pptx_masters` / `pptx_layouts` record the
> output structure from planning onward. Strict keeps the prototype
> Master/Layout/slot contract. Adaptive keeps its Master and may assign a new
> Layout identity during page authoring only when fixed Layout atoms or slot
> topology/bounds change; the lock is updated immediately. Non-mirror skin
> remains project-controlled, mirror preserves the reused visual identities,
> and the exporter never reads a template to add visible objects missing from
> `svg_output/`. Raw PPTX templates still route to the `ppt-template-fill` skill;
> reusable template creation goes through `create-template`.

> **Paragraph editability vs line fidelity** — by default, mergeable dy-stacked
> paragraph blocks collapse into one editable PowerPoint text frame with multiple
> `<a:p>`, improving body-text editing and resize/reflow behavior. Add `--no-merge`
> only when the user explicitly asks for strict line-layout fidelity or when a
> layout-tight page must keep every dy-stacked line as its own text frame. The
> merge detector is conservative: adjacent lines with different effective font
> sizes retain a paragraph break, and mixed-layout text falls back to per-line frames.
> A multiline
> text carrier inside a slot must remain one native text frame; do not combine
> it with `--no-merge`. Strict-line text stays Slide-local rather than claiming
> one PowerPoint placeholder.

> **Native table/chart objects** — supported data charts and pure text-grid
> tables carry `data-pptx-native` markers by default (Executor transcribes
> them at draw time; see `references/executor-base.md` §3.2) and the markers
> stay dormant.
> Add `--native-objects` only when the user explicitly wants
> PowerPoint-editable native tables/charts and accepts that those objects may
> render differently across PowerPoint / Keynote / LibreOffice / WPS; marker-local
> details not represented by native metadata may be omitted. This is a lossy
> editable-first contract, not a reason to disable an otherwise supported marker. Without
> the flag, marked groups export through their SVG fallback children like
> ordinary SVG content. Imported objects that carry
> `data-pptx-native-status` are fallback-only; the quality checker and
> `--native-objects` export surface their reason as warnings rather than silently
> claiming editability. An imported chart with no baked preview is a different
> case: `data-pptx-visual-status="placeholder"` plus
> `data-pptx-route-status="reconstruction-only"` records a diagnostic route.
> Default export keeps that placeholder with a warning; when the same group has
> a valid active `data-pptx-native="chart"` payload, `--native-objects` may still
> reconstruct the editable chart. Invalid or contradictory status declarations
> remain export errors. For supported parsed classic families, the importer
> instead emits a deterministic visible fallback with
> `data-pptx-visual-status="normalized"`; this is readable reconstruction, not
> a claim of Office pixel parity. Active imported table/chart markers also carry
> `data-pptx-fallback-sha256`. If their fallback, reachable SVG fragment
> definition, local reference target, or marker transform changes later, default
> export keeps that SVG, the mandatory quality checker warns, and
> `--native-objects` fails rather than discard the edit. Legacy markers
> without a baseline remain native-compatible and only warn that stale detection
> is unavailable.
> Imported table markers may also cover the verified narrow P2 subset:
> exact physical row/grid topology, canonical rectangular merges with blank
> covered cells, safe per-side borders, plain multi-paragraph cells, and closed
> run-level rich text. A rich paragraph contains non-empty `runs`; each run
> requires `text` and may use only
> `bold` / `italic` / `underline` / `strike` / `color` / `font_size` /
> `font_family` / `lang` / `alt_lang`. Presentation-only source run XML
> normalizes, while relationship-bearing text, extensions, line breaks, fields,
> tabs, bullets, broken text topology, noncanonical merges, and unsafe direct
> formatting remain fallback-only. Imported classic charts
> additionally cover verified column/line/area combos, canonical OHLC stock,
> area date-axis cases, verified scatter/bubble axes, radar, safe `of_pie`
> `serLines`, and the closed axis/title/legend plus bar-gap/overlap normalization
> cases. The importer also accepts the seven closed ChartEx data models:
> treemap, sunburst, histogram, pareto, box-whisker, waterfall, and funnel.
> ChartEx data topology is retained for native read-back, but style, axis,
> labels, and binning details may normalize. These additions do not create a
> full `AxisSpec`, arbitrary ChartEx import, arbitrary rich OOXML, or new
> normalized-renderer coverage; unmodeled semantics continue to fail closed
> without reducing existing active-marker SVG-to-native conversion.

**Optional animation flags** (page transitions are on by default; per-element entrance is off by default — turn it on only when the user asks for it):
- `-t <effect>` — page transition. Default `fade`. Options: `fade` / `push` / `wipe` / `split` / `strips` / `cover` / `random` / `none`. `none` removes only the visual transition; an explicit automatic advance remains valid.
- `-a <effect>` — per-element entrance animation. **Default `none`** — pages appear as a whole, no auto-firing element builds (the unsolicited cascade reads as the "AI deck" tell). Opt in with `auto` (map effect from group id: chart→wipe, card-/step-/pillar-→fly, title/takeaway→fade; image-like ids `hero` / `figure-` / `image` / `img-` / `kpi` cycle a richer pool — zoom / dissolve / circle / box / diamond / wheel — so multiple images vary across the deck), a specific effect like `fade`, or `mixed` for the legacy 16-effect cycle. Requires top-level `<g id="...">` groups (already required by Executor).
- `--animation-trigger {on-click,with-previous,after-previous}` — Start mode (matches PowerPoint's animation-pane Start dropdown). Default `after-previous` (click-free cascade; pace via `--animation-stagger`). Use `on-click` for presenter-paced reveals, or `with-previous` for all-at-once.
- `--animation-config <path>` — optional object-level sidecar. Default: `<project_path>/animations.json` when present.
- `--auto-advance <seconds>` — kiosk-style auto-play. Click remains enabled, so click or timer may advance the slide.

**Animation compatibility gate**: the default element animation remains `none`.
When animation is enabled, unknown effects/modes/triggers, invalid numeric or
order values, missing slide/group references, and explicit structural layer,
static-role, or static-placeholder targets fail export; they never downgrade
or disappear silently. An explicit
sidecar group may override only the legacy chrome-name heuristic. `random`
resolution is stable for the same effective input; with `--conversion-trace`,
its resolved rows are written to the trace. Generated export performs per-slide semantic
read-back plus package timing/`p:cTn`/`p:spTgt` validation. Narration merges
audio timing into the existing DOM and preserves animation rows. Direct-PPTX
routes preserve source object animation, compare its object-animation fingerprint
before/after allowed edits, and validate structure; they do not author
animation effects. The exact 22 tuples and OOXML rules live in
[`scripts/docs/pptx-animations.md`](../scripts/docs/pptx-animations.md).

**Optional custom animations** (only when the user asks to tune animation order/effects/timing for specific objects):

Run the standalone [`customize-animations`](../workflows/customize-animations.md) workflow. Default export applies page transitions but no per-element entrance animation; create `animations.json` (or pass `-a auto`) only when the user asks for element animation or object-level customization.

**Optional recorded narration** (only when the user asks for narrated/video export):

Run the standalone [`generate-audio`](../workflows/generate-audio.md) workflow. The AI picks a narration backend (`edge` by default, or a configured cloud provider such as ElevenLabs / MiniMax / Qwen / CosyVoice for high-quality or cloned voices), asks the user once (backend + voice + rate/settings + embed-or-not, all with recommended values), then executes `notes_to_audio.py` and (if chosen) re-exports the PPTX with `--recorded-narration audio`.

Do NOT call `notes_to_audio.py` directly without going through the workflow — `--voice` / `--voice-id` is required and the workflow produces the locale/provider-aware recommendation that makes the choice meaningful.

Full effect list, anchor logic, and limits: [`references/animations.md`](../references/animations.md).
The compatibility contract covers PowerPoint OOXML; do not promise identical
animation playback in Keynote or other presentation applications.
