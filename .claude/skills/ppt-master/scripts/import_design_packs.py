#!/usr/bin/env python3
"""
PPT Master - Design Pack Importer

Vendors the `ppt`-track packs of the upstream epoko77-ai/design-diversity
catalogue into the skill (spec, tokens, meta, native template.pptx) and builds
`references/design-packs/design_packs_index.json`. Also exposes `load_index`
and `resolve_slug` for every consumer of the index.

Usage:
    python3 scripts/import_design_packs.py --source <clone-path-or-raw-base-url> [options]

Examples:
    python3 scripts/import_design_packs.py --source ../design-diversity
    python3 scripts/import_design_packs.py --source ../design-diversity --only ppt-dark-tech
    python3 scripts/import_design_packs.py --source ../design-diversity --dry-run

Dependencies:
    PyYAML (index build only; `load_index` / `resolve_slug` use the standard library)

See scripts/docs/design-packs.md for the index shape and the re-sync procedure.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Optional

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from console_encoding import configure_utf8_stdio  # noqa: E402

SKILL_REL = Path(".claude/skills/ppt-master")
UPSTREAM_NAME = "epoko77-ai/design-diversity"
TRACK = "ppt"
PACKS_REL = "references/design-packs"
TEMPLATES_REL = "templates/design-packs"
INDEX_NAME = "design_packs_index.json"
OUT_OF_SCOPE_TRACKS = {"web-": "web track", "deck-": "deck track"}
_SHA_RE = re.compile(r"\b[0-9a-f]{40}\b")
_PROVENANCE_RE = re.compile(r"^<!-- vendored from \S+ @ ([0-9a-f]{40}|unknown) ", re.IGNORECASE)
_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_KEY_LINE_RE = re.compile(r"^(?P<indent>\s*)(?P<dash>- )?(?P<key>[A-Za-z_][\w-]*):\s+(?P<value>\S.*)$")


def _is_url(source: Path | str) -> bool:
    return str(source).startswith(("http://", "https://"))


def _read_bytes(source: Path | str, rel: str) -> bytes:
    """Read one upstream file from a local clone or a raw base URL."""
    if _is_url(source):
        url = str(source).rstrip("/") + "/" + rel
        with urllib.request.urlopen(url, timeout=60) as resp:  # noqa: S310
            return resp.read()
    return (Path(source) / rel).read_bytes()


def _read_text(source: Path | str, rel: str) -> str:
    return _read_bytes(source, rel).decode("utf-8").replace("\r\n", "\n")


def _source_commit(source: Path | str) -> str:
    """Resolve the upstream commit SHA: git HEAD of a clone, or the SHA inside a raw URL."""
    if _is_url(source):
        found = _SHA_RE.search(str(source))
        return found.group(0) if found else "unknown"
    try:
        out = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True, encoding="utf-8",
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return out.stdout.strip()


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def list_ppt_slugs(source: Path | str) -> list[str]:
    """Return the `ppt`-track slugs listed in upstream catalog.json."""
    catalog = json.loads(_read_text(source, "catalog.json"))
    return [p["slug"] for p in catalog["packs"] if p.get("track") == TRACK]


def fetch_pack(slug: str, source: Path | str, dest_root: Path) -> None:
    """Copy one pack's spec, tokens, meta and template into `dest_root` (the skill root)."""
    commit = _source_commit(source)
    header = f"<!-- vendored from {UPSTREAM_NAME} @ {commit} · skills/design-pick/references/{slug}.md -->\n"
    spec = _read_text(source, f"skills/design-pick/references/{slug}.md")
    pack_dir = dest_root / PACKS_REL / slug
    _write_text(pack_dir / "spec.md", header + spec)
    for name in ("tokens.json", "meta.yaml"):
        _write_text(pack_dir / name, _read_text(source, f"design-packs/{slug}/{name}"))
    template = dest_root / TEMPLATES_REL / slug / "template.pptx"
    template.parent.mkdir(parents=True, exist_ok=True)
    template.write_bytes(_read_bytes(source, f"design-packs/{slug}/template.pptx"))


def _theme_accent1(template: Path) -> Optional[str]:
    with zipfile.ZipFile(template) as zf:
        theme = zf.read("ppt/theme/theme1.xml").decode("utf-8")
    found = re.search(r'<a:accent1>\s*<a:srgbClr val="([0-9A-Fa-f]{6})"', theme)
    return f"#{found.group(1)}" if found else None


def _primary_color(tokens: dict, template: Path, slug: str) -> str:
    """Pick the pack's lead hex colour; token schemas differ per pack, so try known keys in order.

    Falls back to the template theme's accent1 for packs whose tokens carry no standard key.
    """
    color = tokens.get("color", {})
    accent = color.get("accent")
    candidates = [
        accent[0] if isinstance(accent, list) and accent else None,
        color.get("accent_primary"),
        color.get("theme_slots", {}).get("accent1"),
        _theme_accent1(template),
    ]
    for value in candidates:
        if isinstance(value, str) and _HEX_RE.match(value):
            return value.upper()
    raise ValueError(f"{slug}: no usable hex colour in tokens.json or template theme")


def _count_slides(template: Path) -> int:
    with zipfile.ZipFile(template) as zf:
        return sum(1 for n in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))


