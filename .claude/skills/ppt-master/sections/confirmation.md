# Strategist Confirmation — Confirm UI Orchestration (Step 4, full lane)

> On-demand section of [`SKILL.md`](../SKILL.md). Load it only when the trigger below holds. Paths in commands are relative to the skill root (`${SKILL_DIR}`). Moved verbatim from the former monolithic `SKILL.md`; the gate owner is still `SKILL.md`.

**Trigger**: the full lane's Step 4 confirmation. The compact lane confirms in chat per `SKILL.md` and does not load this file.

---

## Step 4: Confirm UI orchestration

**Strategist confirmation stage** (full template: `templates/design_spec_reference.md`):

⛔ **BLOCKING**: present the Strategist confirmation stage and **wait for explicit user confirmation or modification** before outputting Design Specification & Content Outline. This is the single core confirmation gate — once the final confirmation lands, all subsequent steps proceed automatically. The default Confirm UI delivers the gate in **one single-pass page** (every field authored up front, confirmed at once; see below); the chat fallback mirrors the same single bundle. The staged three-stage flow remains available only when the user explicitly asks to confirm stage by stage ([`scripts/docs/confirm_ui.md`](../scripts/docs/confirm_ui.md)).

1. Canvas format
2. Page count range
3. Target audience
4. Style objective
5. Template adherence — `strict` / `adaptive` (only when Step 3 loaded a deck/layout template)
6. Color scheme
7. Icon usage approach
8. Typography plan, including formula rendering policy
9. Image usage approach

**Confirm UI Auto-Launch (Mandatory — default visual confirmation surface)**: by default the Strategist confirmation stage is presented through an interactive local page as **one single-pass session** — the AI authors every recommendation up front (direction anchors, design system, images / execution) and the page renders all sections at once; the user adjusts any field and confirms once. Color swatches, live font previews, icon samples, image-style reference previews, and candidate picks appear where they help judgment; the chat path is the always-valid fallback. [`scripts/docs/confirm_ui.md`](../scripts/docs/confirm_ui.md) owns the schema, server lifecycle, port strategy, and fallback details; this section keeps the orchestration contract. The field groups:

| Group | Fields | Anchored by |
|---|---|---|
| **direction anchors** | `template` *(deck and design-pack card; free-design default — leads the page, a deck pick re-defaults the anchors below it; locked informational when Step 3 already installed a template)* · `template_adherence` *(only when Step 3 loaded a deck/layout template, or a deck card is selected)* · canvas · audience + core message + `content_divergence` + `delivery_purpose` *(PPT only — omitted on non-PPT canvases)* (all §c key info) · `mode` + `visual_style` | the source + user intent |
| **design system** | page count · color · typography (font + size) · icons · formula policy | the direction anchors |
| **images / execution** | image usage · generated-image style · AI-image generation path · generation mode · refine-spec toggle | direction + design system |

> **Why this order.** Design-system fields are anchored by the same few choices (`visual_style` anchors color / icon / typography; `delivery_purpose` sets the body size, page density, **and** the page-count recommendation); image strategy depends on the visual direction and the color system — its palette is color behavior only, while final HEX values follow the confirmed color. Author the bundle in that dependency order so it is internally coherent. Page count is a **derived** field (content volume × `delivery_purpose`). Coherence with the user's *real* choices is restored after the single confirmation: the page's client-side cascades re-default declared fields on a deck pick, and the mandatory reconciliation rule below re-derives downstream fields the user did not edit when an anchor changed.

Steps:

