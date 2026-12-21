#!/usr/bin/env python3
"""
PPT Master - Design Pack Brand Generator

Writes a project-scoped brand workspace (`<project>/templates/design_spec.md`) from a
vendored design pack's `tokens.json`. The palette comes from the pack; typography is the
repo's locked Pretendard stack, so the pack's own font families are never named. The brand
is uncommitted and unregistered: no `brands_index.json` entry, no `register_template.py` run.

Pack token role names are not uniform (only `color` / `type` objects are guaranteed), so each
semantic role resolves through an ordered candidate chain: exact key, prefix family, then
`theme_slots` / `theme`. A role that nothing resolves raises ValueError.

Usage:
    python3 scripts/design_pack_brand.py <slug> <project_path> [--force]

Examples:
    python3 scripts/design_pack_brand.py ppt-dark-tech projects/my_deck_ppt169_20260101
    python3 scripts/design_pack_brand.py ppt-dark-tech projects/my_deck_ppt169_20260101 --force

Dependencies:
    None (only uses standard library)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Optional

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from console_encoding import configure_utf8_stdio  # noqa: E402
from import_design_packs import PACKS_REL, load_index, resolve_slug  # noqa: E402

SKILL_ROOT = _SCRIPTS_DIR.parent
REPO_ROOT = SKILL_ROOT.parents[2]
DEFAULT_PACK_ROOT = SKILL_ROOT / PACKS_REL

_HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")

# role -> (exact keys, key prefixes, theme-slot fallbacks). Chains are tried in that order;
# within a stage the pack's own key order decides. `_EXCLUDE` keeps muted/secondary text keys out
# of the primary-text chain; `_REQUIRE` keeps only muted-looking text keys in the secondary chain.
_CHAINS: dict[str, tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]] = {
    "bg": (("bg",), ("page_bg", "bg_"), ("lt1", "bg1", "dk1")),
    "surface": (("surface",), ("surface_", "bg_card", "bg_white", "card"), ("lt2", "dk2", "bg2")),
    "text": (
        ("text",),
        ("text_title", "text_deep", "text_on_", "text_white", "text_"),
        ("dk1", "tx1", "lt1"),
    ),
    "text_secondary": (
        ("text_muted", "text_secondary"),
        ("text_muted", "text_secondary", "text"),
        ("lt2", "tx2", "dk2"),
    ),
    "accent": (("accent",), ("accent_primary", "accent_", "brand_"), ("accent1",)),
}
_EXCLUDE: dict[str, tuple[str, ...]] = {
    "text": ("muted", "secondary", "caption", "dim", "faint", "tertiary", "disabled", "axis", "label", "header"),
}
# Words a key must carry (prefix stage only) to belong to a role's family.
_REQUIRE: dict[str, tuple[str, ...]] = {
    "text_secondary": ("muted", "secondary", "caption", "dim", "faint", "tertiary", "axis", "label"),
}
# Minimum WCAG contrast against the resolved background for text roles.
_CONTRAST_MIN = {"text": 4.5, "text_secondary": 3.0}
_OPTIONAL_BORDER = (("border",), ("border_", "rule_line"))

REQUIRED_ROLES: frozenset[str] = frozenset(_CHAINS)
# Resolution order: bg first (surface and text roles are judged against it), the rest in chain order.
_RESOLVE_ORDER = ("bg",) + tuple(r for r in _CHAINS if r != "bg")
# Relative luminance at which black and white text read equally well: the light/dark divide.
_LUMINANCE_MIDPOINT = 0.179


def _first_hex(value: object) -> Optional[str]:
    """Return the first `#RRGGBB` in a token value (string, annotated string or list)."""
    if isinstance(value, str):
        found = _HEX_RE.search(value)
        return found.group(0).upper() if found else None
    if isinstance(value, list):
        for item in value:
            hit = _first_hex(item)
            if hit:
                return hit
    return None


def _theme_slots(color: dict) -> dict:
    for key in ("theme_slots", "theme"):
        slots = color.get(key)
        if isinstance(slots, dict):
            return slots
    return {}


def _candidates(role: str, color: dict) -> list[tuple[str, str]]:
    """Ordered (source, hex) candidates for one semantic role; empty when nothing matches."""
    exact, prefixes, slot_keys = _CHAINS[role]
    skip = _EXCLUDE.get(role, ())
    need = _REQUIRE.get(role, ())
    out: list[tuple[str, str]] = []
    seen: set[str] = set()

    def add(source: str, value: object) -> None:
        hit = _first_hex(value)
        if hit and source not in seen:
            seen.add(source)
            out.append((source, hit))

    for key in exact:
        add(f"color.{key}", color.get(key))
    for prefix in prefixes:
        for key, value in color.items():
            if (
                key.startswith(prefix)
                and not any(word in key for word in skip)
                and (prefix in exact or not need or any(word in key for word in need))
            ):
                add(f"color.{key}", value)
    slots = _theme_slots(color)
    for key in slot_keys:
        slot = slots.get(key)
        if isinstance(slot, str) and re.fullmatch(r"[0-9A-Fa-f]{6}", slot):
            slot = f"#{slot}"  # theme slots are stored without the leading '#'
        add(f"theme.{key}", slot)
    return out


def _luminance(hex_value: str) -> float:
    def channel(i: int) -> float:
        c = int(hex_value[1 + 2 * i : 3 + 2 * i], 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * channel(0) + 0.7152 * channel(1) + 0.0722 * channel(2)


def _contrast(a: str, b: str) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def resolve_roles(tokens: dict, slug: str = "pack") -> dict[str, tuple[str, str]]:
    """Resolve every REQUIRED_ROLES entry to (hex, source key); ValueError names unresolved roles.

    Text roles take the first candidate that reads against the resolved background, so a pack
    whose `text` is dark ink on a light plate is not paired with its dark `bg`. `surface`
    takes the first candidate on the same light/dark side as `bg`, else the first candidate.
    """
    color = tokens.get("color")
    if not isinstance(color, dict):
        raise ValueError(f"{slug}: tokens.json has no 'color' object")
    resolved: dict[str, tuple[str, str]] = {}
    missing: list[str] = []
    for role in _RESOLVE_ORDER:
        found = _candidates(role, color)
        if not found:
            missing.append(role)
            continue
        pick = found[0]
        if role == "surface" and "bg" in resolved:
            dark = _luminance(resolved["bg"][0]) < _LUMINANCE_MIDPOINT
            same_side = [c for c in found if (_luminance(c[1]) < _LUMINANCE_MIDPOINT) == dark]
            pick = same_side[0] if same_side else found[0]
        elif role in _CONTRAST_MIN and "bg" in resolved:
            bg_hex = resolved["bg"][0]
            readable = [c for c in found if _contrast(c[1], bg_hex) >= _CONTRAST_MIN[role]]
            pick = readable[0] if readable else found[0]
        resolved[role] = (pick[1], pick[0])
    if missing:
        raise ValueError(
            f"{slug}: tokens.json resolves no colour for required role(s): {', '.join(sorted(missing))}"
        )
    return resolved


def resolve_text_on_surface(tokens: dict, roles: dict[str, tuple[str, str]]) -> dict[str, str]:
    """Return the text / text_secondary hex to use on a `surface` card.

    Keeps the page-ground pick when it reads on the card; otherwise takes the first candidate
    that does, else keeps the page-ground pick (the smoke names such packs).
    """
    surface = roles["surface"][0]
    out: dict[str, str] = {}
    for role in ("text", "text_secondary"):
        keep = roles[role][0]
        if _contrast(keep, surface) >= _CONTRAST_MIN[role]:
            out[role] = keep
            continue
        readable = [c for _, c in _candidates(role, tokens["color"]) if _contrast(c, surface) >= _CONTRAST_MIN[role]]
        out[role] = readable[0] if readable else keep
    return out


def _optional_border(color: dict) -> Optional[str]:
    exact, prefixes = _OPTIONAL_BORDER
    for key in exact:
        hit = _first_hex(color.get(key))
        if hit:
            return hit
    for prefix in prefixes:
        for key, value in color.items():
            if key.startswith(prefix) and _first_hex(value):
                return _first_hex(value)
    return None


def _second_accent(color: dict) -> Optional[str]:
    accent = color.get("accent")
    if isinstance(accent, list) and len(accent) > 1:
        return _first_hex(accent[1])
    return None


_NUMERIC_RE = re.compile(r"^[\d.~\-–/ ]+(pt)?$")


def _plain_number(value: object) -> Optional[str]:
    """Return a numeric token as text; reject anything that could carry a font name."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return f"{value:g}"
    if isinstance(value, str) and _NUMERIC_RE.match(value.strip()):
        return value.strip()
    if isinstance(value, list) and value and all(isinstance(v, (int, float)) for v in value):
        return f"{min(value):g}-{max(value):g}"
    return None


