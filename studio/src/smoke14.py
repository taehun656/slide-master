from pathlib import Path
import json,zipfile
from theme14 import colors,role,SERIES,series_for
from cases12 import sample_text,sample_pages
from records import bind
from layout import plans
from examples import narrative
from engine import render
import font_pair
styles=json.loads(Path('src/styles.json').read_text(encoding='utf8'))
entries=bind(sample_pages(),sample_text(),'가상 자료')
assert series_for(['계획','실적','전년'])[:3]==[SERIES[1],SERIES[0],SERIES[2]]
for i,st in enumerate(styles):
    pal=colors(st)
    assert pal['accent1']==st[1].upper()
    assert len(set(pal['accent'+str(j)] for j in range(1,7)))==6
    for parent,(ops,_,_) in plans(entries,st,{})+plans(*[narrative()[0],st,narrative()[1]]):
        for op in ops:
            if op[0] in ('text','rect','poly'):role(op[5] if op[0]=='text' else op[-1])
    if i in (1,5,9):
        render(entries,Path('evidence')/f'Design{i}.pptx',st,font_pair.PRESETS['default'][0],Path('evidence'),{})
        with zipfile.ZipFile(Path('evidence')/f'Design{i}.pptx') as z:
            assert all(v[1:].encode() in z.read('ppt/theme/theme1.xml') for v in pal.values())
            print('Style export PASS',st)
print(len(styles),'palettes and 12+6 layouts PASS')