1. **Write the complete recommendations** to `<project_path>/confirm_ui/recommendations.json` with **no top-level `stage` key** — the page then renders every section in one pass (the `stage` selector is reserved for the explicit staged flow). One authoring pass carries all fields. Enumerable fields name a recommended canonical `id` in a `recommend` block (the page lists common options from `confirm_ui/static/catalogs.json`): `canvas` / `mode` / `visual_style` / `delivery_purpose` / `icons` / `formula_policy` / `image_usage` (source-id array; `none` exclusive) / `image_ai_path` (only when `image_usage` includes `ai`) / `generation_mode`. `visual_style` also carries the ≥3-style `visual_style_spectrum` (safe / shifted / bold — same hard rule as h.5). When Step 3 loaded a deck/layout template, also set `recommend.template_adherence` to `strict` or `adaptive`; omit the field entirely for free design and brand-only templates so the page does not display it. Always set `recommend.template` for the template card: a deck id from `decks_index.json` only when the content genuinely matches that deck's use cases, otherwise `"free"` (the honest default — see strategist.md §1). When a template is already installed via an explicit path the card renders locked and the key may be omitted. `audience` and `content_divergence` are plain `{ "value": "<free text>" }` (`content_divergence`: how closely to follow the source vs how freely to reshape it — blank = balanced; facts stay sourced at every level; consumed for `§IX`, recorded in `design_spec.md §I`, never written to `spec_lock.md`). `page_count` follows content volume × the recommended `delivery_purpose`. `color` and `typography` are **generative ≥3-candidate** fields (a hard-locked field — e.g. the install-local Pretendard typography lock or a template-declared skin — is an honest-shortfall case: author the single locked plan instead of 3) (color: core `palette` with background/secondary_bg/primary/accent/secondary_accent/body_text; typography: CJK + Latin for `heading` and `body` with `css` preview stacks, topic-matched `sample_*` texts, and `body_size` in **px** — one fixed value per recommended `delivery_purpose`: `text` 20 / `balanced` 24 / `presentation` 32). When `image_usage` includes `ai`, `image_strategy.candidates` carries **exactly three non-custom** h.5 rendering × palette recommendations (the page adds the fourth Custom card itself), with usage rationale in `image_notes`. Include `refine_spec` (recommended boolean). Set `lang` to the page language (`zh` / `en` / `ja` / `ko`); visible text matches `lang`, or provide multilingual `name_zh` / `name_en` / `name_ja` / `name_ko` + `note_zh` / `note_en` / `note_ja` / `note_ko` — when the user's language is Japanese or Korean, set `lang: "ja"` / `lang: "ko"` and always include the matching `_ja` / `_ko` variants (labels resolve in the page language first, so missing `_ja` / `_ko` labels silently render in English). Full schema: [`scripts/docs/confirm_ui.md`](../scripts/docs/confirm_ui.md).
2. **Launch + wait for the confirmation (the ⛔ BLOCKING wait).** Background launch; the parent returns when the page writes the final `result.json` (`status: confirmed`). **Long tool timeout — 600000 ms** (the `--wait` ≈590 s budget):
   ```bash
   python3 ${SKILL_DIR}/scripts/confirm_ui/server.py <project_path> --daemon --wait
   ```
   Page opens at the launch-log URL such as `http://127.0.0.1:5050` — the **same port as the Step 6 live preview** (they never run at once: this page shuts down at the end of Step 4). If 5050 is held, the launcher **auto-advances** (5051, …) — read the actual URL from the launch log and report it. **Launch or wait failure is non-fatal**: if it fails or times out (flask missing, port blocked, no GUI / remote / web host), do **NOT** troubleshoot — **on any non-zero exit, re-check `result.json` once** for a fresh `status: confirmed` before dropping to the chat fallback. Confirmed sizes are **already px** (the system is px-only — no pt anywhere, no conversion): write `result.json` `typography.body_size` / `sizes` into `design_spec.md` / `spec_lock.md` / SVG verbatim. `generation_mode: "split"` / `refine_spec: true` are explicit user choices.
