"""Local font discovery and opt-in gallery choices. Never fetch font files."""
from functools import lru_cache
import json
import re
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


# Our own picks. Group: Korean label, English label.
GROUPS = {
    "default": ("기본 추천", "Recommended"),
    "number": ("숫자 보고", "Number reports"),
    "talk": ("발표", "Talks"),
    "document": ("문서", "Documents"),
}

# id, title, weight, body, weight, name, English name, hint, English hint.
# Other installers share the ids, Korean names and hints. Keep them in step.
PAIRS = [
    ("default-1", "Pretendard", 700, "Pretendard", 400,
     "PE 재무", "PE finance", "제목과 숫자를 한 글꼴로 맞출 때", "One family for titles and figures"),
    ("default-2", "Noto Serif KR", 700, "Noto Sans KR", 400,
     "이사회", "Board", "바탕 제목으로 격식을 갖출 때", "A formal serif title"),
    ("default-3", "G마켓 산스", 700, "Pretendard", 400,
     "경영진 발표", "Executive", "굵은 제목으로 결론을 앞세울 때", "A heavy title that leads with the point"),
    ("default-4", "본명조", 700, "본고딕", 400,
     "공식 보고", "Formal report", "바탕 제목과 고딕 본문을 나눠 쓸 때", "Serif titles over sans body text"),
    ("number-1", "IBM 플렉스 산스 KR", 700, "IBM 플렉스 산스 KR", 400,
     "월간 실적", "Monthly results", "매달 같은 표를 채우는 실적 자료에", "Results that fill the same tables every month"),
    ("number-2", "노토 산스 KR", 700, "노토 산스 KR", 400,
     "결산 보고", "Closing report", "계정과 숫자가 많은 결산 자료에", "Closing reports with many accounts and figures"),
    ("number-3", "고딕 A1", 800, "나눔바른고딕", 400,
     "투자 검토", "Investment review", "핵심 숫자와 검토 의견을 함께 적을 때", "Key figures next to review comments"),
    ("number-4", "수트", 800, "IBM 플렉스 산스 KR", 400,
     "자금 현황", "Cash position", "잔액과 입출금을 날짜별로 보여 줄 때", "Balances and cash flows by date"),
    ("number-5", "프리젠테이션", 700, "노토 산스 KR", 400,
     "예산 계획", "Budget plan", "제목이 길고 항목이 많은 예산표에", "Budget tables with long titles and many items"),
    ("number-6", "Asta Sans", 700, "나눔스퀘어", 400,
     "지표 요약", "Key metrics", "주요 지표를 한 장에 모아 보여 줄 때", "Main metrics gathered on one page"),
    ("talk-1", "G마켓 산스", 700, "수트", 400,
     "사업 설명회", "Business briefing", "처음 듣는 사람에게 사업을 소개할 때", "Introducing a business to a new audience"),
    ("talk-2", "카페24 아네모네", 400, "나눔스퀘어", 400,
     "행사 안내", "Event notice", "날짜와 장소를 크게 알리는 화면에", "Showing dates and places in large type"),
    ("talk-3", "IBM 플렉스 산스 KR", 700, "프리텐다드", 400,
     "제품 소개", "Product intro", "제품 사진 옆에 짧은 설명을 붙일 때", "Short captions beside product photos"),
    ("talk-4", "G마켓 산스", 700, "노토 산스 KR", 400,
     "목표 발표", "Goals", "올해 목표와 숫자를 크게 보여 줄 때", "Showing this year's goals and figures in large type"),
    ("talk-5", "고딕 A1", 800, "수트", 400,
     "사내 교육", "Training", "순서와 방법을 차례로 설명할 때", "Explaining steps and methods in order"),
    ("talk-6", "조선견고딕", 400, "나눔바른고딕", 400,
     "성과 공유", "Results sharing", "회의에서 결과를 짧게 알릴 때", "Sharing results briefly in a meeting"),
    ("document-1", "노토 세리프 KR", 700, "노토 세리프 KR", 400,
     "정책 보고", "Policy report", "처음부터 끝까지 읽는 긴 보고서에", "Long reports read from start to finish"),
    ("document-2", "스위트", 700, "프리텐다드", 400,
     "사업 제안서", "Business proposal", "처음 만나는 상대에게 보내는 제안서에", "Proposals for someone you are meeting first"),
    ("document-3", "조선굵은고딕", 400, "노토 세리프 KR", 400,
     "조사 보고", "Research report", "조사 결과를 글로 자세히 풀어 쓸 때", "Findings explained in full text"),
    ("document-4", "프리텐다드", 700, "나눔바른고딕", 400,
     "업무 공문", "Official letter", "기관이나 거래처에 보내는 공문에", "Letters to agencies and clients"),
    ("document-5", "노토 세리프 KR", 700, "IBM 플렉스 산스 KR", 400,
     "검토 의견서", "Review opinion", "근거와 의견을 나눠 적는 문서에", "Documents that separate evidence and opinion"),
    ("document-6", "Asta Sans", 700, "노토 세리프 KR", 400,
     "운영 안내서", "Operations guide", "절차와 설명이 이어지는 안내서에", "Guides that mix procedures and explanation"),
]
# Plain (title, weight, body, weight) rows by group, for renderers.
PRESETS = {group: [row[1:5] for row in PAIRS if row[0].rsplit("-", 1)[0] == group]
           for group in GROUPS}

LIST_CHANGED = ("추천 글꼴 목록이 바뀌어 옛 번호는 쓸 수 없습니다. 새 목록에서 다시 고르세요. / "
                "The font list has changed. Choose again from the new list.")


def retired(pair_id):
    """True for a number from the earlier list. Never map it to a new pair."""
    return isinstance(pair_id, str) and re.fullmatch(r"(ppt|report)-[1-9]", pair_id) is not None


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
    keys = ("id", "title", "title_weight", "body", "body_weight", "name", "name_en", "hint", "hint_en")
    result = {group: [] for group in GROUPS}
    for row in PAIRS:
        item = dict(zip(keys, row))
        item["installed_title"] = resolve(item["title"], item["title_weight"])
        item["installed_body"] = resolve(item["body"], item["body_weight"])
        result[item["id"].rsplit("-", 1)[0]].append(item)
    return result


def bold_flag(family, weight):
    # DrawingML exposes only b=0/1. Avoid emboldening named cuts twice.
    if _key(family) in _FACE_INDEX:
        return False
    return weight >= 600 and not _key(family).endswith(
        ("bold", "heavy", "black", "굵게", "볼드체", "새론sb", "-cbd", "산스b"))


def validate(pair):
    if pair is None:
        return None
    if retired(pair):
        raise ValueError(LIST_CHANGED)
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
