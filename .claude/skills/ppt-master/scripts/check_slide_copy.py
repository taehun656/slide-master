"""Integration smoke test using a real local slop-rewrite installation."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from slide_copy import run


def check():
    body = "모래별 연구소의 2026년 3분기 매출은 전년 대비 +12.5% 증가하였습니다."
    new = body.replace("하였습니다", "했습니다")
    locked = dict(title="고정 제목", subtitle="부제", note="단위 백만원",
                  table=[["장비", -3]], chart=[1, 2])
    draft = {"p1": dict(locked, body=body)}
    with TemporaryDirectory(prefix="slide copy ") as tmp:
        project = Path(tmp)
        source = project / "draft.json"
        source.write_text(json.dumps(draft), encoding="utf-8")
        candidate = project / "body.taste.md"
        candidate.write_text(new, encoding="utf-8")
        ui = project / "confirm_ui"
        ui.mkdir()
        result = ui / "result.json"
        with redirect_stdout(StringIO()) as output:
            assert run(project) == ("pending", draft)
            assert "지키는 것" in output.getvalue()
            assert run(project, candidate=candidate) == ("verified", {"p1": dict(locked, body=new)})
            for mode in ("review", "skip"):
                result.write_text(json.dumps(dict(status="confirmed", copy_mode=mode)), encoding="utf-8")
                snapshot = {f: f.read_bytes() for f in project.rglob("*") if f.is_file()}
                assert run(project) == (mode, draft)
                assert snapshot == {f: f.read_bytes() for f in project.rglob("*") if f.is_file()}
                try:
                    run(project, candidate=candidate)
                except SystemExit:
                    pass
                else:
                    raise AssertionError(mode)
            assert "사전 검사" in output.getvalue()
        with redirect_stderr(StringIO()) as errors:
            for token, change in [("12.5", "12.6"), ("+", "-"), ("%", "%p"), ("3분기", "4분기"),
                                  ("모래별", "새별"), ("매출은", "매출은 광고 덕분에"), ("", "추가")]:
                candidate.write_text(new.replace(token, change, 1), encoding="utf-8")
                assert run(project, "rewrite", candidate) == ("original", draft)
            assert errors.getvalue().count("검증 실패") == 7
            with patch.dict(os.environ, SLOP_REWRITE_HOME=str(project / "absent")):
                assert run(project, "rewrite") == ("original", draft)
                assert run(project, "skip") == ("skip", draft)
            assert "설치" in errors.getvalue()
        assert json.loads(source.read_text(encoding="utf-8")) == draft
    print("OK: prompt, verified copy, locked fields, review, skip, 7 rejected edits, missing install")


if __name__ == "__main__":
    check()
