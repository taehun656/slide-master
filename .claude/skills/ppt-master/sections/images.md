# Image Facts and Acquisition (Steps 4–7)

> On-demand section of [`SKILL.md`](../SKILL.md). Load it only when the trigger below holds. Paths in commands are relative to the skill root (`${SKILL_DIR}`). Moved verbatim from the former monolithic `SKILL.md`; the gate owner is still `SKILL.md`.

**Trigger**: `images/` is non-empty, formula PNGs were rendered, or the confirmed `image_usage` is anything other than `none`.

---

## Step 4: Image facts and early background launch

If the user provided images or formula PNGs were rendered, run analysis **before outputting the design spec**. It writes `analysis/image_analysis.csv` — the authoritative regenerated image-fact view in the `analysis/` folder, which MUST be read before authoring §VIII:
```bash
python3 ${SKILL_DIR}/scripts/analyze_images.py <project_path>/images
```

> 🔁 **Image facts are regenerated on demand, never a durable store.** `images/` is a live working folder — pictures are extracted from the source at import, the user may drop or replace files at any time, and Step 5 writes web/AI images into it. The single source of truth is therefore the **current contents of `images/`**, and `analysis/image_analysis.csv` is a *regenerated view* of it, not a fact to keep in sync. Re-run `analyze_images.py <project_path>/images` immediately **before any step that reads image facts** so the view reflects the live folder: before the §h image-usage recommendation (see [strategist.md](../references/strategist.md) §h), here before authoring §VIII, after Step 5 acquisition (so web/AI files join the view), and again any time the user says they added or replaced images. This is the staleness strategy — re-derive on use, no cache to invalidate.

> ⚠️ **Image handling**: NEVER directly read / open / view image files (`.jpg`, `.png`, etc.). All image info comes from `analyze_images.py` output (`analysis/image_analysis.csv`) or the Design Spec's Image Resource List.

**Early background image launch (Mandatory when the confirmed `image_usage` includes `ai` and/or `web`)**: acquisition wall-clock must overlap spec writing, not block Step 6. Fix the §VIII image resource plan first — rows, filenames, per-row intent — then launch acquisition as background processes and keep authoring while they run:

1. Read `references/image-base.md` plus the path-specific reference(s) for the confirmed sources (`references/image-generator.md` for `ai`, `references/image-searcher.md` for `web`) — the same files Step 5 loads; Step 5's re-read is then a no-op.
2. Write `<project_path>/images/image_prompts.json` (ai rows — the §VIII manifest contract is unchanged) and/or `<project_path>/images/image_queries.json` (≥2 web rows), then launch **in the background** (do NOT wait for completion):
   ```bash
   python3 ${SKILL_DIR}/scripts/image_gen.py --manifest <project_path>/images/image_prompts.json    # background process
   python3 ${SKILL_DIR}/scripts/image_search.py --batch <project_path>/images/image_queries.json    # background process
   ```
3. Continue immediately with the design spec output below. §VIII rows carry `Status: Pending` until Step 5 reconciles the background results.

The confirmed image path still wins **before any launch** (`codex` / `api` / `auto` per image-generator.md §7; `manual` skips generation entirely — launch nothing). The Path A recovery ladder and the web-switch offer move to Step 5's collection point — a failed background run is diagnosed there, never mid-spec. A single web row may use the positional `image_search.py` form. `slice` rows stay in Step 5 (sheets must finish before slicing). **FALLBACK**: if the host cannot run background processes, skip this block — Step 5 acquires in the foreground exactly as before.

## Step 5: Image Acquisition Phase (Conditional)

🚧 **GATE**: Step 4 complete; Design Specification & Content Outline generated and user confirmed. Any formula rows already have `Acquire Via: formula` and `Status: Rendered`.

> **Trigger**: At least one row in the resource list has `Acquire Via: ai`, `web`, and/or `slice`. If every row is `user`, `formula`, or `placeholder`, skip to Step 6.

**Failure recovery**: stop/continue behavior for AI/web/slice/image-readiness failures is defined in [`workflows/failure-recovery.md`](../workflows/failure-recovery.md). This Step keeps the acquisition procedure.

**Default — collection point (Step 4 already launched the background acquisition)**: when the Step 4 early launch ran, this Step collects rather than starts: check the background runs' written-back statuses (`image_prompts.json` / `image_sources.json`), run the Path A recovery ladder / web-switch offer (image-generator.md §7) only for rows the runs left `Failed`, slice sheets (step 2.5), re-run `analyze_images.py` (step 4), and complete the checkpoint. If a background run is still in flight, do NOT idle-wait here — proceed to Step 6 under its deferred-image-pages rule and finish this collection at the image-page boundary. Only when no early launch happened (confirmed `manual`, no ai/web rows, or a host without background processes) does this Step acquire in the foreground per the workflow below.

