"""Verify the public selection contract and editable PPTX sources."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile

from confirm_ui.server import create_app
from design_pack_brand import build_brand
from pack_assets import ROOT, asset, manifest


def check():
    with TemporaryDirectory() as tmp:
        project = Path(tmp)
        client = create_app(str(project), idle_timeout=0).test_client()
        items = client.get('/api/catalogs').get_json()['templates']
        decks = json.loads((ROOT / 'templates/decks/decks_index.json').read_text(encoding='utf-8'))
        packs = set(manifest())
        expected = set(decks) | packs | {'free'}
        assert len(decks) == 6 and len(packs) == 60
        assert len(items) == len(expected) == 67
        assert {item['id'] for item in items} == expected
        for item in items:
            name = item['id']
            if name == 'free':
                continue
            with client.get('/api/template_preview/' + name) as cover:
                assert cover.status_code == 200 and cover.data, name
            if name in packs:
                assert item['defaults']['visual_style'] == 'pack:' + name
                build_brand(name, project / name)
                with ZipFile(asset(name, 'template')) as deck:
                    tree = ElementTree.fromstring(deck.read('ppt/presentation.xml'))
                    assert len(tree.find('{*}sldIdLst')) == item['page_count'], name
                    size = tree.find('{*}sldSz')
                    assert abs(int(size.get('cx')) / int(size.get('cy')) - 16/9) < .001, name
                    assert any(b'<a:t>' in deck.read(path) for path in deck.namelist()
                               if path.startswith('ppt/slides/slide') and path.endswith('.xml')), name
            else:
                assert item['canvas_format'] == ('ppt43' if name in {'exec_report', 'halifax_mmr'} else 'ppt169')
                assert len(list((ROOT / 'templates/decks' / name / 'templates').glob('*.svg'))) == item['page_count']
        assert client.get('/api/starter/unknown').status_code == 404
        print('OK: 6 built-ins, 60 native packs and brands, 66 covers, free design')


if __name__ == '__main__':
    check()
