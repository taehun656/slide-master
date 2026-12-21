"""Local font discovery and opt-in gallery choices. Never fetch font files."""
from functools import lru_cache
import json
import subprocess
import sys


@lru_cache(maxsize=512)
def _windows_faces(family=None):
    """Enumerate family names, or real non-italic weights of one GDI family."""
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
            if not family:
                names.add(name)
            elif name == family and not ct.c_byte.from_address(logfont + 20).value:
                names.add(ct.c_long.from_address(logfont + 16).value)
        return 1

    dc = w.HDC(user.GetDC(None))
    try:
        query = ct.create_string_buffer(92)  # LOGFONTW
        query[23] = 1  # DEFAULT_CHARSET, including non-Latin families
        if family:
            encoded = family.encode("utf-16-le")
            if len(encoded) > 62:
                return ()
            ct.memmove(ct.addressof(query) + 28, encoded, len(encoded))
        gdi.EnumFontFamiliesExW(dc, query, collect, 0, 0)
    finally:
        user.ReleaseDC(None, dc)
    return tuple(names)


@lru_cache(maxsize=1)
def families():
    if sys.platform == "win32":
        return sorted(_windows_faces(), key=str.casefold)
    try:
        output = subprocess.check_output(["fc-list", "--format=%{family}\n"],
                                         encoding="utf-8", timeout=8)
    except (OSError, subprocess.SubprocessError):
        return []
    return sorted({n.strip() for line in output.splitlines()
                   for n in line.split(",") if n.strip()}, key=str.casefold)


# Ordered by the collection headings. Numeric weights are the selected defaults.
# https://designnews.kr/collections/ppt-presentation-pairings
# https://designnews.kr/collections/resume-report-pairings
PRESETS = {
    "default": [
        ("Pretendard", 700, "Pretendard", 400),
        ("Noto Serif KR", 700, "Noto Sans KR", 400),
        ("G마켓 산스", 700, "Pretendard", 400),
        ("본명조", 700, "본고딕", 400),
    ],
    "ppt": [
        ("고딕 A1", 800, "프리텐다드", 400),
        ("나눔스퀘어 네오", 700, "에스코어 드림", 400),
        ("노토 산스 KR", 700, "수트", 400),
        ("프리텐다드", 700, "나눔스퀘어", 400),
        ("에스코어 드림", 800, "나눔스퀘어", 400),
        ("수트", 800, "나눔바른고딕", 400),
        ("Asta Sans", 700, "프리텐다드", 400),
        ("카페24 아네모네", 400, "노토 산스 KR", 400),
        ("IBM 플렉스 산스 KR", 700, "에스코어 드림", 400),
    ],
    "report": [
        ("EBS 훈민정음 새론", 600, "IBM 플렉스 산스 KR", 400),
        ("세방고딕", 700, "KoPub 월드 바탕", 300),
        ("조선굵은고딕", 400, "프리텐다드", 400),
        ("조선견고딕", 400, "프리텐다드", 400),
        ("코트라 볼드", 700, "본명조", 400),
        ("프리젠테이션", 700, "KoPub 월드 바탕", 300),
        ("코트라 도약", 400, "아리따 돋움", 300),
        ("프리텐다드", 700, "아리따 돋움", 300),
        ("스위트", 700, "노토 세리프 KR", 400),
    ],
}


