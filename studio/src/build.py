from pathlib import Path
import json,re,sys,shutil,subprocess,importlib.metadata as md
repo=Path('..').resolve()
import hostbuild
scripts=repo/'.claude/skills/ppt-master/scripts'
sys.path.insert(0,str(scripts.resolve()))
from assets import geometry
geometry(scripts.parent/"templates")
import confirm_ui.server as server,font_pair
items=server._template_catalog_entries()+server._design_pack_catalog_entries()
js=(scripts/'confirm_ui/static/app.js').read_text(encoding='utf8')
names=dict(re.findall(r'\["([\w-]+)", "([^"]+)"\]',js.split('var templateGroups = ')[1].split('];')[0]))
index={i['id']:i for i in items}
order=list(names)+sorted(set(index)-set(names))
assert len(names)==10 and len(order)==66 and sum(map(len,font_pair.PRESETS.values()))==22
data=[]
for k in order:
    c=index[k]['primary_color']
    if not re.fullmatch('#[a-fA-F0-9]{6}',c): c='#164477'
    data.append([names.get(k,index[k]['label']),c,['report','executive','rail','editorial','ink','report','rail','executive','minimal','editorial'][len(data)] if len(data)<10 else ['minimal','rail','executive','editorial','ink','report'][len(data)%6]])
Path('src/styles.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
lic=Path('licenses')
lic.mkdir(exist_ok=True)
for name,path in [('slide-master',repo/'LICENSE'),('nsis','nsis/COPYING'),('Python',Path(sys.base_prefix)/'LICENSE.txt'),('Tk',Path(sys.base_prefix)/'tcl/tk8.6/license.terms')]:
    shutil.copy(path,lic/(name+'.txt'))
shutil.copytree(Path(md.distribution('pypdfium2')._path)/'licenses',lic/'pdfium',dirs_exist_ok=True)
for d in md.distributions():
    if d.name.lower() in ('pip','setuptools'): continue
    for f in d.files or []:
        if any(t in f.name.lower() for t in ('licen','copying','notice','copyright')) and not f.name.endswith(('.py','.pyc')):
            shutil.copy(d.locate_file(f),lic/(d.name+'-'+f.name))
subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--windowed','--name','SlideMasterStudio','--paths',str(scripts),'--collect-data','pptx','--add-data',str(scripts/'pptx_shapes/data')+';pptx_shapes/data','--add-data',str(scripts/'font_sources.json')+';.','--add-data','src/styles.json;.','--add-data','src/geometry.json;.','--add-data','src/Guide.txt;.','--add-data','licenses;licenses','--collect-all','pypdfium2','--collect-all','pypdfium2_raw','src/main.py'],check=True)
import clean_template
base=Path('dist/SlideMasterStudio')
for item in ('StudioView.exe','Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.WinForms.dll','WebView2Loader.dll','app.html','ocr.ps1','office.ps1'):shutil.copy(Path('src')/item,base/'_internal'/item)
files=list(base.rglob('*'))
Path('src/remove.nsh').write_text('\n'.join(('RMDir' if p.is_dir() else 'Delete')+' "$INSTDIR'+chr(92)+str(p.relative_to(base))+'"' for p in sorted(files,key=lambda p:-len(p.parts))),encoding='utf-8-sig')
subprocess.run(['nsis/makensis.exe','/INPUTCHARSET','UTF8','src/setup.nsi'],check=True)
