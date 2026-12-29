import sys,os,json,subprocess,threading,tempfile,shutil,base64,uuid,traceback,re,webbrowser
from pathlib import Path
from sources import extract,BASE
import screen,story,engine,bridge,font_pair
from layout import plans
root=Path(os.environ['LOCALAPPDATA'])/'SlideMasterStudio2'
styles=json.loads((BASE/'styles.json').read_text('utf8'))
fonts=[row[1:5] for row in font_pair.PAIRS]
class Studio:
    def __init__(self,work):
        self.work=work;self.files=[];self.history=[];self.cursor=-1;self.pending=None
        self.stop=threading.Event();self.saved=None;self.approval=None
    def status(self,op,prompt=None):
        s=bridge.Server(root,self.stop)
        try:
            if op=='login':s.authenticate()
            return s.draft(prompt) if prompt else s.status()
        finally:s.close()
    def run(self,a):
        op=a['op']
        if op=='init':
            return dict(styles=[s[0] for s in styles],fonts=[dict(group=font_pair.GROUPS[r[0].rsplit('-',1)[0]][0],name=r[5],faces=r[1]+' / '+r[3],hint=r[7]) for r in font_pair.PAIRS],thumbs=[screen.example(styles[k],i) for i,k in enumerate([2,0,1])],codex=bool(bridge.locate('codex')))
        if op=='template':return screen.example(styles[a['index']],a['index'])
        if op in ('login','status'):return self.status(op)
        if op in ('guide','install','claude','advanced','fonts'):
            if op=='guide':os.startfile(str(BASE/'Guide.txt'))
            elif op in ('install','claude'):webbrowser.open('https://developers.openai.com/codex/cli/' if op=='install' else 'https://code.claude.com/docs/en/setup')
            else:subprocess.Popen([sys.executable]+([] if getattr(sys,'frozen',False) else [str(BASE/'main.py')])+['--advanced']+(['--fonts'] if op=='fonts' else []))
            return
        if op in ('append','remove'):
            if op=='append':
                name=Path(a['name']).name
                if not name or len(self.files)>=12 or any(f['name']==name for f in self.files):raise ValueError('같은 이름을 제외하고 12개까지 추가하세요.')
                if len(a['data'])>26666668:raise ValueError('파일당 20MB 이하만 지원합니다.')
                with tempfile.TemporaryDirectory(dir=self.work) as tmp:
                    f=Path(tmp)/('input'+Path(name).suffix.lower())
                    f.write_bytes(base64.b64decode(a['data'],validate=True))
                    self.files.append(extract(f,name))
            else:self.files.pop(a['index'])
            return [dict(name=f['name'],count=len(f['rows']),warnings=f['warnings'],tables=len(f['tables'])) for f in self.files]
        if op=='inspect':return self.files[a['index']]['rows']
        if op in ('create','edit'):
            if op=='create':
                ctx=dict(brief=a['brief'].strip(),length=a['length'],style=styles[a['style']],font=fonts[a['font']],office=a['office'])
                ctx['data']=story.ledger(self.files,ctx['brief'])
                old=[];scope=[];req=ctx['brief']
            else:
                h=self.history[self.cursor];ctx=h['ctx'];old=h['pages'];req=a['request'].strip()
                scope=list(range(len(old))) if a['all'] else [h['slides'][a['slide']]['parent']]
                if not req:raise ValueError('수정 요청을 입력하세요.')
            if a['provider']!='local':
                body=story.prompt(ctx,old,scope,req)
                self.approval=(ctx,old,scope,req,body,a['provider'])
                return dict(consent=body,provider=a['provider'])
            pages=story.change([old[i] for i in scope],req) if old else story.local(ctx)
            return self.process(ctx,old,scope,req,pages,'로컬')
        if op=='approve':
            ctx,old,scope,req,body,provider=self.approval
            self.approval=None
            reply=self.status('draft',body) if provider=='chat' else a['answer']
            return self.process(ctx,old,scope,req,engine.parse(reply),'ChatGPT' if provider=='chat' else 'Claude 직접 입력')
        if op=='commit':
            if not self.pending:raise ValueError('적용할 변경이 없습니다.')
            self.commit(self.pending)
        elif op=='discard':self.pending=None
        elif op=='goto':
            if not 0<=a['index']<len(self.history):raise ValueError('범위를 벗어났습니다.')
            self.cursor=a['index'];self.pending=None
        elif op=='save':
            import tkinter as tk
            from tkinter import filedialog
            win=tk.Tk();win.withdraw();win.attributes('-topmost',True)
            try:
                name=filedialog.asksaveasfilename(parent=win,title='새 이름으로 저장',initialfile=f'Studio-v{self.cursor+1}.pptx',defaultextension='.pptx',filetypes=[('PowerPoint','*.pptx')])
            finally:win.destroy()
            if not name:return ''
            if Path(name).suffix.lower()!='.pptx':raise ValueError('PPTX 확장자로 저장하세요.')
            try:
                with open(name,'xb') as f:f.write(self.history[self.cursor]['path'].read_bytes())
            except FileExistsError:raise ValueError('기존 파일은 보존합니다. 다른 이름을 선택하세요.')
            self.saved=name;return Path(name).name
        elif op=='open' and self.saved:os.startfile(self.saved);return
        else:raise ValueError('요청을 확인하세요.')
        return self.view()
    def process(self,ctx,old,scope,req,pages,mode):
        update=story.validate(ctx,pages,[old[i] for i in scope])
        if old:
            pages=old.copy()
            for i,p in zip(scope,update):pages[i]=p
            if pages==old:raise ValueError('변경할 부분이 없습니다. 다른 요청을 입력하세요.')
        else:pages=update
        lines,tables=ctx['data']
        entries=[(dict(p,sourceLabel=' · '.join(dict.fromkeys(lines[r][0].split(' · ')[0] for r in p['refs']))[:66]),None if p['table'] is None else tables[p['table']][0]) for p in pages]
        opts={i:(p['layout'],p['chart']) for i,p in enumerate(pages)}
        path=self.work/(uuid.uuid4().hex+'.pptx')
        engine.render(entries,path,ctx['style'],ctx['font'],self.work,opts)
        scenes=plans(entries,ctx['style'],opts)
        screens,renderer=screen.screens(path,scenes,ctx['style'],ctx['office'])
        slides=[]
        for (i,scene),src in zip(scenes,screens):
            p=pages[i];refs=[]
            for j in p['refs']:
                loc,row=lines[j]
                left,_,cells=loc.rpartition('!')
                if left and re.fullmatch(r'[A-Z]+[0-9]+(?:,[A-Z]+[0-9]+)*',cells) and len(cells.split(','))==len(row.split(' | ')):
                    for cell,v in zip(cells.split(','),row.split(' | ')):
                        refs.append((left+'!'+cell,v or '미집계'))
                else:refs.append((loc,row))
            slides.append(dict(parent=i,title=p['title'],image=src,refs=refs,layout=str(scene[1]),chart=str(scene[2])))
        h=dict(ctx=ctx,pages=pages,path=path,slides=slides,renderer=renderer,reason=mode+' · '+(req or '초안')[:52])
        if old:self.pending=h
        else:self.commit(h)
        return self.view()
    def commit(self,h):
        self.history=self.history[:self.cursor+1]+[h]
        self.cursor+=1;self.pending=None
    def view(self):
        h=self.pending or self.history[self.cursor]
        return dict(slides=h['slides'],renderer=h['renderer'],style=h['ctx']['style'][0],pending=bool(self.pending),cursor=self.cursor,history=[x['reason'] for x in self.history],reason=h['reason'])
