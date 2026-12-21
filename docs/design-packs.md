# Design Packs

A design pack is a vendored visual-design specification: a palette, a type scale, spacing rules and page grammar for one named look. This repository ships 60 packs, each with a native PowerPoint template.

The repository includes specs, tokens, metadata, notices and an asset manifest. Native files and WebP covers are fetched from the [read-only source fork](https://github.com/taehun656/design-diversity/tree/4435fb31c22be72eaa52463ede159aef1c18125e) on first use. Each Git blob ID must match the pinned tree. Run `python .claude/skills/ppt-master/scripts/pack_assets.py` before going offline. Preserve differing cached files elsewhere before retrying. The cache is excluded from Git. Check separate rights before redistributing templates, covers, fonts or third-party assets.

Pack material lives in two places:

- `.claude/skills/ppt-master/references/design-packs/<slug>/` — `spec.md`, `tokens.json`, `meta.yaml`, plus `design_packs_index.json` listing all packs.
- `.claude/skills/ppt-master/templates/design-packs/<slug>/template.pptx` — the pack's native template.

---

## 1. Pick a pack

Name a slug (for example `ppt-dark-tech`) or say "design pack" ("디자인 팩") in your request. If you describe a feel instead of a slug, the workflow reads the index and recommends two or three packs to choose from. Or search all 66 designs in the [gallery](../README.md) and choose P1 or P2 there. A confirmed workflow choice answers the question below.

Without a route choice the router asks one question: use the pack's catalogue look as-is, or write a new story from your material in the pack's design language. Your answer picks the route. Naming a pack alone does not answer it, and "both" is re-asked once.

---

## 2. Two routes

| | P1 pack-native | P2 pack-as-style |
|---|---|---|
| Choose it when | You want the catalogue look exactly as shown | You want a new story from your material that feels like the pack |
| Owner | `ppt-template-fill` fills the pack's `template.pptx` | The main SVG pipeline with `visual_style: pack:<slug>` |
| Content | Fitted to the pack's existing page structure | Written fresh; page structure follows your story |
| Pack supplies | The whole template: layouts, colours, fonts | Weight, size and spacing from the pack's `spec.md` §4, plus its palette — unless a template you loaded already claims the project's brand file, in which case the template's colours win and the pack contributes design language only |
| Pack prohibitions | The pack's copy rules bind the replacement text: `spec.md` §8 and the copy items of §9. An item requiring fictional companies, people, institutions, laws, places or sources — or forbidding real ones — does not override your own material; the rest of each item stays binding | The pack's copy rules (`spec.md` §8) bind every authored sentence, and the `하지 말 것` section binds every page — the rules, never the pack's own example figures. If an item disagrees with the lock on a colour or font the lock wins, and an item requiring fictional companies, people, institutions, laws, places or sources — or forbidding real ones — does not override your own material; the rest of each item stays binding |
| Fonts | The pack's own fonts are preserved | Pretendard by default; the pack's typeface is not used |
| Output | Native PPTX cloned and patched from the template | SVG-authored deck exported to editable PPTX |

---

## 3. Fonts

The table and defaults below apply unless the user confirms a [gallery font pair](font-pairing.md). In both routes the pair overrides defaults only for marked authored text and edited table cells. Fixed content keeps its original fonts.

**P1.** The filled deck keeps the pack's own fonts. PPTX does not embed fonts, so those fonts must be installed on the machine that opens the file, or the layout reflows. The pack's `meta.yaml` lists them; for `ppt-dark-tech` they are Geist, Geist Mono and Pretendard. The workflow surfaces this list before it produces slides.

**P2.** The repository's Pretendard lock stays in force. The deck uses Pretendard throughout, and hierarchy comes from the pack's weight, size and spacing rather than from its typeface. Pretendard must be installed on any machine that opens the result.

---

## 4. Licence and scope

Both pack directories are derived from [epoko77-ai/design-diversity](https://github.com/epoko77-ai/design-diversity) at commit `4435fb31c22be72eaa52463ede159aef1c18125e`. The upstream MIT licence text is vendored verbatim as `LICENSE` in each of the two directories. Read it for the exact terms, including its "Scope of this license" note.

Many pack names refer to a real company or ministry, and per that scope note each pack is only a specification of visual principles learned from public design systems and redistributes no trademark, logo or proprietary asset — so a pack conveys no right in the organization it names, and a deck built from one must not be presented as that organization's own.

---

## 5. Packs that are not here

Upstream holds 105 packs at that commit: 65 `ppt-`, 30 `web-` and 10 `deck-`. Only 60 of them ship a native `template.pptx`, and all 60 are `ppt-` packs; those are the 60 vendored here. The other 45 are absent:

- 40 `web-` and `deck-` packs are HTML and web designs with no PowerPoint template. This repository does not build them; the upstream catalogue carries them.
- 5 `ppt-` packs ship no `template.pptx`: `ppt-hdhyundai-green-facet-industrial`, `ppt-krafton-dark-yellow-ir`, `ppt-posco-warmgray-swiss-report`, `ppt-samsungbio-navy-lavender-gradient`, `ppt-shinhan-dense-finance-blue`.

Asking for a `web-` or `deck-` pack by name stops the route, and the router points to the upstream catalogue.
Asking for one of the 5 template-less `ppt-` packs, or mistyping a slug, also stops the route, and the router offers the nearest packs that are here.