def _type_identity(tokens: dict) -> Optional[str]:
    """Describe the pack's title weight / size / tracking; None when the pack has no such numbers."""
    type_obj = tokens.get("type")
    if not isinstance(type_obj, dict):
        return None
    for key in ("cover_title", "display", "page_title", "title", "headline", "headline_a", "declaration"):
        entry = type_obj.get(key)
        if not isinstance(entry, dict):
            continue
        weight = _plain_number(entry.get("weight"))
        size = _plain_number(entry.get("size_pt", entry.get("size")))
        tracking = _plain_number(entry.get("tracking_pt", entry.get("tracking")))
        parts = []
        if weight:
            parts.append(f"weight {weight}")
        if size:
            parts.append(size if size.endswith("pt") else f"{size}pt")
        if tracking:
            parts.append(f"tracking {tracking}pt" if not tracking.endswith("pt") else f"tracking {tracking}")
        if parts:
            return f"{key.replace('_', ' ')}: " + ", ".join(parts)
    return None


def render_brand(slug: str, roles: dict[str, tuple[str, str]], tokens: dict, entry: Optional[dict]) -> str:
    """Render the brand design_spec.md text; pure function of its inputs."""
    color = tokens["color"]
    accent = roles["accent"][0]
    name = (entry or {}).get("display_name") or slug
    axes = (entry or {}).get("axes") or {}
    keywords = ["design-pack"] + [str(v) for v in axes.values() if isinstance(v, str)]
    on_surface = resolve_text_on_surface(tokens, roles)
    merged = roles["text_secondary"][0] == roles["text"][0]
    rows = [
        ("bg", roles["bg"][0], "Page background"),
        ("surface", roles["surface"][0], "Card / container"),
        ("text", roles["text"][0], "Primary text on `bg` (page ground)"),
        (
            "text-secondary",
            roles["text_secondary"][0],
            "Secondary text on `bg`" + ("; pack has no distinct secondary, same as `text`" if merged else ""),
        ),
        ("text-on-surface", on_surface["text"], "Primary text on `surface` (cards)"),
        ("text-secondary-on-surface", on_surface["text_secondary"], "Secondary text on `surface` (cards)"),
    ]
    border = _optional_border(color)
    if border:
        rows.append(("border", border, "Divider / hairline"))
    rows.append(("primary (accent)", accent, "Lead brand colour of the pack"))
    second = _second_accent(color)
    if second:
        rows.append(("accent-2", second, "Secondary emphasis"))
    color_table = "\n".join(f"| {r} | `{h}` | fact | {n} |" for r, h, n in rows)
    identity = _type_identity(tokens)
    identity_line = (
        f"\n> Pack typographic identity, carried as weight / size / spacing only — {identity}.\n"
        if identity
        else ""
    )
    return f"""---
brand_id: pack-{slug}
kind: brand
summary: "{name} design pack palette; Pretendard typography lock"
keywords: [{", ".join(keywords)}]
primary_color: "{accent}"
---

# {name} Brand Specification

> Identity-only preset generated from design pack `{slug}`. Project-scoped: not registered in `brands_index.json`. No SVG page roster — pages are composed freely under these constraints. Full pack reference: `references/design-packs/{slug}/spec.md`.

## I. Brand Overview

| Property | Value |
|---|---|
| Brand Name | {name} |
| Source | Design pack `{slug}` |
| Tone | Follows the pack's visual register; see the pack spec |

## II. Color Scheme

| Role | HEX | Provenance | Notes |
|---|---|---|---|
{color_table}

Values are taken from the pack's `tokens.json` and may be a neutral rather than a vivid colour; the pack spec decides how the accent is budgeted. Remaining pack colours (chart ramps, data hues) stay in the pack spec.

## III. Typography

| Role | Family | Weight |
|---|---|---|
| title | `'Pretendard ExtraBold', Pretendard, 'Malgun Gothic', sans-serif` | 700–800 |
| body | `Pretendard, 'Malgun Gothic', sans-serif` | 400 |
| sub / card title | `'Pretendard SemiBold', Pretendard, 'Malgun Gothic', sans-serif` | 600 |

> Install-local Pretendard lock (`references/strategist.md` §g): the pack's own font families are not used; intermediate weights are authored as installed family names.
{identity_line}
## IV. Logo

- None. The pack defines no logo mark.

## V. Voice & Tone

- Formality: professional-neutral
- Emoji: forbidden
- Takeaway style: one declarative so-what sentence per slide, never restating the title

## VI. Icon Style

- Preference: stroke

> Bare line-art icons; no emoji. Defer to the pack spec if it prescribes otherwise.

## VII. Visual Assets

- None bundled. Images are produced per project.
"""


