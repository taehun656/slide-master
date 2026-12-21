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
from font_pair import confirmed, style_svg
from template_fill_pptx.applier import apply_plan


def check(project):
    client = create_app(str(project), idle_timeout=0).test_client()
    api = "/api/confirm"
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
