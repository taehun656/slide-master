# Confirm UI — `recommendations.json` Authoring Subset

> The fields Strategist needs to write `<project_path>/confirm_ui/recommendations.json` for the default single-pass page. Server lifecycle, ports, catalogs, the staged flow, and page behavior live in [`confirm_ui.md`](./confirm_ui.md); read that file only when the launch fails in an unexpected way, the user asks for stage-by-stage confirmation, or you edit the page itself.

**Trigger**: Full-lane SKILL.md Step 4, before launching `confirm_ui/server.py`. The Compact lane writes no `recommendations.json`.

---

## 1. Single-pass file

**Hard rule**: omit the top-level `stage` key — the page then renders every section at once and one **Confirm** writes `result.json` with `status: "confirmed"`.

```json
{
  "lang": "ko",
  "recommend": {
    "canvas": "ppt169",
    "template": "free",
    "mode": "briefing",
    "visual_style": "swiss-minimal",
    "icons": "tabler-outline",
    "image_usage": ["none"],
    "formula_policy": "mixed",
    "generation_mode": "continuous",
    "delivery_purpose": "balanced"
  },
  "page_count":         { "value": "2" },
  "audience":           { "value": "..." },
  "content_divergence": { "value": "" },
  "image_notes":        { "value": "..." },
  "color": {
    "selected": 0,
    "candidates": [
      { "name_ko": "...", "note_ko": "...", "name_en": "...", "note_en": "...",
        "palette": { "background": "#FFFFFF", "secondary_bg": "#F4F6F8", "primary": "#1A3A6B",
                     "accent": "#E8A317", "secondary_accent": "#4A7BB5", "body_text": "#1D2430" } }
    ]
  },
  "typography": {
    "selected": 0,
    "candidates": [
      { "name_ko": "Pretendard 고정", "note_ko": "...",
        "sample_heading": "주제 제목 예시", "sample_heading_latin": "Topic Title",
        "sample_body": "핵심 메시지 요약", "sample_body_latin": "Key message summary",
        "heading": { "cjk": "Pretendard", "latin": "Pretendard", "css": "Pretendard, 'Malgun Gothic', sans-serif" },
        "body":    { "cjk": "Pretendard", "latin": "Pretendard", "css": "Pretendard, 'Malgun Gothic', sans-serif" },
        "body_size": 24 }
    ]
  },
  "visual_style_spectrum": [
    { "id": "swiss-minimal", "tag_ko": "...", "note_ko": "...", "tag_en": "...", "note_en": "..." },
    { "id": "editorial",     "tag_ko": "...", "note_ko": "...", "tag_en": "...", "note_en": "..." },
    { "id": "brutalist",     "tag_ko": "...", "note_ko": "...", "tag_en": "...", "note_en": "..." }
  ],
  "refine_spec": { "value": false }
}
```

---

## 2. Field Rules

| Field | Rule |
|---|---|
| `lang` | `zh` / `en` / `ja` / `ko`. For `ja` / `ko`, always add the matching `name_*` / `note_*` / `tag_*` variants — missing ones render in English. |
| `recommend.*` | Canonical catalog ids (`static/catalogs.json`). `canvas` / `mode` / `visual_style` / `icons` also accept a free custom string. |
| `font_pair` | Optional null (original) or object with installed family names `title` and `body`. Presets include integer `title_weight` and `body_weight` together. Keep these when handing off. Legacy pairs omit both and use a bold title. Preserve through staged confirmation and gallery handoff. Apply only after final confirmation. |
| `copy_mode` | Korean body only. `rewrite` (default), `review` or `skip`. Persist across stages and gallery handoff. |
| `pack_route` | For a pack selection, P1 = native fill, P2 = style, ask = return to the discriminator. See [gallery routing](../../workflows/routing.md#gallery). |
| `recommend.template` | A selected design-pack slug or deck id from `templates/decks/decks_index.json` only when the content genuinely fits that deck; otherwise `"free"`. Omit when a template is already installed (locked card). |
| `recommend.template_adherence` | `adaptive` / `strict` only when Step 3 loaded a deck/layout template; omit otherwise. |
| `recommend.delivery_purpose` | `text` / `balanced` / `presentation` (PPT only). |
| `recommend.image_usage` | Source-id array from `ai` / `web` / `provided` / `placeholder` / `none` (`none` exclusive). Put the strategy prose in `image_notes.value`, never a custom string. |
| `recommend.image_ai_path` | Only when `image_usage` includes `ai`: `auto` / `codex` / `api`. |
| `recommend.generation_mode`, `refine_spec` | Mirror the split-mode and spec-refinement lines (`continuous` / `split`; boolean). |
| `page_count` | Derived from content volume × delivery purpose. |
| `content_divergence` | Free text the user fills; leave `""` — never recommend it. |
| `color.candidates` | ≥ 3, each with the six-role `palette` (`background`, `secondary_bg`, `primary`, `accent`, `secondary_accent`, `body_text`). A template-declared skin is the single locked plan. |
| `typography.candidates` | Pretendard lock → exactly one candidate (honest shortfall). `body_size` in px: `text` 20 · `balanced` 24 · `presentation` 32. Optional `sizes: { "title", "subtitle", "annotation" }` in px. Samples are topic-matched. |
| `visual_style_spectrum` | ≥ 3 catalog ids spanning safe / shifted / bold, each with a temperament `tag_*` and analogy `note_*`; `recommend.visual_style` equals the safe pick. Omit when the user already named a style. |
| `image_strategy.candidates` | Only when `image_usage` includes `ai`: exactly 3 non-custom `{ name, rendering, palette, visual, color, mood }` entries from Strategist h.5. The page adds the Custom card. |

**Forbidden — units**: no `pt`, no `body_size_pt` / `sizes_pt`; every size is unitless px.

---

## 3. Reading `result.json`

| Key | Use |
|---|---|
| `status` | `confirmed` = the final single-pass result. Anything else is not a confirmation. |
| `canvas`, `mode`, `visual_style`, `icons`, `delivery_purpose`, `formula_policy`, `template`, `template_adherence` | Confirmed ids (or a custom string) — write verbatim. |
| `page_count`, `audience`, `content_divergence` | Free text. |
| `color` | `{ name, palette }`, or `{ name: "custom", custom: "<text>" }` to interpret. |
| `typography` | `{ heading, body, body_size, sizes }` in px — write verbatim, never recompute. |
| `image_usage`, `image_notes`, `image_ai_path`, `image_strategy` | Map per the strategist card; `image_ai_path` / `image_strategy` exist only with `ai`. |
| `generation_mode`, `refine_spec` | `split` / `true` are explicit user opt-ins. |
