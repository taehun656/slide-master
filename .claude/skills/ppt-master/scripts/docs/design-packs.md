# Design Pack Tools

Design pack tools vendor the upstream `epoko77-ai/design-diversity` `ppt`-track packs into the skill and expose the index every later consumer reads.

## `import_design_packs.py`

Copies each `ppt`-track pack from upstream and rebuilds `references/design-packs/design_packs_index.json`.

```bash
python3 scripts/import_design_packs.py --source <clone-path-or-raw-base-url>
python3 scripts/import_design_packs.py --source <clone-path> --only ppt-dark-tech
python3 scripts/import_design_packs.py --source <clone-path> --dry-run
```

| Option | Behavior |
|---|---|
| `--source` | Required. A `design-diversity` clone, or a raw base URL serving the same layout |
| `--only <slug>...` | Re-sync only these slugs; the index is still rebuilt over every vendored pack |
| `--dry-run` | List the slugs that would be imported; write nothing |

Notes:
- Pack list comes from upstream `catalog.json`, `track == "ppt"` only. The `web-` and `deck-` packs are out of scope.
- Needs PyYAML for the index build only. `load_index` and `resolve_slug` use the standard library.
- Progress goes to stderr; slug list for `--dry-run` goes to stdout.
- The upstream commit comes from `git rev-parse HEAD` of a clone, or from the 40-hex SHA inside a raw URL; otherwise `unknown`.

## `design_pack_brand.py`

Generates a brand workspace from one pack's `tokens.json`: `<project_path>/templates/design_spec.md` (frontmatter `brand_id: pack-<slug>`, sections I-VII, same shape as `templates/brands/jangpm/`).

```bash
python3 scripts/design_pack_brand.py <slug> <project_path> [--force]
```

| Option | Behavior |
|---|---|
| `<slug>` | An in-scope `ppt-` pack; unknown or out-of-scope slugs exit 1 with the `resolve_slug` hint |
| `<project_path>` | Project directory; the brand is written to `<project_path>/templates/design_spec.md` |
| `--force` | Overwrite an existing `templates/design_spec.md`; without it the run refuses and writes nothing |

Notes:
- The brand is **project-scoped and unregistered**: no commit, no `brands_index.json` entry, no `register_template.py` run.
- Typography: §III declares the locked Pretendard stack only. Never name a pack font family in the brand, including the frontmatter summary (the index summary can name pack fonts, so the brand uses a neutral one). The pack contributes title weight, size and tracking as a note.
- Role resolution: the five roles (`bg`, `surface`, `text`, `text_secondary`, `accent`) resolve through a candidate chain: exact key, then prefix family, then `theme_slots` (or `theme`) as the **last resort**. The 18 packs that rely on `theme_slots` for at least one role are the least certain mappings. A role with no candidate raises `ValueError` naming it, before anything is written.
- `bg` resolves first. `surface` takes the first candidate on the same light/dark side as `bg`, else the first candidate; `surface == bg` is accepted.
- Text is contrast-aware: `text` and `text_secondary` take the first candidate reaching WCAG contrast 4.5 and 3.0 against `bg`, else the first candidate. A dark `bg` therefore gets a light text key (`ppt-moef-fiscal-blue`, `ppt-motie-slogan-infographic`).
- §II pairs text with its ground: `text` / `text-secondary` sit on `bg`; `text-on-surface` / `text-secondary-on-surface` sit on `surface` and re-pick a readable candidate when the page-ground pick does not read on the card. A secondary identical to `text` is flagged in its Notes cell.
- `primary_color` is the pack's lead colour and may be a neutral.
- Progress goes to stderr; the written path goes to stdout.
- `pack_root` (keyword-only, no CLI flag) points `build_brand` at a scratch pack directory; use it only for verification (see "Verify the missing-role error").

## Vendored layout

| Path (under `.claude/skills/ppt-master/`) | Content |
|---|---|
| `references/design-packs/<slug>/spec.md` | Upstream `skills/design-pick/references/<slug>.md`, Korean text verbatim, first line is a provenance comment naming the upstream commit |
| `references/design-packs/<slug>/tokens.json` | Upstream design tokens, unmodified |
| `references/design-packs/<slug>/meta.yaml` | Upstream pack metadata, unmodified |
| `templates/design-packs/<slug>/template.pptx` | Upstream native template, committed (not fetched at runtime) |
| `references/design-packs/design_packs_index.json` | Index built from the files above |