def build_brand(
    slug: str,
    project_root: Path,
    *,
    force: bool = False,
    pack_root: Path | None = None,
) -> Path:
    """Write `<project_root>/templates/design_spec.md` for `slug` and return its path.

    Raises KeyError (unknown slug), ValueError (a semantic role resolves to nothing) or
    FileExistsError (a brand already exists and `force` is False). `pack_root` overrides the
    vendored pack directory for verification; production callers leave it unset.
    """
    entry: Optional[dict] = None
    if pack_root is None:
        index = load_index(REPO_ROOT)
        entry = index[resolve_slug(slug, index)]
    root = Path(pack_root) if pack_root is not None else DEFAULT_PACK_ROOT
    tokens_path = root / slug / "tokens.json"
    if not tokens_path.is_file():
        raise FileNotFoundError(f"no tokens.json for pack '{slug}' under {root}")
    tokens = json.loads(tokens_path.read_text(encoding="utf-8"))
    roles = resolve_roles(tokens, slug)
    target = Path(project_root) / "templates" / "design_spec.md"
    if target.exists() and not force:
        raise FileExistsError(f"{target} already exists; pass --force to overwrite")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_brand(slug, roles, tokens, entry), encoding="utf-8", newline="\n")
    return target


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate a project-scoped brand design_spec.md from a design pack.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("slug", help="Design pack slug, e.g. ppt-dark-tech")
    parser.add_argument("project_path", help="Project directory; writes <project_path>/templates/design_spec.md")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing templates/design_spec.md")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    configure_utf8_stdio()
    args = build_parser().parse_args(argv)
    try:
        path = build_brand(args.slug, Path(args.project_path), force=args.force)
    except (KeyError, ValueError, FileExistsError, FileNotFoundError) as exc:
        print(f"[Error] {exc.args[0] if isinstance(exc, KeyError) else exc}", file=sys.stderr)
        return 1
    print(f"[Done] Brand written: {path}", file=sys.stderr)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