ALIASES = {
    "고딕 A1": ["Gothic A1"],
    "나눔스퀘어 네오": ["Nanum Square Neo", "NanumSquareNeoOTF", "나눔스퀘어 네오 OTF",
                  "NanumSquareNeo Variable", "NanumSquareNeo-cBd", "나눔스퀘어 네오 Bold"],
    "에스코어 드림": ["S-Core Dream", "SCoreDream"],
    "수트": ["SUIT", "SUIT Variable"],
    "나눔스퀘어": ["Nanum Square", "나눔스퀘어OTF", "NanumSquareOTF"],
    "나눔바른고딕": ["Nanum Barun Gothic", "나눔바른고딕OTF", "NanumBarunGothicOTF"],
    "Asta Sans": ["아스타 산스", "Asta Sans Variable"],
    "카페24 아네모네": ["Cafe24 Ohsquare", "Cafe24 아네모네"],
    "IBM 플렉스 산스 KR": ["IBM Plex Sans KR"],
    "EBS 훈민정음 새론": ["EBS HMJE Saeron", "EBS Hunmin Saereon", "EBSHunminjeongeumSaeron", "EBS훈민정음새론체", "EBS훈민정음새론SB"],
    "세방고딕": ["세방고딕 2.0", "SEBANG Gothic 2.0", "SEBANG Gothic", "SEBANGGothicOTF", "세방고딕 OTF"],
    "KoPub 월드 바탕": ["KoPub World Batang", "KoPubWorld바탕체", "KoPubWorld바탕체_Pro",
                     "KoPubWorld Batang Pro", "KoPubWorldBatang_Pro"],
    "조선굵은고딕": ["Chosun Gulgeun Gothic", "ChosunKg", "조선굵은고딕체"],
    "조선견고딕": ["Chosun Gyeon Gothic", "ChosunBg", "조선견고딕체"],
    "코트라 볼드": ["KOTRA Bold", "KOTRA 볼드체", "코트라 볼드체", "KOTRA_BOLD"],
    "프리젠테이션": ["Freesentation"],
    "코트라 도약": ["KOTRA Doyak", "KOTRA 도약체", "코트라 도약체", "KOTRA Leap"],
    "아리따 돋움": ["Arita Dotum KR", "Arita Dotum", "아리따 돋움 KR", "아리따-돋움"],
    "스위트": ["SUITE", "SUITE Variable"],
    "바탕": ["Batang"],
    "굴림": ["Gulim"],
    "돋움": ["Dotum"],
    "맑은 고딕": ["Malgun Gothic"],
    "Pretendard": ["프리텐다드", "Pretendard Variable"],
    "Noto Serif KR": ["노토 세리프 KR", "Noto Serif CJK KR"],
    "Noto Sans KR": ["노토 산스 KR", "Noto Sans CJK KR"],
    "G마켓 산스": ["G마켓 산스 TTF", "Gmarket Sans TTF", "Gmarket Sans", "Gmarket Sans Bold", "G마켓 산스 Bold", "G마켓 산스 B", "Gmarket Sans B"],
    "본명조": ["본명조 K", "본명조 KR", "Source Han Serif K", "Source Han Serif KR", "Source Han Serif Korean"],
    "본고딕": ["본고딕 K", "본고딕 KR", "Source Han Sans K", "Source Han Sans KR", "Source Han Sans Korean"],
}


def _key(name):
    return "".join(name.split()).casefold()


# GDI named cut(s), browser family, PostScript name, design weight, OS/2 weight.
# Two foundries encode their named Regular/SB cuts with atypical weight values.
_BROWSER_FACES = [
    (("G마켓 산스 TTF Bold", "Gmarket Sans TTF Bold"), "Gmarket Sans TTF", "GmarketSansTTFBold", 700, 700),
    (("세방고딕 2.0 Bold", "SEBANG Gothic 2.0 Bold"), "SEBANG GOTHIC 2.0", "SEBANGGOTHIC2.0B", 700, 700),
    (("나눔스퀘어 네오 OTF Bold", "NanumSquare Neo OTF Bold"), "NanumSquare Neo OTF", "NanumSquareNeo-cBd", 700, 700),
    (("에스코어 드림 4 Regular", "S-Core Dream 4 Regular"), "S-Core Dream 4", "S-CoreDream-4Regular", 400, 200),
    (("에스코어 드림 8 Heavy", "S-Core Dream 8 Heavy"), "S-Core Dream 8", "S-CoreDream-8Heavy", 800, 800),
    (("프리젠테이션 7 Bold", "Freesentation 7 Bold"), "Freesentation 7", "Freesentation-7Bold", 700, 700),
    (("코트라 볼드체", "KOTRA_BOLD"), "KOTRA", "KOTRA_BOLD-Bold", 700, 700),
    (("코트라 도약체", "KOTRA LEAP"), "KOTRA LEAP", "KOTRA LEAP", 400, 400),
    (("EBS 훈민정음 새론 SB", "EBS HMJE Saeron SB"), "EBS HMJE Saeron SB", "EBSHMJESaeronSB", 600, 400),
]
_FACE_INDEX = {_key(n): (css, ps, design, actual)
               for names, css, ps, design, actual in _BROWSER_FACES for n in names}