**Always load the common framework**:

```
Read references/image-base.md
```

Then **lazy-load the path-specific reference** for each row that actually needs it:

| Acquire Via | Load reference (only if any such row exists) | Run |
|---|---|---|
| `ai` | `references/image-generator.md` | write `<project_path>/images/image_prompts.json`, then follow `image-generator.md §7 Path Selection` (codex → API backend → web-sourcing switch → user-drop) |
| `web` | `references/image-searcher.md` | `python3 ${SKILL_DIR}/scripts/image_search.py ...` (≥2 web rows → `--batch images/image_queries.json`) |
| `slice` | `references/image-generator.md` §4.3 | derived — **after** the parent `ai` sheet row is `Generated`, run `python3 ${SKILL_DIR}/scripts/slice_images.py <project_path>/images/<sheet>.png --grid RxC --names ... --trim --alpha` (see workflow step 2.5) |
| `user` / `formula` / `placeholder` | (skip) | (skip) |

A deck with only `ai` rows never loads `image-searcher.md`; a deck with only `web` rows never loads `image-generator.md`. A mixed deck loads both, processes each row through its own path, and writes both `image_prompts.json` and `image_sources.json`.

> ⚠️ **In-pipeline ai rows MUST use the manifest contract** — even when only 1 ai row exists. Always write `images/image_prompts.json` first, then execute the ladder from `image-generator.md §7`: Path A codex (with install/login recovery + retry) → Path B API backend (only when a key is already configured) → web-sourcing switch → user-drop. The manifest is a machine/audit artifact — never hand its prompts to the user, and render no Markdown sidecar. The positional form (`image_gen.py "prompt" ...`) is reserved for **out-of-pipeline one-off testing / single-image fixups** — it skips the manifest, leaving no audit trail.

> ⚠️ **web path — batch multiple rows**: when ≥2 rows are `Acquire Via: web`, write all queries into `images/image_queries.json` and run `image_search.py --batch` once (concurrent acquisition, status written back), instead of one CLI call per row. A single web row may use the positional single-query form. See [image-searcher.md](../references/image-searcher.md) §5.

> 💡 **ai path — spot illustrations as one sheet**: when the §VIII image resource plan needs ≥3 same-family spot illustrations as decorative accessories, generate **one grid sheet** (a single `ai` sheet row) instead of one row per element, then slice it (workflow step 2.5 below). Choose sheet geometry from intended placement: `1xN` / `Nx1` are useful for extreme portrait / landscape cells, and a designed `MxN` grid is valid when its cell ratio fits the planned elements. The sheet row is generated but not placed; each cut **element row** (`Acquire Via: slice`) is placed and must appear in `spec_lock.md images`. One generation = one coherent style across all pieces. Resource contract + the geometry rules: [image-generator.md](../references/image-generator.md) §4.3.

> ⚠️ **Honor the confirmed image path before running any generation command**: a confirmed choice other than `auto` wins, whether it came from chat (canonical) or, when the page was used, `result.json.image_ai_path`. `codex` forces Path A only (unrecovered failure → web/user-drop, never the API backend); `api` forces Path B. Legacy values: `host-native` reads as `auto`; `manual` skips generation entirely — go straight to the user-drop handoff, never run `image_gen.py --manifest`. Full selection rule: [image-generator.md](../references/image-generator.md) §7 Path Selection.

Workflow:

1. Extract all resource rows from the design spec and group them by `Acquire Via`; rows with `Status: Pending` or `Status: Failed` and `Acquire Via ∈ {ai, web, slice}` must all reach a terminal state **before the first image-placing page is authored**. Executor MAY start on image-less pages while a background acquisition finishes (Step 6 deferred-image-pages rule); a foreground acquisition completes all rows here before Step 6
2. Generate prompts (ai rows) and/or run search (web rows) per [image-base.md](../references/image-base.md) §3 dispatch table
2.5. **Slice any spot-illustration sheets (only if `slice` rows exist).** For each generated `ai` **sheet** row, run `slice_images.py` (grid + the element `--names` matching the `slice` rows, `--trim --alpha`) so every element file lands in `images/`; mark each `slice` row `Generated`. A sheet still in `Needs-Manual` cannot be sliced — leave its `slice` rows `Needs-Manual` and surface them at the Step 7 readiness gate. Contract: [image-generator.md](../references/image-generator.md) §4.3.
3. Verify every row reaches a terminal status: `Generated` (ai success / sliced element), `Sourced` (web success), or `Needs-Manual`. `Failed` is not a terminal status: it means the current run did not generate that item, but the item remains retryable. The agent must resolve every residual `Failed` item by rerunning the confirmed path or marking it `Needs-Manual` before Executor starts
4. Re-derive image facts now that web / AI / sliced files are in the folder — `python3 ${SKILL_DIR}/scripts/analyze_images.py <project_path>/images` — so `analysis/image_analysis.csv` reflects every acquired image **including the sliced elements** (real measured sizes) before the Executor lays them out. Image facts are regenerated on use, never a stale store (see Step 4's image-facts note).

**✅ Checkpoint — Confirm acquisition attempted for every row**:
```markdown
## ✅ Image Acquisition Phase Complete
- [x] image_prompts.json created (when any ai rows processed)
- [x] Path A recovery guidance printed and retried (only when Path A failed on a fixable cause)
- [x] image_sources.json created (when any web rows processed)
- [x] Spot-illustration sheets sliced (when any `slice` rows exist); every element file present in `images/` and listed in `spec_lock.md images`
- [x] Each row: status is `Generated` / `Sourced` / `Needs-Manual` (no `Pending` or `Failed` remaining)
- [x] analyze_images.py re-run so image_analysis.csv covers the acquired web / AI / sliced images
```

**Default — auto-proceed to Step 6.** Only when the user's Step 4 response explicitly opted into split mode (in chat or via Confirm UI `result.json` with `generation_mode: "split"`), first complete this Step's collection in full (all rows terminal — a background process does not survive the session handoff), then output the planning-session handoff below and stop this conversation:

  ```markdown
  ## ✅ Planning Session Complete
  - [x] Spec: `design_spec.md`, `spec_lock.md`
  - [x] Resources: `sources/`, `images/`, `templates/`
  - [ ] **Next**: open a fresh chat window and input `继续生成 projects/<project_name>` to enter the execution session via the [`resume-execute`](../workflows/resume-execute.md) workflow.
  ```

> On acquisition failure, do NOT halt — follow the Failure Handling rule in [image-base.md](../references/image-base.md) §5: retry once, then mark the row `Needs-Manual`, report to user, and continue to the checkpoint above.

## Step 6: Image facts and deferred image pages

> Image facts: trust the `analysis/image_analysis.csv` regenerated at the end of Step 5. If `images/` changed since (the user swapped or added files), re-run `python3 ${SKILL_DIR}/scripts/analyze_images.py <project_path>/images` before laying images out — facts are re-derived on use, never a stale store (Step 4 image-facts note).

**Deferred image pages (only while a Step-4 background acquisition is still running)**: author the pages that place no §VIII image first. Before the FIRST page that places one, complete Step 5's collection: every `ai`/`web`/`slice` row terminal (recovery ladder for `Failed` rows), sheets sliced, `analyze_images.py` re-run for measured sizes. If only image-placing pages remain and rows are still generating, wait for the background run (or resolve per [`workflows/failure-recovery.md`](../workflows/failure-recovery.md)) — never lay out an image without its measured facts. Page order is otherwise the author's choice; rules 6/7 (main-agent, sequential one-continuous-pass) are unchanged — this defers *which* page comes next, not how pages are authored.

## Step 7: Image readiness gate

🚧 **Image readiness GATE** (when Step 5 left ai rows in `Needs-Manual`): every expected file must exist at `project/images/<filename>` before running 7.1.

**Failure recovery**: if a Step 7 command fails, fix the owning source artifact and resume from the failed sub-step per [`workflows/failure-recovery.md`](../workflows/failure-recovery.md). Do not restart the planning session unless the owning source changed.

> If files are missing: PAUSE and print the user-drop request — one line per missing image with its exact filename, purpose, and recommended dimensions/ratio (from `design_spec.md §VIII`) — and ask the user to place their chosen images at `project/images/<filename>`. Resume Step 7.1 only after all expected files are in place. `finalize_svg.py` and `svg_to_pptx.py` do not detect missing files at this layer — proceeding with gaps produces a deck with broken image references.

> **Spot-illustration sheets at this gate**: `slice` element files are **derived**, not placed by the user. If a sheet was `Needs-Manual` (offline), the element files do not exist yet — list the **sheet** filename (`images/<sheet>.png`) plus its element target names, and instruct: place the sheet, then run the Step 5 `slice_images.py` command for it, then re-run `analyze_images.py`, before resuming 7.1. Never tell the user to hand-place the individual element files — they only come from slicing the sheet.
