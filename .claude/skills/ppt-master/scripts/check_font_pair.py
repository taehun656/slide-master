"""Offline regression checks with synthetic names and deck data."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches

from confirm_ui.server import create_app
from font_pair import (ALIASES, GROUPS, LIST_CHANGED, PAIRS, _key, bold_flag, catalog, confirmed,
                       resolve, retired, style_svg, validate)
from template_fill_pptx.applier import apply_plan


# Digests of the title/body families in the earlier list. Weights are ignored.
EARLIER = {
    "01b78efe6159", "184c73d23a1b", "1a2d70a3081a", "2c7dc0106829", "3f4893716022",
    "443955dc6b43", "53cdb7bd502b", "66f57bfeabe3", "677e89b887e4", "719e3c8e100e",
    "793a30efecbb", "9689da1db597", "9a04f1778566", "b38e56269cd4", "c122fadc0bea",
    "c832e4e04e64", "c943970bdae7", "cac6215a9ef2",
}
SAME_DESIGN = {"본고딕": "Noto Sans KR", "본명조": "Noto Serif KR"}


def design(name):
    name = SAME_DESIGN.get(name, name)
    for group, aliases in ALIASES.items():
        if _key(name) in map(_key, [group, *aliases]):
            return _key(group)
    return _key(name)


def digest(title, body):
    return hashlib.sha256(f"{design(title)}/{design(body)}".encode()).hexdigest()[:12]


def check_list():
    assert design("프리텐다드") == design("Pretendard")
    assert design("본고딕") == design("노토 산스 KR") and design("본명조") == design("노토 세리프 KR")
    assert design("수트") != design("스위트")
    # Known members prove the digests still detect the earlier list, also by alias.
    assert digest("SUIT", "나눔바른고딕") in EARLIER and digest("SUITE", "본명조") in EARLIER
    assert len(EARLIER) == 18 and len(PAIRS) == 22
    assert len({row[0] for row in PAIRS}) == len({row[5] for row in PAIRS}) == 22
    assert all(text.strip() for row in PAIRS for text in row[5:])
    ours = [row for row in PAIRS if not row[0].startswith("default-")]
    base = [digest(row[1], row[3]) for row in PAIRS if row[0].startswith("default-")]
    mine = [digest(row[1], row[3]) for row in ours]
    assert len(ours) == len(set(mine)) == 18
    assert not set(mine) & EARLIER, "matches the earlier list"
    assert not set(mine) & set(base), "matches a default pair"


def check(project):
    client = create_app(str(project), idle_timeout=0).test_client()
    api = "/api/confirm"
    presets = client.get("/api/fonts").get_json()["presets"]
    assert {k: len(v) for k, v in presets.items()} == {"default": 4, "number": 6, "talk": 6, "document": 6}
    groups = client.get("/api/fonts").get_json()["groups"]
    assert [row[0] for row in groups] == list(GROUPS) == ["default", "number", "talk", "document"]
    assert presets["talk"][1]["title_weight"] == 400
    first = presets["number"][0]
    assert (first["id"], first["name"], first["hint"]) == ("number-1", "월간 실적", "매달 같은 표를 채우는 실적 자료에")
    # A number from the earlier list must be refused, not mapped to a new pair.
    refused = client.post(api, json={"font_pair": "report-3"})
    assert refused.status_code == 400 and refused.get_json()["error"] == LIST_CHANGED
    assert retired("ppt-9") and not retired("ppt-10") and not retired("talk-1") and not retired(None)
    cuts = {"SUITE": (700,), "SUIT": (400,), "프리젠테이션 7 Bold": (700,),
            "KoPubWorld Batang Light": (300,), "나눔스퀘어 네오 OTF Bold": (700,),
            "에스코어 드림 4 Regular": (200,), "G마켓 산스 TTF Bold": (700,), "NanumSquare": (400,),
            "세방고딕 2.0 Bold": (700,), "Pretendard": (400,), "ChosunGu": (400,),
            "EBS 훈민정음 새론 SB": (400,)}
    with patch("font_pair.families", return_value=list(cuts)), patch(
            "font_pair._windows_faces", side_effect=cuts.get), patch("font_pair.sys.platform", "win32"):
        assert resolve("G마켓 산스", 700) == "G마켓 산스 TTF Bold"
        assert resolve("세방고딕", 700) == "세방고딕 2.0 Bold"
        assert resolve("조선굵은고딕", 400) is None
        assert resolve("Pretendard", 700) is None
        assert client.post(api, json={"font_pair": dict(title="Pretendard", body="SUIT",
                                                        title_weight=700, body_weight=400)}).status_code == 400
        assert resolve("EBS 훈민정음 새론", 600) == "EBS 훈민정음 새론 SB"
        assert resolve("수트") == "SUIT" and resolve("스위트") == "SUITE"
        named = catalog()
        assert named["talk"][0]["installed_title"] == "G마켓 산스 TTF Bold"
        assert named["talk"][0]["installed_body"] == "SUIT"
        assert named["number"][4]["installed_title"] == "프리젠테이션 7 Bold"
        assert named["number"][4]["installed_body"] is None
        assert not bold_flag(named["number"][4]["installed_title"], 700)
        # Fonts outside the current list keep their aliases for direct choice.
        assert resolve("나눔스퀘어 네오", 700) == "나눔스퀘어 네오 OTF Bold"
        assert resolve("에스코어 드림", 400) == "에스코어 드림 4 Regular"
        assert resolve("KoPub 월드 바탕", 300) == "KoPubWorld Batang Light"
        # A project confirmed with an earlier pair stores names and still opens.
        saved = dict(title="세방고딕 2.0 Bold", body="KoPubWorld Batang Light", title_weight=700, body_weight=300)
        (project / "confirm_ui").mkdir(exist_ok=True)
        (project / "confirm_ui/result.json").write_text(
            json.dumps({"status": "confirmed", "font_pair": saved}, ensure_ascii=False), encoding="utf-8")
        assert confirmed(project) == saved
        assert not bold_flag("조선견고딕", 400)
        assert validate(dict(title="Freesentation", body="KoPub 월드 바탕",
                             title_weight=700, body_weight=300))["title"] == "프리젠테이션 7 Bold"
    assert client.post(api, json={"font_pair": dict(title="본명조", body="맑은 고딕",
                                                    title_weight=999, body_weight=400)}).status_code == 400
    assert client.post(api, json={"font_pair": {"title": "Unknown", "body": "Sample"}}).status_code == 400
    choice = {"title": "본명조", "body": "Malgun Gothic"}
    pair = {"title": "Source Han Serif K", "body": "맑은 고딕"}
    assert client.post(api, json={"stage": "stage1", "font_pair": choice}).status_code == 200
    assert confirmed(project) is None
    for mode in ("rewrite", "review", "skip"):
        assert client.post(api, json={"copy_mode": mode, "font_pair": choice}).status_code == 200
        assert confirmed(project) == pair
        assert json.loads((project / "confirm_ui/result.json").read_text(encoding="utf-8"))["copy_mode"] == mode

    svg = project / "page.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><text data-font-role="title">'
                   '<tspan>실적 Q3</tspan></text><text font-family="Original">123</text></svg>', encoding="utf-8")
    assert style_svg([svg], pair) == style_svg([svg], pair, check=True) == 1
    title, fixed = ET.parse(svg).getroot()
    assert title[0].get("font-family") == pair["title"] and title.get("font-weight") == "700"
    assert fixed.get("font-family") == "Original" and fixed.text == "123"

    sb = dict(title="EBS 훈민정음 새론 SB", body="SUIT", title_weight=600, body_weight=400)
    style_svg([svg], sb)
    title = ET.parse(svg).getroot()[0]
    assert title.get("data-design-weight") == "600" and title.get("font-weight") == "400"
    assert title.get("data-pptx-face") == sb["title"]
    assert title.get("font-family") == '"EBS HMJE Saeron SB"'

    source = project / "source.pptx"
    output = project / "filled.pptx"
    deck = Presentation()
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    box = slide.shapes.add_textbox(0, 0, Inches(8), Inches(1))
    box.text = "Old"
    table = slide.shapes.add_table(1, 2, 0, Inches(2), Inches(8), Inches(1))
    table.table.cell(0, 0).text = "Fixed"
    data = CategoryChartData()
    data.categories = ["Q2", "Q3"]
    data.add_series("Revenue", [1200, 1350])
    slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, 0, Inches(4), Inches(8), Inches(2), data)
    deck.save(source)
    plan = {"slides": [{"source_slide": 1, "replacements": [
        {"shape_id": box.shape_id, "text": "실적 Q3", "font_role": "title"}],
        "table_edits": [{"shape_id": table.shape_id, "cells": [
            {"row": 0, "col": 0, "text": "Fixed", "old_text": "Fixed"},
            {"row": 0, "col": 1, "text": "1,350"}]}]}]}
    apply_plan(source, plan, output, font_pair=pair)
    with ZipFile(source) as before, ZipFile(output) as after:
        for name in before.namelist():
            if name.startswith(("ppt/charts/", "ppt/embeddings/", "ppt/slideMasters/")):
                assert before.read(name) == after.read(name), name
    shapes = Presentation(output).slides[0].shapes
    run = shapes[0].text_frame.paragraphs[0].runs[0]
    assert run.font.name == pair["title"] and run.font.bold
    cells = shapes[1].table.rows[0].cells
    assert cells[0].text_frame.paragraphs[0].runs[0].font.name is None
    assert cells[1].text == "1,350" and cells[1].text_frame.paragraphs[0].runs[0].font.name == pair["body"]
    assert client.post(api, json={"font_pair": None}).status_code == 200
    assert confirmed(project) is None
    print("OK: own list, earlier projects, aliases, missing fonts, stages, copy modes, SVG, native text, table, chart, original")


if __name__ == "__main__":
    check_list()
    with TemporaryDirectory() as tmp, patch("font_pair.families", return_value=["맑은 고딕", "Source Han Serif K"]):
        check(Path(tmp))
