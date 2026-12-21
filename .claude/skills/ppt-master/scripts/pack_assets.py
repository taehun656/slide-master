"""Fetch the pinned native decks and covers from the read-only source fork."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from hashlib import sha1
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'templates/design-packs'
REV = '4435fb31c22be72eaa52463ede159aef1c18125e'


@lru_cache(maxsize=1)
def manifest():
    return json.loads((CACHE / 'assets.json').read_text(encoding='utf-8'))


def blob_id(data):
    return sha1(b'blob %d\0' % len(data) + data).hexdigest()


def asset(slug, kind):
    name, expected = manifest()[slug][kind]
    path = CACHE / slug / ('cover.webp' if kind == 'cover' else 'template.pptx')
    if path.exists():
        if blob_id(path.read_bytes()) != expected:
            raise ValueError(f'Unexpected local file, refusing to overwrite: {path}')
        return path
    url = f'https://raw.githubusercontent.com/taehun656/design-diversity/{REV}/design-packs/{slug}/{name}'
    with urlopen(url, timeout=40) as response:
        data = response.read()
    if blob_id(data) != expected:
        raise ValueError(f'Unexpected Git blob for {slug}/{name}')
    path.parent.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    Path(tmp.name).replace(path)
    return path


def install(slug):
    asset(slug, 'cover')
    return asset(slug, 'template')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slug', nargs='?', choices=sorted(manifest()))
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=6) as pool:
        for result in pool.map(install, [args.slug] if args.slug else sorted(manifest())):
            print(result)