## Index shape

Flat object keyed by slug, mirroring `templates/decks/decks_index.json`.

| Field | Notes |
|---|---|
| `display_name` | Korean pack name from `meta.yaml` |
| `summary` | Upstream summary text |
| `axes` | `color`, `type`, `layout`, `space`, `motion` |
| `primary_color` | `tokens.json` `color.accent[0]`, else `accent_primary`, else `theme_slots.accent1`, else the template theme `accent1` |
| `template` | `templates/design-packs/<slug>/template.pptx`, relative to the skill root |
| `template_slides` | Slide count read from the vendored `.pptx` |
| `fonts` | `[{name, license}]` from `meta.yaml` |
| `upstream_commit` | SHA read from the `spec.md` provenance line |
| `defaults.visual_style` | `pack:<slug>` |

## Reading the index

```python
from import_design_packs import load_index, resolve_slug

index = load_index(repo_root)            # repo root, not skill root
slug = resolve_slug("ppt-dark-tek", index)
```

**Hard rule**: `load_index` takes the repo root. The `template` and `spec` values it returns are relative to the skill root (`.claude/skills/ppt-master/`); join them onto the skill root, not the repo root. `load_index` adds `spec` (`references/design-packs/<slug>/spec.md`) to each entry; it is not stored in the JSON.

`resolve_slug` returns the slug when it is in the index. Otherwise it raises `KeyError`:

| Input | Message |
|---|---|
| `web-` / `deck-` slug | Reports the slug as out of scope (web or deck track) |
| Any other unknown slug | Lists up to three nearest slugs by `difflib.get_close_matches` |

## Re-sync one pack

```bash
python3 scripts/import_design_packs.py --source <clone-path> --only <slug>
```

Review the diff of the pack directory and `design_packs_index.json` before committing. Pull the clone first so `upstream_commit` reflects the new revision; other packs keep their recorded commit.

## Verify index fidelity

`meta.yaml` carries hex colours inside unquoted values; plain YAML reads ` #` as a comment and truncates the value. The importer quotes such scalars before parsing and raises with the pack and line when it cannot repair unambiguously (duplicate top-level key, unterminated quote, multi-line plain scalar containing ` #`). Run after every re-sync:

```bash
python3 -X utf8 -c "
import sys, pathlib
sys.path.insert(0, '.claude/skills/ppt-master/scripts')
from import_design_packs import load_index
root = pathlib.Path('.'); skill = root / '.claude/skills/ppt-master'
idx = load_index(root); bad = []
for slug, e in idx.items():
    lines = (skill / 'references/design-packs' / slug / 'meta.yaml').read_text(encoding='utf-8').split('\n')
    for key in ('display_name', 'summary'):
        src = [l for l in lines if l.startswith(key + ':')]
        raw = src[0].split(':', 1)[1].strip().strip('\'\"')
        if len(src) != 1 or (e[key] != raw and raw.startswith(e[key])):
            bad.append((slug, key, len(e[key]), len(raw)))
print('packs checked:', len(idx), '| truncated string fields:', bad)
"
```

Expected: `truncated string fields: []`. Any listed entry is an index string that is a strict prefix of its `meta.yaml` source line.

## Verify role resolution across all packs

No `color.*` sub-key is universal across the 60 packs: 15 lack at least one of `bg` / `text` / `accent` / `surface` / `text_muted`, and `ppt-mcst-k-culture` has none. Roles resolve through a candidate chain; this check fails when the chain stops covering a pack. Run after every re-sync or chain edit:

```bash
python3 -X utf8 -c "
import sys, json, pathlib
sys.path.insert(0, '.claude/skills/ppt-master/scripts')
from design_pack_brand import REQUIRED_ROLES, resolve_roles, resolve_text_on_surface, _contrast
from import_design_packs import load_index
root = pathlib.Path('.'); skill = root / '.claude/skills/ppt-master'
idx = load_index(root); bad = []; fallback = []; low = []
t_surf = []; s_surf = []; collapsed = []; card_unread = []; s_fail = []; s_large = []
for slug, e in idx.items():
    tokens = json.loads((skill / 'references/design-packs' / slug / 'tokens.json').read_text(encoding='utf-8'))
    try:
        r = resolve_roles(tokens, slug)
    except ValueError as exc:
        bad.append((slug, str(exc))); continue
    if set(r) != REQUIRED_ROLES or r['accent'][0] != e['primary_color']:
        bad.append((slug, 'roles incomplete or accent differs from index primary_color'))
    if any(src.startswith('theme.') for _, src in r.values()):
        fallback.append(slug)
    bg, su, tx, ts = (r[k][0] for k in ('bg', 'surface', 'text', 'text_secondary'))
    c = _contrast(tx, bg)
    if c < 4.5: low.append((slug, round(c, 1)))
    if _contrast(tx, su) < 4.5: t_surf.append((slug, round(_contrast(tx, su), 1)))
    if _contrast(ts, su) < 3.0: s_surf.append((slug, round(_contrast(ts, su), 1)))
    if ts == tx: collapsed.append(slug)
    o = resolve_text_on_surface(tokens, r)
    worst = min(_contrast(ts, bg), _contrast(o['text_secondary'], su))
    if worst < 3.0: s_fail.append((slug, round(worst, 2)))
    elif worst < 4.5: s_large.append(slug)
    if _contrast(o['text'], su) < 4.5 or _contrast(o['text_secondary'], su) < 3.0: card_unread.append(slug)
print('packs checked:', len(idx), '| unresolved or mismatched:', bad)
print('theme_slots fallback (least certain):', len(fallback))
print('text/bg below 4.5 (named, not a failure):', low)
print('text/surface below 4.5 (named):', t_surf)
print('text_secondary/surface below 3.0 (named):', s_surf)
print('secondary text below 3.0, fails AA at any size (named):', len(s_fail), s_fail)
print('secondary text 3.0 to 4.5, AA only at large text sizes (named):', len(s_large), s_large)
print('text_secondary == text (named):', collapsed)
print('card text still unreadable after text-on-surface (named):', card_unread)
"
```

Expected: `unresolved or mismatched: []`; the two secondary-text bands are disjoint. Any entry there means the chain no longer covers that pack. Packs in the `below 3.0` list: never use the secondary colour for running text. Packs in the `3.0 to 4.5` list: set secondary captions at large text size only. Every other list is informational and never a failure: a pack with a low-contrast palette is reproduced faithfully. The `text/surface` and `text_secondary/surface` lists measure the page-ground picks; §II resolves them through `text-on-surface` rows, and `card text still unreadable` names the packs where even that fails.

## Verify the missing-role error

Run after editing the role chains. A scratch pack missing one role must raise `ValueError` naming it, and write nothing. The `bg` case guards the ordering dependency: `surface` resolves against `bg`, so an unresolved `bg` must still raise the named error.

```bash
python3 -X utf8 -c "
import sys, json, pathlib, tempfile
sys.path.insert(0, '.claude/skills/ppt-master/scripts')
from design_pack_brand import build_brand
src = pathlib.Path('.claude/skills/ppt-master/references/design-packs/ppt-dark-tech/tokens.json')
for role, drop in (('accent', ('accent',)), ('bg', ('bg',))):
    tokens = json.loads(src.read_text(encoding='utf-8'))
    tokens['color'] = {k: v for k, v in tokens['color'].items() if not k.startswith(drop) and k != 'theme_slots'}
    with tempfile.TemporaryDirectory() as tmp:
        packs = pathlib.Path(tmp) / 'packs'
        (packs / 'ppt-broken').mkdir(parents=True)
        (packs / 'ppt-broken' / 'tokens.json').write_text(json.dumps(tokens), encoding='utf-8')
        out = pathlib.Path(tmp) / 'out'
        try:
            build_brand('ppt-broken', out, pack_root=packs)
            print(role, 'NOT caught')
        except ValueError as exc:
            print(role, '| ValueError:', exc, '| names role:', role in str(exc), '| wrote nothing:', not out.exists())
"
```

Expected: both lines print `names role: True | wrote nothing: True`.