def main():
    root.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=root,ignore_cleanup_errors=True) as tmp:
        app=Studio(Path(tmp))
        host=subprocess.Popen([str(BASE/'StudioView.exe'),str(Path(tmp)/'profile')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,encoding='utf8',creationflags=subprocess.CREATE_NO_WINDOW,cwd=BASE)
        import queue
        q=queue.Queue()
        def receive():
            for line in host.stdout:
                msg=json.loads(line)
                if msg['op']=='cancel':app.stop.set()
                else:q.put(msg)
            app.stop.set();q.put(None)
        threading.Thread(target=receive,daemon=True).start()
        while True:
            a=q.get()
            if a is None:break
            app.stop.clear()
            try:result=dict(value=app.run(a))
            except Exception as e:
                if not getattr(sys,'frozen',False):traceback.print_exc()
                result=dict(error=str(e)[:500] if isinstance(e,(ValueError,InterruptedError,OverflowError)) else '작업 실패 · 파일 형식, Windows 및 Office 상태를 확인하세요. '+type(e).__name__)
            try:
                host.stdin.write(json.dumps(dict(result,id=a['id']))+'\n');host.stdin.flush()
            except OSError:break
        host.wait(timeout=6)
        import time
        for i in range(12):
            try:shutil.rmtree(tmp);break
            except OSError:time.sleep(.2)
if __name__=='__main__':
    if '--advanced' in sys.argv:import studio
    else:main()
