from xml.etree import ElementTree as ET
from pathlib import Path
import json
def geometry(templates):
    def read(name): return ET.parse(templates/(name+'.svg')).getroot()
    def rects(name,width):
        return [[int(r.get(k)) for k in ('x','y','width','height')] for r in read('charts/'+name).findall('.//{*}rect') if r.get('width')==width]
    deck=read('decks/halifax_mmr/templates/03d_content_chart_commentary')
    slots={s.get('id'):[float(v) for v in s.get('data-pptx-placeholder-bounds').split()] for s in deck.findall('.//*[@data-pptx-placeholder-bounds]')}
    rule=read('decks/exec_report/templates/01_cover').find(".//*[@id='layout-cover-rule']")
    arrow=next(a for a in read('charts/chevron_process').findall('.//{*}polygon') if a.get('points').startswith('235,220'))
    values=dict(cards=rects('kpi_cards','560'),compare=rects('comparison_columns','340'),
        plot=slots['exhibit-slot'],notes=slots['commentary-slot'],accent=rule.get('fill'),
        arrow=[[int(x) for x in v.split(',')] for v in arrow.get('points').split()])
    assert len(values['cards'])==4 and len(values['compare'])==3
    Path('src/geometry.json').write_text(json.dumps(values),encoding='utf8')
