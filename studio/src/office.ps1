param([string]$File)
$ErrorActionPreference='Stop'
$p=New-Object -ComObject PowerPoint.Application
$d=$p.Presentations.Open($File,-1,0,0)
try{
 foreach($s in $d.Slides){$s.Export(($File+'.'+$s.SlideIndex+'.png'),'PNG',1280,720)}
}finally{$d.Close()}
