"""Local, two-pass slop-rewrite handoff for editable Korean body lines."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

SKILL = Path(".claude/skills/slop-rewrite")
MODES = ("rewrite", "review", "skip")
# Only permit these exact, one-way reductions. Never normalize numbers or names.
REDUCTIONS = {
    "하였습니다": "했습니다", "되었습니다": "됐습니다",
    "하였음": "했음", "되었음": "됐음", "하였고": "했고", "되었고": "됐고",
    "하였으며": "했으며", "되었으며": "됐으며",
    "진행 중에 있습니다": "진행 중입니다", "할 수가 있습니다": "할 수 있습니다",
    "할 예정으로 있습니다": "할 예정입니다",
}


def allowed(before, after):
    if before == after:
        return True
    for old, new in REDUCTIONS.items():
        for end in (".", ""):
            if before.endswith(old + end) and after == before[:-len(old + end)] + new + end:
                return True
    return False


def invoke(work, *args):
    share = Path.home() / ".local/share"
    root = Path(os.environ.get("SLOP_REWRITE_HOME", share / "slop-rewrite")).expanduser()
    exe = Path(os.environ.get("SLOP_REWRITE_PYTHON", share / "slop-rewrite-venv" /
                              ("Scripts/python.exe" if os.name == "nt" else "bin/python"))).expanduser()
    if not exe.is_file() or not (root / SKILL / "scripts/check_all.py").is_file():
        raise FileNotFoundError
    # Exclude personal guides, taste, git metadata, logs and caches.
    mirror = work / "runtime"
    for folder, pattern in ((Path(".claude/skills/styleguide-builder/scripts"), "*.py"),
                            (Path("styleguides/report"), "title-claims.md"),
                            (SKILL / "scripts", "*.py"), (Path("principles"), "*.md"),
                            (SKILL / "references", "base-guidelines.json")):
        dest = mirror / folder
        dest.mkdir(parents=True)
        for item in (root / folder).glob(pattern):
            shutil.copyfile(item, dest / item.name)
    brief = SKILL / "references/subagent.md"
    shutil.copyfile(root / brief, mirror / brief)
    shutil.copyfile(root / "LICENSE", mirror / "LICENSE")
    cmd = [str(exe.absolute()), "-B", "-X", "utf8", str(SKILL / "scripts/check_all.py"),
           "--guide", "없음", *args]
    result = subprocess.run(cmd, cwd=mirror, encoding="utf-8", capture_output=True,
                            timeout=90, env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    if result.returncode or ("--orig" in args and "판정: PASS" not in result.stdout):
        raise ValueError
    return result.stdout


def run(project, mode=None, candidate=None):
    result = project / "confirm_ui/result.json"
    if result.exists():
        choice = json.loads(result.read_text(encoding="utf-8"))
        if choice.get("status") != "confirmed":
            raise SystemExit("선택 확정 후 실행하세요.")
        mode = mode or choice.get("copy_mode", "rewrite")
    mode = mode or "rewrite"
    if mode not in MODES or (candidate and mode != "rewrite"):
        raise SystemExit("선택 모드를 확인하세요. 윤문 모드에서만 후보를 적용합니다.")
    draft = json.loads((project / "draft.json").read_text(encoding="utf-8"))
    if not isinstance(draft, dict) or not all(isinstance(v, dict) for v in draft.values()):
        raise SystemExit("draft.json 형식을 확인하세요.")
    body = {k: v["body"] for k, v in draft.items() if "body" in v}
    if any(not isinstance(v, str) or not v.strip() or len(v.splitlines()) != 1 or
           v != v.strip() for v in body.values()):
        raise SystemExit("본문은 ID마다 한 줄씩 입력하세요.")
    if mode == "skip" or not body:
        return "skip", draft
    changed = []
    try:
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            orig = work / "body.md"
            orig.write_text("\n\n".join(body.values()), encoding="utf-8")
            if mode == "review":
                report = invoke(work, "--bundle", orig)
                print("# check_all" + report.rsplit("# check_all", 1)[-1])
                return "review", draft
            if not candidate:
                prompt = invoke(work, "--prompt", "--record", work / "record.md", orig)
                print("PPT 본문은 다음 문장 끝 표현만 축약 가능:", REDUCTIONS)
                print(prompt.partition("## 출력")[0])
                print("본문만 순서대로 한 줄씩, 빈 줄로 구분해 새 후보 파일에 쓰세요.")
                print(orig.read_text(encoding="utf-8"))
                return "pending", draft
            proposed = candidate.read_text(encoding="utf-8").replace("\r\n", "\n").removesuffix("\n")
            lines = proposed.split("\n\n")
            changed = [i for i, (a, b) in enumerate(zip(body.values(), lines), 1) if a != b]
            safe = len(lines) == len(body) and all(map(allowed, body.values(), lines))
            if safe:
                edited = work / "body.taste.md"
                edited.write_text(proposed, encoding="utf-8")
                try:
                    invoke(work, "--orig", orig, edited)
                except ValueError:
                    safe = False
            if not safe:
                for index in changed:
                    print(f"본문 {index}: {list(body.values())[index-1]!r} → {lines[index-1]!r}", file=sys.stderr)
                if len(lines) != len(body):
                    print(f"본문 수 {len(body)} → {len(lines)}", file=sys.stderr)
                raise ValueError
            for key, value in zip(body, lines):
                draft[key]["body"] = value
            return "verified", draft
    except FileNotFoundError:
        print("설치 또는 입력 파일 누락. docs/slide-copy.md 확인. 원문 유지.", file=sys.stderr)
    except (OSError, ValueError, subprocess.SubprocessError):
        print("검증 실패. 원문 유지. 변경 본문 순번 또는 구조 오류:", changed, file=sys.stderr)
    return "original", draft


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--mode", choices=MODES)
    parser.add_argument("--candidate", type=Path)
    options = parser.parse_args()
    state, content = run(options.project, options.mode, options.candidate)
    print(json.dumps({"state": state, "slides": content}, ensure_ascii=False))
