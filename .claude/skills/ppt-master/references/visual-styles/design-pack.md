# Visual style: design-pack

Adapter, not a fixed aesthetic. Locked as `visual_style: pack:<slug>`; the look comes from the vendored spec of the locked pack. For decks that adopt one of the 60 vendored PPT design packs.

---

## Resolution

**Hard rule**: take `<slug>` from the lock value `pack:<slug>`, then read `references/design-packs/<slug>/spec.md` in full. Read no other pack's spec and never glob `references/design-packs/`.

**Missing slug**: a bare `design-pack` lock is incomplete. Ask the user which pack and re-lock as `pack:<slug>` before authoring any page.

**Missing pack**: if `references/design-packs/<slug>/spec.md` does not exist, stop and report the slug to the user. Do not substitute another style.

Read the pack spec as source; never copy its text into SVG or `design_spec.md`. Every pack spec uses the same section numbers, so the table below applies to any locked pack.

| Pack spec section | Use here |
|---|---|
| Pack §1 Identity | Take the signature motif and the visual identity rules. They define this file's §1 |
| Pack §2 Canvas / grid | Take proportions, margin ratios, column logic, band structure, rhythm. Scale to the project canvas; never copy absolute inches or points |
| Pack §3 Color | Take roles and ratios only (who gets the accent, how much canvas). Never take color values |
| Pack §4 Typography | Take hierarchy steps and relative scale only. Never take font families |
| Pack §5 Chrome / rhythm | Take slide chrome and page-to-page rhythm rules |
| Pack §6 Archetype library, §7 chart / diagram rules | Use as layout vocabulary for matching pages |
| Pack §8 copy / data rules | Binding on every authored sentence: headline shape, interlocking numbers, metric and unit notation with the pack's own source-note labels (`주:` / `출처:` / `자료:` / `src:`, as that pack writes them), short declarative prose, no filler adjectives or emoji. Follow the pack's further notation rules as written. Take the rules, never the section's example figures. For items about fictional or real entities see Resolution `b.` below |
| Pack §9 `하지 말 것` | Binding. See Resolution `a.` below, and `b.` for items about fictional or real entities |
| Pack §10 Delivery checklist | Run the visual items against each page; skip items about `.pptx` objects |
| Pack §0 Usage, template modes | Skip. Native-template instructions belong to a different route |

### a. Binding prohibitions

**Hard rule**: every item in the `하지 말 것` section of the locked pack is a prohibition for every page. Re-read it before each page, together with `spec_lock.md`.

**Forbidden — pack-spec overrides of the lock**:
- Colors from the pack spec or its `tokens.json` — colors come only from `spec_lock.md` `colors`
- Font families from the pack spec or its `tokens.json` — typography comes only from `spec_lock.md` `typography`
- Pack-spec instructions about `.pptx` templates, python-pptx, or native objects

**Hard rule**: if a `하지 말 것` item and the lock disagree on a color or a font, the lock wins and the rest of the item stays binding.

**Hard rule**: where a §9 prohibition and a §8 requirement name the same page element, §9 wins. A pack that forbids a chart source footnote gets none on its charts, whatever §8 says about notation; a §8 requirement on a different element still stands.

### b. Real entities in the deck's own material

**Hard rule**: an item **anywhere** in the locked pack's spec that requires fictional companies, people, institutions, laws, places or sources — or forbids naming real ones — does not override the deck's own material. Name the real entities the user's material names and cite its real sources; every other part of that item stays binding, subject to the Forbidden list in `a.`

> Note: pack specs are written as self-contained template scenarios, so those items guard the template's own sample content, not this deck's.

---

## 1. Shape & decoration

- Shape language, corner radius, and line weights: from pack §1 and its `하지 말 것`. Pack prohibitions on radius, shadow, gradient, and badges apply as written.
- Composition geometry: the pack's signature motif is the one page-scale move; repeat it as a family across the deck, varied per page role (cover, divider, content, closing).
- Decoration: only what the pack spec names. Add nothing the pack does not carry.
- Canvas / grid: apply the pack's margin ratios, column logic, and vertical bands to the project canvas format; keep the pack's chrome (kicker, footer, page number) where it places it.
- Rhythm: follow the pack's page-to-page rhythm rule (dark / light alternation, dense / sparse alternation, no same layout repeated).

## 2. Typography character

- Take hierarchy steps, weight contrast, casing, tracking, and alignment from pack §4, mapped onto the locked typography.
- **Fixed family**: families come from confirmation `g`, which locks Pretendard on this install. Express the pack's typographic character through weight, size, casing, and tracking inside that family.

> Pack typography naming a display or serif family sets character only. Never request that family.

## 3. Using the deck's colors

- Apply the pack's color *roles*: which role fills the field, which carries the single accent, how much canvas the accent may cover, when a page inverts.
- Palette source: `spec_lock.md` `colors` (confirmation `e`) and the brand workspace. This file names no colors.

**Default — brand workspace present**: map the pack's roles onto the brand colors: field to background, accent to the brand's strongest color, and so on.

**Default — no brand workspace**: map the pack's roles onto the palette Strategist locked at confirmation `e`, chosen to suit the pack's role ratios.

> A pack's own palette is never copied into `design_spec.colors`. If the user explicitly asks to use the pack's palette, record it through confirmation `e`, never from this file.

## 4. Texture / elevation

- Take flatness, shadow, glow, gradient, material, and line-weight rules from pack §1, §5, and `하지 말 것`.
- Where the pack is silent on elevation, default to flat.

## 5. Paired image-rendering

No fixed pairing. Choose the §h rendering from the pack's character:

| Pack character | Pairing |
|---|---|
| Dark, technical, precise-line | `digital-dashboard` or `blueprint` |
| Grid-austere, minimal | `minimalist-swiss` |
| Editorial, print, publication | `editorial` |
| Warm, hand-made, tactile | the closest hand-drawn rendering in [`image-renderings/`](../image-renderings/_index.md) |
| Otherwise | `flat` |

Check the choice against the pack's `하지 말 것`; a rendering the pack prohibits is out.

## 6. Illustration propensity

**sparse** — the pack's own motif and grid carry the look; with no user steer, default to none. If the user explicitly asks, use few and light spots that obey the pack's `하지 말 것` (check stock-photo boxes and empty image placeholders against it). `image_usage: none` writes no illustration rows.
