from pathlib import Path
from zipfile import ZipFile
import hashlib,subprocess,os
assert hashlib.sha256(Path('w.zip').read_bytes()).hexdigest()=='ef128016dd1e51c59178c827ed5b8aa3322c57afa8675d930f8109505542ad74'
with ZipFile('w.zip') as z:
 for n in ['lib/net462/Microsoft.Web.WebView2.Core.dll','lib/net462/Microsoft.Web.WebView2.WinForms.dll','runtimes/win-x64/native/WebView2Loader.dll']:
  (Path('src')/Path(n).name).write_bytes(z.read(n))
 Path('licenses').mkdir(exist_ok=True)
 Path('licenses/WebView2.txt').write_bytes(z.read('LICENSE.txt'))
subprocess.run([str(Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'),'/nologo','/platform:x64','/target:winexe','/out:src/StudioView.exe','/r:src/Microsoft.Web.WebView2.Core.dll','/r:src/Microsoft.Web.WebView2.WinForms.dll',str(Path('src/Host.cs').resolve()),'/codepage:65001'],check=True)
