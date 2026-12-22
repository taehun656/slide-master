"""PowerPoint color-scheme load, save and reopen on a disposable copy, no profile changes."""
import win32com.client as win
import sys,shutil
from pathlib import Path
from PIL import Image
folder=Path(sys.argv[1]).resolve()
dest=folder/'themes'
dest.mkdir(exist_ok=True)
colors=Path('C:/Program Files/Microsoft Office/root/Document Themes 16/Theme Colors')
app=win.DispatchEx('PowerPoint.Application')
def render(d,path):
    out=Image.new('RGB',(1206,341*((d.Slides.Count+1)//2)),'#CAD2DA')
    for i,sl in enumerate(d.Slides):
        png=path.with_name(path.name+str(i+1)+'.png')
        sl.Export(str(png),'PNG',1280,720)
        with Image.open(png) as im:out.paste(im.resize((600,337)),(3+603*(i%2),2+341*(i//2)))
    out.save(path.with_suffix('.png'))
for name in sys.argv[2:]:
    source=folder/(name+'.pptx')
    copy=dest/(name+'-test.pptx')
    shutil.copyfile(source,copy)
    for ix,theme in enumerate(['Studio','Aspect','Red Violet']):
        d=app.Presentations.Open(str(copy),False,False,False)
        try:
            pal=d.SlideMaster.Theme.ThemeColorScheme
            print(name,theme,'before',pal.Colors(5).RGB,flush=True)
            if ix:
                pal.Load(str(colors/(theme+'.xml')))
                d.Saved=False
                d.Save()
            expected=[pal.Colors(i).RGB for i in range(5,11)]
        finally:d.Close()
        d=app.Presentations.Open(str(copy),True,True,False)
        try:
            current=[d.SlideMaster.Theme.ThemeColorScheme.Colors(i).RGB for i in range(5,11)]
            assert current==expected
            print('reopened',theme,d.Slides.Count,current,flush=True)
            render(d,dest/(name+'-'+theme.replace(' ','')))
        finally:d.Close()
        if ix:shutil.copyfile(copy,dest/(name+'-'+theme.replace(' ','')+'.pptx'))