def browser_faces():
    return {name: _FACE_INDEX[_key(name)][:2] for name in families() if _key(name) in _FACE_INDEX}


def available_weights(name):
    weights = _windows_faces(name)
    face = _FACE_INDEX.get(_key(name))
    if face and face[3] in weights:
        return (face[2],)
    return weights


def supports_weight(name, weight):
    return sys.platform != "win32" or weight in available_weights(name)


def weight_catalog():
    if sys.platform == "win32":
        return {name: available_weights(name) for name in families()}
    return {}


def resolve(name, weight=None):
    installed = {_key(n): n for n in families()}
    variants = [name]
    for group, aliases in ALIASES.items():
        if _key(name) in map(_key, [group, *aliases]):
            variants.extend([group, *aliases])
            break
    # Windows often exposes individual weights as separate family names.
    if weight:
        cuts = {
            300: ("Light", "3 Light", "2 Light", "L"),
            400: ("Regular", "4 Regular"),
            600: ("SemiBold", "6 SemiBold", "SB"),
            700: ("Bold", "7 Bold", "B"),
            800: ("ExtraBold", "8 ExtraBold", "8 Heavy", "Heavy"),
        }[weight]
        named = [f"{base} {cut}" for base in variants for cut in cuts]
        variants = named + variants if weight != 400 else variants + named
    for candidate in variants:
        match = installed.get(_key(candidate))
        if match and (weight is None or supports_weight(match, weight)):
            return match
    return None


def catalog():
    return {group: [
        dict(title=t, body=b, title_weight=tw, body_weight=bw,
             installed_title=resolve(t, tw), installed_body=resolve(b, bw))
        for t, tw, b, bw in rows
    ] for group, rows in PRESETS.items()}


def bold_flag(family, weight):
    # DrawingML exposes only b=0/1. Avoid emboldening named cuts twice.
    if _key(family) in _FACE_INDEX:
        return False
    return weight >= 600 and not _key(family).endswith(
        ("bold", "heavy", "black", "굵게", "볼드체", "새론sb", "-cbd", "산스b"))


def validate(pair):
    if pair is None:
        return None
    roles = {"title", "body"}
    if not isinstance(pair, dict) or set(pair) not in (roles, roles | {"title_weight", "body_weight"}):
        raise ValueError("Expected title and body fonts")
    result = {}
    for role in ("title", "body"):
        name = pair[role]
        key = role + "_weight"
        if key in pair:
            if type(pair[key]) is not int or pair[key] not in (300, 400, 600, 700, 800):
                raise ValueError("Unsupported font weight")
            result[key] = pair[key]
        if not isinstance(name, str):
            raise ValueError(f"Invalid {role} family")
        family = name if name in families() else resolve(name, pair.get(key))
        if not family or (key in pair and not supports_weight(family, pair[key])):
            raise ValueError(f"Font unavailable for {role}. Choose another or restore original.")
        result[role] = family
    return result


def confirmed(project):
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
            family = pair["title" if role == "title" else "body"]
            face = _FACE_INDEX.get(_key(family))
            # CSS requires quoting for numeric family tokens. Keep the real
            # Office name separate from the browser-specific family.
            css = face[0] if face else family
            if face or any(ch.isdigit() for ch in css):
                css = json.dumps(css, ensure_ascii=False)
            attrs = {"font-family": css, "data-font-paired": "true", "data-pptx-face": family}
            key = "title_weight" if role == "title" else "body_weight"
            if role == "title" or key in pair:
                weight = pair.get(key, 700)
                # Named SB has OS/2 weight 400. Asking Chrome for 600 here
                # would synthesize extra bold over an already semibold cut.
                attrs["data-design-weight"] = str(weight)
                attrs["font-weight"] = str(face[3] if face and face[2] == weight else weight)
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
