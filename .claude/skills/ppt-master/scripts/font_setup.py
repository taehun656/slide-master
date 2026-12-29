"""Windows gallery setup. Only pinned assets in this distribution are eligible."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sys
import threading

import font_pair

PIN = "b6001d854342b33fe76a72f6076e6aee1a031ef7246c93c46fc9f82005a66836"


EXTRA = "extra"


def valid_id(pair):
    return pair == EXTRA or pair in [row[0] for row in font_pair.PAIRS]


def sources():
    raw = Path(__file__).with_name("font_sources.json").read_text(encoding="utf8")
    if hashlib.sha256(raw.encode()).hexdigest() != PIN:
        raise ValueError("Manifest mismatch")
    return json.loads(raw)


def rescan():
    font_pair._windows_faces.cache_clear()
    font_pair.families.cache_clear()


def missing():
    pairs = {row[0]: [row[1:3], row[3:5]] for row in font_pair.PAIRS}
    result = []
    for pkg in sources():
        for cut in pkg["files"]:
            needs = [(n, w) for n, w in cut["needs"] if not font_pair.resolve(n, w)]
            if not needs:
                continue
            # Fonts no current pair uses stay installable for direct choice and
            # older projects, but only when asked for by name.
            ids = [key for key, pair in pairs.items() if any(x in pair for x in needs)] or [EXTRA]
            result.append(dict(pkg=pkg, cut=cut, pairs=ids, label=needs[0][0] + " " +
                               "/".join(str(w) for w in sorted({w for n, w in needs}))))
    return result


def preference():
    return Path(os.environ["LOCALAPPDATA"]) / "SlideMaster" / "font-auto.txt"


def enabled():
    try:
        return preference().read_bytes() == PIN.encode()
    except OSError:
        return False


class Setup:
    def __init__(self):
        self.lock = threading.Lock()
        self.opened = False
        self.job = {}

    def status(self):
        rows = [dict(label=r["label"], pairs=r["pairs"], source=r["pkg"]["url"],
                     size=r["pkg"]["bytes"], terms=r["pkg"]["terms"], license=r["pkg"]["license"])
                for r in missing()]
        names = {row[0]: row[5:7] for row in font_pair.PAIRS}
        return dict(windows=True, rows=rows, names=names, auto=enabled(), job=self.job)

    def handle(self, data):
        if sys.platform != "win32":
            return dict(windows=False)
        with self.lock:
            action = data["action"]
            if action == "scan":
                rescan()
            elif action == "open" and not self.opened:
                self.opened = True
                if enabled():
                    self.start(None)
            elif action in ("enable", "disable"):
                self.consent(action == "enable")
            elif action == "install":
                self.start(data.get("pair"))
            return self.status()

    def consent(self, allow):
        import tempfile
        path = preference()
        if not allow:
            path.unlink(missing_ok=True)
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(PIN.encode())
        try:
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)

    def start(self, pair):
        if self.job.get("running"):
            return
        rescan()
        rows = [r for r in missing() if (pair in r["pairs"] if pair else r["pairs"] != [EXTRA])]
        self.job = dict(total=len(rows), done=0, current="", errors=[], pair=pair, running=bool(rows))
        if rows:
            threading.Thread(target=self.run, args=(rows,), daemon=True).start()

    def run(self, rows):
        from itertools import groupby
        try:
            for _, group in groupby(rows, key=lambda r: r["pkg"]["url"]):
                items = list(group)
                self.update(current=", ".join(r["label"] for r in items))
                try:
                    blob = download(items[0]["pkg"])
                except Exception as exc:
                    for r in items:
                        self.finish(r, exc)
                    continue
                for r in items:
                    try:
                        payload = extract(blob, r["cut"])
                        with install_lock():
                            rescan()
                            if needed(r["cut"]):
                                register(r["cut"], payload)
                                rescan()
                                if needed(r["cut"]):
                                    raise SetupError("등록 후 미인식 · 앱 재시작 / Restart app")
                    except Exception as exc:
                        self.finish(r, exc)
                    else:
                        self.finish(r)
        finally:
            rescan()
            self.update(running=False, current="")

    def update(self, **changes):
        with self.lock:
            self.job = {**self.job, **changes}

    def finish(self, item, exc=None):
        errors = self.job["errors"]
        if exc:
            reason = str(exc) if isinstance(exc, SetupError) else "설치 실패 / Installation failed"
            errors = errors + [item["label"] + " · " + reason]
        self.update(errors=errors, done=self.job["done"] + 1)


class SetupError(Exception):
    pass


def needed(cut):
    return any(not font_pair.resolve(n, w) for n, w in cut["needs"])


def verify(blob, record):
    if len(blob) != record["bytes"] or hashlib.sha256(blob).hexdigest() != record["sha256"]:
        raise SetupError("크기 또는 SHA-256 불일치 / Integrity check failed")


def download(pkg):
    import requests
    import time
    from urllib.parse import urlsplit

    url = pkg["url"]
    limit = pkg["bytes"]
    if not 0 < limit <= 64 * 1024 * 1024 or urlsplit(url).scheme != "https":
        raise SetupError("허용되지 않은 배포본 / Invalid source")
    with requests.Session() as session:
        session.trust_env = False  # never send netrc credentials
        deadline = time.monotonic() + 180
        try:
            for _ in range(2):
                with session.get(url, stream=True, timeout=(8, 25), allow_redirects=False,
                                 headers={"Accept-Encoding": "identity"}) as response:
                    if response.is_redirect:
                        target = response.headers["Location"]
                        parsed = urlsplit(target)
                        if (urlsplit(url).netloc != "github.com" or parsed.scheme != "https"
                                or parsed.netloc != "release-assets.githubusercontent.com"):
                            raise SetupError("출처 변경 / Unexpected redirect")
                        url = target
                        continue
                    if response.status_code != 200 or response.headers.get("Content-Encoding", "identity") != "identity":
                        raise SetupError("배포처 응답 오류 / Publisher unavailable")
                    buf = bytearray()
                    for part in response.iter_content(65536):
                        if len(buf) + len(part) > limit or time.monotonic() > deadline:
                            raise SetupError("다운로드 한도 초과 / Download limit")
                        buf.extend(part)
                    verify(buf, pkg)
                    return buf
        except requests.RequestException:
            raise SetupError("연결 실패 / Network error") from None
    raise SetupError("배포처 오류 / Invalid response")


def extract(blob, cut):
    import io
    import zipfile
    if (Path(cut["name"]).name != cut["name"] or ":" in cut["name"]
            or Path(cut["name"]).suffix.lower() not in (".ttf", ".otf")
            or not 0 < cut["bytes"] <= 32 * 1024 * 1024):
        raise SetupError("지원하지 않는 파일 / Invalid font")
    member = cut["member"]
    if member:
        # The archive itself has already matched its pin. Never unpack to disk.
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            matches = [i for i in z.infolist() if i.filename == member]
            if (len(matches) != 1 or matches[0].file_size != cut["bytes"]
                    or matches[0].flag_bits & 1 or matches[0].external_attr >> 28 == 10
                    or Path(member).is_absolute() or ".." in Path(member).parts):
                raise SetupError("압축 항목 오류 / Invalid archive member")
            with z.open(matches[0]) as f:
                blob = f.read(cut["bytes"] + 1)
    verify(blob, cut)
    if blob[:4] not in (b"OTTO", b"\x00\x01\x00\x00"):
        raise SetupError("글꼴 형식 오류 / Invalid font signature")
    return blob


@contextmanager
def install_lock():
    """Serialize registration across gallery processes for this user."""
    import msvcrt
    path = preference().with_name("install.lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as f:
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


REGISTRY = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


def font_dir():
    return Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"


def activate(path):
    import ctypes
    if not ctypes.windll.gdi32.AddFontResourceW(str(path)):
        raise SetupError("Windows 등록 실패 / Activation failed")
    ctypes.windll.user32.SendMessageTimeoutW(0xffff, 0x001D, 0, 0, 2, 1000, None)


def register(cut, payload):
    import winreg
    verify(payload, cut)
    path = font_dir() / cut["name"]
    path.parent.mkdir(parents=True, exist_ok=True)
    value = cut["full"] + (" (OpenType)" if path.suffix.lower() == ".otf" else " (TrueType)")
    created = added = False
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, REGISTRY, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
        try:
            existing = winreg.QueryValueEx(key, value)[0]
        except FileNotFoundError:
            existing = None
        if existing is not None and existing != str(path):
            raise SetupError("기존 등록 충돌 / Registration conflict")
        try:
            if path.exists():
                if path.is_symlink() or path.stat().st_size != len(payload) or path.read_bytes() != payload:
                    raise SetupError("기존 파일 보존 / File conflict")
            else:
                # Windows rename fails if another installer won the race.
                import tempfile
                with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
                    staging = Path(f.name)
                try:
                    staging.write_bytes(payload)
                    verify(staging.read_bytes(), cut)
                    staging.rename(path)
                    created = True
                finally:
                    staging.unlink(missing_ok=True)
            verify(path.read_bytes(), cut)
            if existing is None:
                winreg.SetValueEx(key, value, 0, winreg.REG_SZ, str(path))
                added = True
            activate(path)
        except Exception:
            if added and winreg.QueryValueEx(key, value)[0] == str(path):
                winreg.DeleteValue(key, value)
            if created:
                path.unlink(missing_ok=True)
            raise
