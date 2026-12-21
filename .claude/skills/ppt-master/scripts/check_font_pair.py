"""Offline regression checks with synthetic names and deck data."""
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
from font_pair import bold_flag, catalog, confirmed, resolve, style_svg, validate
from template_fill_pptx.applier import apply_plan


def check(project):
    client = create_app(str(project), idle_timeout=0).test_client()
    api = "/api/confirm"
    presets = client.get("/api/fonts").get_json()["presets"]
    assert {k: len(v) for k, v in presets.items()} == {"default": 4, "ppt": 9, "report": 9}
    assert presets["ppt"][7]["title_weight"] == 400
    assert presets["report"][1]["body_weight"] == 300
    cuts = {"SUITE": (700,), "SUIT": (400,), "프리젠테이션 7 Bold": (700,),
            "KoPubWorld Batang Light": (300,), "나눔스퀘어 네오 OTF Bold": (700,),
            "에스코어 드림 4 Regular": (200,), "G마켓 산스 TTF Bold": (700,),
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
        assert named["ppt"][1]["installed_title"] == "나눔스퀘어 네오 OTF Bold"
        assert named["ppt"][1]["installed_body"] == "에스코어 드림 4 Regular"
        assert named["report"][5]["installed_body"] == "KoPubWorld Batang Light"
        assert not bold_flag(named["report"][5]["installed_title"], 700)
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
    print("OK: aliases, missing fonts, stages, copy modes, SVG, native text, table, chart, original")


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, patch("font_pair.families", return_value=["맑은 고딕", "Source Han Serif K"]):
        check(Path(tmp))
