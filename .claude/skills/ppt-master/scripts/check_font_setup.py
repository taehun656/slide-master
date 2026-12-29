"""Offline checks. Never install a font or touch the actual user preferences."""
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import urlsplit
from zipfile import ZipFile

from confirm_ui.server import create_app
import font_pair
import font_setup as fs


def reject(fn, *args):
    try:
        fn(*args)
    except (fs.SetupError, ValueError):
        return
    raise AssertionError("Invalid input accepted")


def manifest():
    covered = []
    for pkg in fs.sources():
        assert urlsplit(pkg["url"]).scheme == urlsplit(pkg["license"]).scheme == "https"
        assert len(pkg["sha256"]) == 64 and pkg["bytes"] <= 64 * 1024 ** 2
        for cut in pkg["files"]:
            assert Path(cut["name"]).suffix.lower() in (".ttf", ".otf")
            assert len(cut["sha256"]) == 64 and cut["bytes"] < 32 * 1024 ** 2
            covered.extend(map(tuple, cut["needs"]))
    required = {(n, w) for group in font_pair.PRESETS.values() for t, tw, b, bw in group
                for n, w in [(t, tw), (b, bw)]}
    assert len(covered) == len(set(covered)) and required <= set(covered)
    with patch.object(Path, "read_text", return_value="[]"):
        reject(fs.sources)
    with patch.object(font_pair, "resolve", side_effect=lambda n, w: None if w == 700 else n):
        rows = fs.missing()
        assert all(r["label"].endswith("700") for r in rows)
        assert sum("default-1" in r["pairs"] for r in rows) == 1
    with patch.object(font_pair, "resolve", return_value=None), patch.object(fs, "rescan"), \
            patch.object(fs.threading, "Thread") as thread:
        def queued(pair):
            setup = fs.Setup()
            setup.start(pair)
            return thread.call_args.kwargs["args"][0]
        extra, bulk = queued(fs.EXTRA), queued(None)
        assert len(extra) + len(bulk) == len(fs.missing()) and extra and bulk
        assert all(r["pairs"] == [fs.EXTRA] for r in extra)
        assert not any(fs.EXTRA in r["pairs"] for r in bulk)
        assert {r["cut"]["name"] for r in queued("number-1")} == {
            "IBMPlexSansKR-Bold.ttf", "IBMPlexSansKR-Regular.ttf"}


def archive():
    data = b"OTTOtest"
    cut = dict(name="cut.otf", member="folder/cut.otf", bytes=len(data),
               sha256=hashlib.sha256(data).hexdigest())
    buf = io.BytesIO()
    with ZipFile(buf, "w") as z:
        z.writestr(cut["member"], data)
        z.writestr("../escape.otf", data)
    blob = buf.getvalue()
    assert fs.extract(blob, cut) == data
    for change in [dict(name="app.exe"), dict(member="../escape.otf"),
                   dict(bytes=2), dict(sha256="0" * 64)]:
        reject(fs.extract, blob, {**cut, **change})
    reject(fs.verify, b"OTTOevil", cut)
    reject(fs.download, dict(url="http://example.invalid/", bytes=8))
    with patch("requests.Session.get") as get:
        get.return_value.__enter__.return_value.headers = {"Location": "https://example.invalid/"}
        get.return_value.__enter__.return_value.is_redirect = True
        reject(fs.download, dict(url="https://github.com/owner/release", bytes=8))
        assert get.call_count == 1


def endpoints(root):
    path = root / "confirm_ui" / "recommendations.json"
    path.parent.mkdir()
    path.write_text('{"gallery":true}', encoding="utf8")
    client = create_app(str(root), idle_timeout=0).test_client()
    origin = "http://127.0.0.1:5031"
    def post(action="open", extra=None, **headers):
        return client.post("/api/font-setup", base_url=origin,
                           headers={"Origin": origin, "X-Slide-Setup": "1", **headers},
                           json={"action": action, **(extra or {})}).status_code
    assert post(Origin="https://example.invalid") == 403
    assert post(Host="attacker.invalid:5031") == 403
    assert post(**{"X-Slide-Setup": "", "Sec-Fetch-Site": "cross-site"}) == 403
    assert post("install", {"pair": "report-10"}) == 400
    assert post("install", {"pair": "report-3"}) == post("install", {"pair": "ppt-1"}) == 409
    assert post("install", {"pair": None, "url": "https://example.invalid"}) == 400
    with patch.object(fs, "preference", return_value=root / "prefs" / "test"), \
            patch.object(fs, "missing", return_value=[]), patch.object(fs.sys, "platform", "win32"):
        assert post() == 200 and not fs.enabled()
        assert post("enable") == 200 and fs.enabled()
        with patch.object(fs, "PIN", "different"):
            assert not fs.enabled()
        assert post("disable") == 200 and not fs.enabled()
    with patch.object(fs.sys, "platform", "linux"):
        assert fs.Setup().handle({"action": "install", "pair": None}) == {"windows": False}
    path.write_text("{}", encoding="utf8")
    assert post() == 403


if __name__ == "__main__":
    manifest()
    archive()
    with TemporaryDirectory() as folder:
        endpoints(Path(folder))
    print("OK: pinned coverage, weights, archive, redirects, local gallery, consent, non-Windows")
