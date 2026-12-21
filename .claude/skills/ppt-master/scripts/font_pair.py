"""Local font discovery and opt-in gallery choices. Never fetch font files."""
from functools import lru_cache
import subprocess
import sys


@lru_cache(maxsize=1)
def families():
    if sys.platform == "win32":
        import ctypes as ct
        from ctypes import wintypes as w

        gdi, user = ct.windll.gdi32, ct.windll.user32
        user.GetDC.restype = w.HDC
        names = set()

        @ct.WINFUNCTYPE(ct.c_int, ct.c_void_p, ct.c_void_p, w.DWORD, w.LPARAM)
        def collect(logfont, metrics, kind, data):
            # LOGFONTW has five LONGs and eight bytes before lfFaceName.
            name = ct.wstring_at(logfont + 28)
            if name and not name.startswith("@"):
                names.add(name)
            return 1

        dc = w.HDC(user.GetDC(None))
        try:
            query = ct.create_string_buffer(92)  # LOGFONTW
            query[23] = 1  # DEFAULT_CHARSET, including non-Latin families
            gdi.EnumFontFamiliesExW(dc, query, collect, 0, 0)
        finally:
            user.ReleaseDC(None, dc)
        return sorted(names, key=str.casefold)
    try:
        output = subprocess.check_output(["fc-list", "--format=%{family}\n"],
                                         encoding="utf-8", timeout=8)
    except (OSError, subprocess.SubprocessError):
        return []
    return sorted({n.strip() for line in output.splitlines()
                   for n in line.split(",") if n.strip()}, key=str.casefold)


ALIASES = {
    "바탕": ["Batang"],
    "굴림": ["Gulim"],
    "돋움": ["Dotum"],
    "맑은 고딕": ["Malgun Gothic"],
    "Pretendard": ["프리텐다드", "Pretendard Variable"],
    "Noto Serif KR": ["노토 세리프 KR", "Noto Serif CJK KR"],
    "Noto Sans KR": ["노토 산스 KR", "Noto Sans CJK KR"],
    "G마켓 산스": ["Gmarket Sans", "Gmarket Sans Bold", "G마켓 산스 Bold", "G마켓 산스 B", "Gmarket Sans B"],
    "본명조": ["본명조 K", "본명조 KR", "Source Han Serif K", "Source Han Serif KR", "Source Han Serif Korean"],
    "본고딕": ["본고딕 K", "본고딕 KR", "Source Han Sans K", "Source Han Sans KR", "Source Han Sans Korean"],
}


def resolve(name):
    def key(s):
        return "".join(s.split()).casefold()

    installed = {key(n): n for n in families()}
    for group, aliases in ALIASES.items():
        variants = [group, *aliases]
        if key(name) in map(key, variants):
            return next((installed[key(n)] for n in [name, *variants] if key(n) in installed), None)
    return installed.get(key(name))


def validate(pair):
    if pair is None:
        return None
    if not isinstance(pair, dict) or set(pair) != {"title", "body"}:
        raise ValueError("Expected title and body fonts")
    result = {}
    for role, name in pair.items():
        if not isinstance(name, str) or not (family := resolve(name)):
            raise ValueError(f"Font unavailable for {role}. Choose another or restore original.")
        result[role] = family
    return result


def confirmed(project):
    import json

    path = project / "confirm_ui" / "result.json"
    if path.is_file():
        result = json.loads(path.read_text(encoding="utf-8-sig"))
        if result.get("status") == "confirmed":
            return validate(result.get("font_pair"))
    return None


def style_svg(files, pair, *, check=False):
    """Only authored text explicitly marked for pairing is eligible."""
    from lxml import etree as xml

    count = 0
    for path in files:
        tree = xml.parse(str(path), xml.XMLParser(resolve_entities=False, no_network=True))
        changed = False
        for text in tree.iter("{http://www.w3.org/2000/svg}text"):
            role = text.get("data-font-role")
            if role not in ("title", "body", "table"):
                continue
            count += 1
            attrs = {"font-family": pair["title" if role == "title" else "body"], "data-font-paired": "true"}
            if role == "title":
                attrs["font-weight"] = "700"
            for node in [text, *text.iterdescendants("{http://www.w3.org/2000/svg}tspan")]:
                if "font" in node.get("style", "").lower():
                    raise ValueError(f"{path}: use font attributes instead of inline font styles")
                for key, value in attrs.items():
                    if node.get(key) != value:
                        if check:
                            raise ValueError(f"{path}: rerun font_pair.py before export")
                        node.set(key, value)
                        changed = True
        if changed:
            tree.write(str(path), encoding="utf-8")
    if not count:
        raise ValueError("Mark authored SVG text with data-font-role before applying fonts")
    return count


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Apply confirmed fonts to marked project SVG text")
    parser.add_argument("project", type=Path)
    project = parser.parse_args().project
    pair = confirmed(project)
    if pair:
        print("Styled text elements:", style_svg((project / "svg_output").glob("*.svg"), pair))
    else:
        print("No confirmed pair. Original fonts retained.")
