from pathlib import Path
import zipfile
p=Path('dist/SlideMasterStudio/_internal/pptx/templates/default.pptx')
with zipfile.ZipFile(p) as z:
    files=[(i,z.read(i)) for i in z.infolist()]
with zipfile.ZipFile(p,'w') as z:
    for i,b in files:
        if i.filename=='docProps/core.xml':
            import re
            b=re.sub(b'<cp:lastModifiedBy>.*?</cp:lastModifiedBy>',b'<cp:lastModifiedBy>Slide Master Studio</cp:lastModifiedBy>',b)
        z.writestr(i,b)