def _repair_plain_scalars(text: str, label: str) -> str:
    """Quote unquoted plain scalars that contain ' #' so YAML does not read the rest as a comment.

    Upstream meta.yaml carries hex colours inside unquoted values (`... 녹색 #177B57 ...`); YAML
    treats ' #' as a comment start and silently truncates the value. Quoted, flow, block and
    multi-line scalars are left alone. Raises ValueError (pack and line) when a repair is unsafe.
    """
    lines = text.split("\n")
    seen_top: set[str] = set()
    i = 0
    while i < len(lines):
        match = _KEY_LINE_RE.match(lines[i])
        if not match:
            i += 1
            continue
        indent, key, value = match["indent"], match["key"], match["value"]
        if not indent and not match["dash"]:
            if key in seen_top:
                raise ValueError(f"{label}:{i + 1}: duplicate top-level key '{key}'")
            seen_top.add(key)
        base = len(indent) + (2 if match["dash"] else 0)
        if value[0] in "|>":
            i += 1
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > base):
                i += 1
            continue
        if value[0] in "'\"":
            quote = value[0]
            start = i
            while not (len(lines[i].strip()) > (1 if i == start else 0) and lines[i].rstrip().endswith(quote)):
                i += 1
                if i >= len(lines):
                    raise ValueError(f"{label}:{start + 1}: unterminated quoted scalar for '{key}'")
            i += 1
            continue
        if value[0] in "[{&*!%@`" or " #" not in value:
            i += 1
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if nxt.strip() and len(nxt) - len(nxt.lstrip()) > base:
            raise ValueError(f"{label}:{i + 1}: multi-line plain scalar for '{key}' contains ' #'; cannot repair")
        quoted = json.dumps(value, ensure_ascii=False)
        lines[i] = f"{indent}{match['dash'] or ''}{key}: {quoted}"
        i += 1
    return "\n".join(lines)


def _load_meta(meta_path: Path, slug: str) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise RuntimeError("PyYAML is required to build the index. Install it with: pip install pyyaml") from exc

    repaired = _repair_plain_scalars(meta_path.read_text(encoding="utf-8"), f"{slug}/meta.yaml")
    return yaml.safe_load(repaired)


def build_index(dest_root: Path) -> dict[str, dict]:
    """Build the index from the vendored packs under `dest_root` (the skill root)."""
    index: dict[str, dict] = {}
    for pack_dir in sorted((dest_root / PACKS_REL).iterdir()):
        if not (pack_dir / "spec.md").is_file():
            continue
        slug = pack_dir.name
        meta = _load_meta(pack_dir / "meta.yaml", slug)
        tokens = json.loads((pack_dir / "tokens.json").read_text(encoding="utf-8"))
        provenance = _PROVENANCE_RE.match((pack_dir / "spec.md").read_text(encoding="utf-8").split("\n", 1)[0])
        template_rel = f"{TEMPLATES_REL}/{slug}/template.pptx"
        index[slug] = {
            "display_name": meta["display_name"],
            "summary": meta["summary"],
            "axes": meta["axes"],
            "primary_color": _primary_color(tokens, dest_root / template_rel, slug),
            "template": template_rel,
            "template_slides": _count_slides(dest_root / template_rel),
            "fonts": [
                {"name": f["name"], "license": f.get("license", "")} for f in meta.get("fonts") or []
            ],
            "upstream_commit": provenance.group(1) if provenance else "unknown",
            "defaults": {"visual_style": f"pack:{slug}"},
        }
    return index


def load_index(repo_root: Path) -> dict[str, dict]:
    """Load the index from the repo root; entry `template` / `spec` paths are skill-root relative."""
    path = Path(repo_root) / SKILL_REL / PACKS_REL / INDEX_NAME
    index = json.loads(path.read_text(encoding="utf-8"))
    for slug, entry in index.items():
        entry.setdefault("spec", f"{PACKS_REL}/{slug}/spec.md")
    return index


def resolve_slug(slug: str, index: dict) -> str:
    """Return `slug` if it is an in-scope pack; otherwise raise KeyError naming the nearest packs."""
    if slug in index:
        return slug
    for prefix, track in OUT_OF_SCOPE_TRACKS.items():
        if slug.startswith(prefix):
            raise KeyError(
                f"'{slug}' is out of scope ({track}); only ppt-track packs are vendored. "
                f"Pick a 'ppt-' slug, e.g. {', '.join(sorted(index)[:3])}"
            )
    near = difflib.get_close_matches(slug, list(index), n=3, cutoff=0.5)
    hint = f"nearest: {', '.join(near)}" if near else "no close match; list slugs in design_packs_index.json"
    raise KeyError(f"unknown design pack '{slug}' ({hint})")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Vendor the upstream ppt-track design packs and rebuild the index.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--source", required=True, help="Path to a design-diversity clone, or a raw base URL")
    parser.add_argument("--only", nargs="+", metavar="SLUG", help="Re-sync only these ppt-track slugs")
    parser.add_argument("--dry-run", action="store_true", help="List what would be imported; write nothing")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    configure_utf8_stdio()
    args = build_parser().parse_args(argv)
    skill_root = _SCRIPTS_DIR.parent
    available = list_ppt_slugs(args.source)
    slugs = available
    if args.only:
        unknown = [s for s in args.only if s not in available]
        if unknown:
            print(f"Not ppt-track packs upstream: {', '.join(unknown)}", file=sys.stderr)
            return 1
        slugs = args.only
    if args.dry_run:
        print(f"Would import {len(slugs)} pack(s) from {args.source}", file=sys.stderr)
        for slug in slugs:
            print(slug)
        return 0
    for i, slug in enumerate(slugs, 1):
        print(f"[{i}/{len(slugs)}] {slug}", file=sys.stderr)
        fetch_pack(slug, args.source, skill_root)
    index = build_index(skill_root)
    _write_text(
        skill_root / PACKS_REL / INDEX_NAME,
        json.dumps(index, ensure_ascii=False, indent=2) + "\n",
    )
    print(f"[Done] {len(slugs)} pack(s) vendored, index holds {len(index)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