3. **Reconcile the confirmation before writing the spec (Mandatory — same turn).** Read `result.json`. **First check the [gallery handoff](../workflows/routing.md#gallery)**. A pack selection returns to routing before any installation. **Deferred template install**: if the result carries `template: "<deck_id>"` and no template is installed yet, first run the Step 3 deferred install for that deck (same kind matrix + structured preflight — no bypass); on preflight failure report in chat and let the user re-pick instead of silently downgrading. Then apply the "Upstream override → re-derive untouched downstream" rule below: when the user changed an anchor (or picked a deck template), re-derive only the downstream fields the user did not themselves edit; every value the user set stays verbatim. Spot-illustration lean is **not** a confirmation field: it derives from the locked `visual_style`'s illustration propensity and is expressed only in `image_notes` rationale. Generated-image style palettes are **color behavior only**; final image colors follow the confirmed `color`.
4. **Close the confirm page (Mandatory cleanup — every path).** Shut the server down before leaving Step 4 so it cannot keep holding port 5050 (which Step 6 live preview reuses):
   ```bash
   python3 ${SKILL_DIR}/scripts/confirm_ui/server.py <project_path> --shutdown
   ```
   **Idempotent and required regardless of whether Confirm was clicked**: clicking Confirm already shuts the page down (then a no-op); the chat-fallback path leaves it running. Run it after reading the confirmation, before Step 5.

**Always also print the recommendations + URL in chat** as the always-valid fallback. **The chat fallback is a single bundle too**: if the page never opens or the wait times out with no fresh result, present the full recommendation bundle in chat → get one confirmation → take those values (step 3 reconciliation still applies). Either path converges. (Only an explicit user request for stage-by-stage confirmation uses the staged flow — stage schema, waits, and progression guard in [`scripts/docs/confirm_ui.md`](../scripts/docs/confirm_ui.md).)

**Honoring the confirmation (result.json is authoritative — Mandatory)**: the confirmed values **override your own recommendations** when you write `design_spec.md` / `spec_lock.md`. A user who changed any field changed it on purpose. In particular, map `image_usage` to §VIII `Acquire Via` (its value names differ from §h options — translate). `image_usage` may be either a legacy single string or a Confirm UI multi-select array; for arrays, apply every selected source. `image_notes`, when present, is a user-authored image intent note that Strategist must honor while assigning per-page §VIII rows:

| `result.json.image_usage` | §VIII `Acquire Via` | h.5 + Step 5 generation |
|---|---|---|
| `ai` | `ai` rows | Run h.5 (lock rendering + palette); Step 5 generates |
| `web` | `web` rows | None |
| `provided` | **`user`** rows | None — never generate |
| `placeholder` | `placeholder` rows | None |
| `none` | no image rows (§h option A) | None |
| Legacy custom prose | Infer the intended rows from the prose | Run h.5 only if the prose includes AI |

When the confirmed `image_usage` does not include `ai` (and no legacy custom prose includes AI), do **NOT** run h.5, do **NOT** write `ai` rows, and do **NOT** generate images in Step 5 — regardless of what you recommended. `none` is exclusive: if confirmed, write no §VIII image rows. The same "confirmed value wins" rule applies to every field (color → §III, typography → §IV, etc.).

**Small spot illustrations are a Strategist judgment, not a confirmation field.** The user chooses image *source* through `image_usage`; whether the deck leans into decorative illustrations is anchored by the locked `visual_style`'s **illustration propensity** (`core` / `supportive` / `sparse`), expressed only in the `image_notes` rationale — never a new confirmation control. An explicit user request to use or skip illustrations overrides that default either way; `image_usage: none` still wins (write no illustration rows); and source still comes from `image_usage` — a `core` style does not silently generate AI spots when the user did not pick AI. They are ordinary §VIII image rows (`Type: Illustration` / `Illustration Sheet`) using normal `Acquire Via` values. If the plan needs ≥3 same-family AI spot illustrations, use the `ai` Illustration Sheet + `slice` workflow by default; do not generate one AI image per spot. Full rule + precedence: [`references/strategist-images.md`](../references/strategist-images.md). Use them on suitable pages and omit them where they would weaken clarity.

**Upstream override → re-derive untouched downstream (Mandatory — every single-pass confirmation).** Anchors and downstream fields are confirmed **together**, so "confirmed value wins" governs each field's *own* value — never recompute a value the user set (a size, canvas, or palette they edited stays verbatim). But the `result.json` can carry a changed **anchor** beside downstream fields still holding your original — now incoherent — recommendation (e.g. switched to `dark-tech` while the light palette you proposed is untouched). Before writing the spec, reconcile: when the user changed an anchor, re-derive the downstream fields the user did **not** themselves edit so they realize the new anchor; fields the user pinned stay as confirmed.

| Anchor the user changed | Re-derive (only the downstream fields the user left at your recommendation) |
|---|---|
| `template` (free → deck id — deferred install ran) | color palette + typography from the deck-declared skin (including any body-baseline lock / native type ramp) |
| `visual_style` (§d Layer 2 — anchors e–h) | color neutral tiers (§e), icon library / stroke (§f), typography character (§g), image rendering (§h.5) |
| `mode` (§d Layer 1) | outline structure + register (§IX) |
| `delivery_purpose` (§g) | body baseline + per-page density / rhythm (§6.1) |
| `audience` / core message (§c) | tone across e–h, outline emphasis (§IX) |
| `color` HEX (§e) | h.5 palette (re-filter for the new HEX) |

Reconcile **without a new blocking wait** — fold the coherent values into `design_spec.md` / `spec_lock.md` and state the adjustment in the §8 next-step handoff (e.g. "you switched to `dark-tech`; the light palette you had left no longer fit, so background / accent were re-derived — tell me if you wanted the original"). Canvas is the explicit exception: font sizes are deliberately **not** rescaled on a canvas change (see strategist §g).

**Opt-out**: if the user has said they don't want the page (e.g. "不要网页" / "just confirm in chat" / "纯聊天确认"), skip the launch entirely (step 2) and present the Strategist confirmation stage in chat as before — steps 1, 3, 4 still apply (recommendations summary in chat; wait for the reply; reconcile; shutdown is a no-op).

The page is a **confirmation surface only** — Strategist still authors every recommendation; the page never generates content.

**Mandatory — split-mode note** (not a separate confirmation): after listing the Strategist confirmation stage details, you MUST append exactly one short line (rendered in the user's language, prefixed with 💡) about generation mode. Pick the variant by qualitative read of upstream-load signals — recommended page count, source-material bulk, whether `topic-research` ran with substantial web-fetch accumulation:

| Signal read | Line content |
|---|---|
| Heavy (long page count / bulky sources / heavy web-fetch accumulation) | State estimated page count and large source size; recommend switching to [split mode](../workflows/resume-execute.md) after Step 5 — stop this chat, open a fresh window and input `继续生成 projects/<project_name>` to enter the execution session (SVG generation + export); no response or "continue" = default continuous mode. |
| Normal (default) | State scale is moderate, default continuous mode generates in one go; if mid-way window switch is desired, input `继续生成 projects/<project_name>` after Step 5 to switch to [split mode](../workflows/resume-execute.md). |

This line is required output every run — the user must always see the mode choice exists. Whether to act on it is the user's call. When the Confirm UI is used, this choice also appears as the in-page generation-mode toggle and is captured in `result.json` (`generation_mode`); the chat-summary fallback still prints this line.

**Mandatory — spec-refinement note** (not a separate confirmation): after the split-mode line, you MUST append one short opt-in line (rendered in the user's language, prefixed with 💡) telling the user they may **refine the spec first** — Strategist will produce the full design spec, then stop for review/revision of any part of it before any generation, via the [refine-spec](../workflows/refine-spec.md) workflow. Default is OFF: no request → the spec is written in one go and the pipeline auto-proceeds as usual. Only when the user explicitly asks in chat (e.g. "refine the spec first") or confirms `refine_spec: true` through Confirm UI does the [refine-spec](../workflows/refine-spec.md) workflow take over after the Strategist confirmation stage. This line, like the split-mode line, is required output every run — the user must see the choice exists; whether to act on it is theirs. When the Confirm UI is used, this choice also appears as the in-page refine-spec toggle and is captured in `result.json` (`refine_spec`); the chat-summary fallback still prints this line.
