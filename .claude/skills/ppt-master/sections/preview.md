# Live Preview, Pixel Check, and Annotations (Steps 6–7, full lane)

> On-demand section of [`SKILL.md`](../SKILL.md). Load it only when the trigger below holds. Paths in commands are relative to the skill root (`${SKILL_DIR}`). Moved verbatim from the former monolithic `SKILL.md`; the gate owner is still `SKILL.md`.

**Trigger**: the full lane's Step 6 start, the selective pixel check, or a user request about preview / annotations / browser edits. The compact lane runs no preview server.

---

## Step 6: Live preview auto-startup (full lane)

**Live Preview Auto-Startup (Mandatory)**: before the first SVG, automatically start the browser editor in live mode and keep it running continuously through Executor + Step 7 export:
```bash
python3 ${SKILL_DIR}/scripts/svg_editor/server.py <project_path> --live --daemon
```
- Start it immediately when Executor begins; `svg_output/` may be empty. Editor opens at the launch-log URL such as `http://127.0.0.1:5050`; if another project already holds it, the launcher **auto-advances to the next free port** — read the actual URL from the launch log and report that.
- Treat the launch URL as a checkpoint value: before writing the first SVG, either report the actual URL from the launcher or state the launch failure explicitly. Do not silently continue while claiming preview is available.
- Run it as a long-running side process/session; do not wait for it to exit before generating SVG pages. Do not wait for user confirmation after startup.
- **Service must keep running** until one of: (a) the user clicks **Exit preview** in the browser, or (b) the user explicitly asks in chat to stop it. Generation continues even if the user closes the editor.
- **Do NOT read or apply submitted annotations during generation.** Users may annotate at any time, but Executor proceeds without touching them. The window to apply annotations opens only after Step 7 completes — see [`workflows/live-preview.md`](../workflows/live-preview.md).
- The editor also supports **staged direct edits** (text content + SVG element attributes previewed immediately, then written to `svg_output/` only when the user clicks **Apply changes**; `Ctrl+Z` / Undo drops staged edits) alongside annotation; re-export stays chat-driven. Full scope and editor details: see [`workflows/live-preview.md`](../workflows/live-preview.md) Notes.

## Step 6: Selective pixel check (full lane)

**Selective pixel check (automatic, non-blocking)** — after the gate reaches 0 errors: if any page carried `text geometry:` findings, or overlays text on a full-bleed hero / scrim or a low-opacity watermark (the static checker exempts those zones, so arithmetic alone cannot clear them), render just those pages and eyeball them:

```bash
python3 ${SKILL_DIR}/scripts/visual_review.py <project_path> --pages <tokens> --server-url <live-preview URL>
```

The Step 6 live-preview server is already running — pass its actual URL from the launch log. Read each rendered PNG from `<project_path>/.preview/` and fix any real overlap / overflow by hand-editing the SVG (main agent; discipline rules 6 and 9 apply — no sub-agents, no script-generated SVG). If playwright or the server is unavailable, skip silently — the static gate stands alone. This pass is automatic and never a user stop; the full-rubric [`visual-review`](../workflows/visual-review.md) workflow remains opt-in.

## Step 7: Preview, annotations, and browser edits

> **Post-export annotation window**: the preview service from Step 6 typically remains running after export. If the user submitted annotations in the browser (during Executor or after export) and now asks to apply them — they may quote the browser prompt (`Changes saved to svg_output...` / `修改已保存到 svg_output...`), say "apply my annotations" / "应用注解" / equivalent — run [`live-preview`](../workflows/live-preview.md) Step 2 to apply and re-export. Annotations submitted during generation are also handled here, not earlier.

> **Direct edits in the browser**: the user may also stage text / SVG attribute edits in the preview. These land in `svg_output/` only after the user clicks **Apply changes**. If they ask to "re-export" / "重新导出" after applying such edits, just re-run Step 7.2–7.3 (finalize + export); no annotation-application step is needed unless they also saved AI-needed annotations.

> **Preview not running?** Any time the user mentions "live preview", "preview", "看效果", or wants to select/click a slide element and the service is not running, run [`live-preview`](../workflows/live-preview.md) Step 1 to start it. If the service is already running, just point them at the URL — do not restart.

## Local `svg_final/` preview

- Local preview: `python3 -m http.server -d <project_path>/svg_final 8000` (run Step 7.2 first — `svg_final/` is deferred by default)
