"""Find what fills the Mac, and tidy a messy folder. Never deletes anything.
  python3 -I tidy.py big              biggest files and folders
  python3 -I tidy.py dupes            exact copies of the same file (1 MB and more)
  python3 -I tidy.py messy            folders with many loose files
  python3 -I tidy.py sort <folder>    shows how the loose files would be sorted; add --go to move them
  python3 -I tidy.py undo             puts the last sort back
  python3 -I tidy.py test             self-check
"""
import hashlib,json,os,shutil,stat,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser('~'); ROOTS=[H+'/'+x for x in('Desktop','Documents','Downloads','Movies','Music','Pictures')]
UNDO=os.path.dirname(os.path.realpath(__file__))+'/last-sort.json'
def private():   # private.txt: folder names, or paths starting with ~/, that stay closed
    try: L=[x.strip().rstrip('/') for x in open(os.path.dirname(os.path.realpath(__file__))+'/private.txt',encoding='utf-8')]
    except FileNotFoundError: return set()
    return {os.path.expanduser(x) for x in L if x and x[0]!='#'}
PRIVATE=private()
CODE={'node_modules','.git','.venv','venv','__pycache__','.wrangler','.astro','site-packages'}
PACK=('.app','.photoslibrary','.musiclibrary','.tvlibrary','.fcpbundle','.imovielibrary','.logicx','.band','.bundle','.framework')
KINDS={'Pictures':'png jpg jpeg heic webp gif svg tiff psd avif','Videos':'mp4 mov m4v mkv webm avi','Audio':'mp3 wav m4a aac flac aiff','Documents':'pdf doc docx txt md rtf pages odt epub','Sheets and slides':'xls xlsx csv numbers ppt pptx key','Archives and installers':'zip rar 7z tar gz dmg pkg iso','Web and code':'html htm css js ts py json sh'}
EXT={e:k for k,v in KINDS.items() for e in v.split()}
def mb(n): return f'{n/1e9:.1f} GB' if n>=1e9 else f'{n/1e6:.0f} MB'
def short(p): return p.replace(H,'~')
def walk():   # (path, stat) of every file, private folders, code and app packages left closed
    for root in ROOTS:
        for d,ds,fs in os.walk(root):
            ds[:]=[x for x in ds if x not in PRIVATE and x not in CODE and not x.endswith(PACK) and d+'/'+x not in PRIVATE]
            for f in fs:
                p=os.path.join(d,f)
                try: s=os.lstat(p)
                except OSError: continue
                if stat.S_ISREG(s.st_mode): yield p,s
def big():
    F=[(s.st_blocks*512,p,s) for p,s in walk()]; F.sort(key=lambda x:-x[0]); D={}
    for n,p,_ in F:
        d=os.path.dirname(p)
        while d not in ROOTS and len(d)>len(H): D[d]=D.get(d,0)+n; d=os.path.dirname(d)
    free=shutil.disk_usage(H).free; print(f'{mb(free)} free on the Mac. {len(F)} files seen.\n\nBIGGEST FILES')
    for n,p,s in F[:25]:
        if n>=50e6: print(f'  {mb(n)} | {short(p)} | changed {time.strftime("%d %b %Y",time.localtime(s.st_mtime))}')
    print('\nBIGGEST FOLDERS')
    for d,n in sorted(D.items(),key=lambda x:-x[1])[:15]: print(f'  {mb(n)} | {short(d)}')
    closed=[r+'/'+x for r in ROOTS if os.path.isdir(r) for x in os.listdir(r) if x in PRIVATE or r+'/'+x in PRIVATE]
    if closed: print('\nNot opened (private.txt): '+', '.join(short(x) for x in closed))
def sha(p,part=False):
    h=hashlib.sha256()
    try:
        with open(p,'rb') as f:
            if part: h.update(f.read(65536)); return h.digest()
            while b:=f.read(1<<20): h.update(b)
    except OSError: return None
    return h.digest()
def groups(items,key):
    g={}
    with ThreadPoolExecutor(4) as ex:
        for x,k in zip(items,ex.map(key,items)):
            if k is not None: g.setdefault(k,[]).append(x)
    return [v for v in g.values() if len(v)>1]
def same(files):   # same size, then same start, then every byte
    by={}; ino=set(); out=[]
    for p,s in files:
        if s.st_size<1e6 or s.st_flags&0x40000000 or (s.st_dev,s.st_ino) in ino: continue   # 0x40000000: only in iCloud, reading would download it
        ino.add((s.st_dev,s.st_ino)); by.setdefault(s.st_size,[]).append(p)
    for n,ps in by.items():
        if len(ps)>1:
            for g in groups(ps,lambda p:sha(p,True)): out+=[(n,sorted(x)) for x in groups(g,sha)]
    return sorted(out,key=lambda x:-x[0]*(len(x[1])-1))
def dupes():
    G=same(walk()); print(f'{len(G)} files exist more than once. Extra copies: up to {mb(sum(n*(len(g)-1) for n,g in G))} (less if the Mac already shares the space).')
    for n,g in G[:30]:
        print(f'\n  {mb(n)} each, {len(g)} copies'); [print('    '+short(p)) for p in g]
    if len(G)>30: print(f'\n  ... and {len(G)-30} smaller groups')
def loose(d): return sorted(f for f in os.listdir(d) if not f.startswith('.') and os.path.isfile(d+'/'+f) and not os.path.islink(d+'/'+f))
def messy():
    N={}
    for p,_ in walk():
        if not os.path.basename(p).startswith('.'): N.setdefault(os.path.dirname(p),[]).append(p)
    L=[(len(v),d,len({EXT.get(x.rsplit('.',1)[-1].lower(),'Other') for x in v})) for d,v in N.items()]
    L=[x for x in L if x[0]>=15 and x[2]>=3]; print(f'{len(L)} folders with 15 or more loose files of mixed kinds')
    for n,d,k in sorted(L,reverse=True)[:20]: print(f'  {n} files, {k} kinds | {short(d)}'+(' | PROJECT, do not sort' if project(d) else ''))
def project(d):
    while len(d)>len(H):
        if any(os.path.exists(d+'/'+x) for x in('.git','package.json','pyproject.toml','wrangler.toml','SKILL.md','CLAUDE.md')): return True
        d=os.path.dirname(d)
    return False
def free(p):   # never overwrite
    a,e=os.path.splitext(p); i=2
    while os.path.lexists(p): p=f'{a} {i}{e}'; i+=1
    return p
def sort(d,go,undo=UNDO):
    d=os.path.realpath(os.path.expanduser(d)); parts=set(d.split('/'))
    if not os.path.isdir(d): sys.exit('No such folder: '+d)
    if d in(H,'/',H+'/Desktop') or d.startswith(H+'/Library') or parts&PRIVATE or any((d+'/').startswith(x+'/') for x in PRIVATE if x[0]=='/') or project(d): sys.exit(f'{short(d)} is the Desktop, private, a project or a system folder: not sorted.')
    plan={}
    for f in loose(d):
        if f.endswith(('.crdownload','.download','.part')): continue   # still downloading
        plan.setdefault(EXT.get(f.rsplit('.',1)[-1].lower(),'Other') if '.' in f else 'Other',[]).append(f)
    for k,v in plan.items(): print(f'{k}: {len(v)} files | '+', '.join(v[:6])+(' ...' if len(v)>6 else ''))
    if not plan: return print('No loose files.')
    if not go: return print('\nNothing moved yet. Add --go to move them.')
    done=[]
    try:
        for k,v in plan.items():
            os.makedirs(d+'/'+k,exist_ok=True)
            for f in v:
                to=free(f'{d}/{k}/{f}'); os.rename(d+'/'+f,to); done.append([d+'/'+f,to])
    finally: json.dump(done,open(undo,'w'))
    print(f'\nMoved {len(done)} files. Put back with: undo')
def undo(log=UNDO):
    try: L=json.load(open(log))
    except (OSError,ValueError): sys.exit('Nothing to undo.')
    left=[]
    for a,b in L:
        if os.path.exists(b) and not os.path.lexists(a): os.rename(b,a)
        else: left.append(b)
    for d in {os.path.dirname(b) for _,b in L}:
        try: os.rmdir(d)   # only when empty
        except OSError: pass
    os.remove(log); print(f'{len(L)-len(left)} files are back.'+(f' Not moved back: {left}' if left else ''))
def test():
    with tempfile.TemporaryDirectory(dir=H) as t:
        t=os.path.realpath(t); w=lambda n,b:open(t+'/'+n,'wb').write(b); log=t+'/.log'
        w('a.png',b'x'*2_000_000); w('b.PNG',b'x'*2_000_000); w('c.png',b'x'*1_999_999+b'y'); w('noext',b'1'); os.mkdir(t+'/Pictures'); w('Pictures/a.png',b'old')
        g=same([(t+'/'+f,os.lstat(t+'/'+f)) for f in('a.png','b.PNG','c.png')]); assert [[os.path.basename(p) for p in x[1]] for x in g]==[['a.png','b.PNG']],g
        before=loose(t); sort(t,False,log); assert loose(t)==before
        sort(t,True,log); assert loose(t)==[] and open(t+'/Pictures/a.png','rb').read()==b'old' and os.path.exists(t+'/Pictures/a 2.png')
        undo(log); assert loose(t)==before and os.listdir(t+'/Pictures')==['a.png']
    print('self-check ok')
if __name__=='__main__':
    a=sys.argv[1:]; f={'big':big,'dupes':dupes,'messy':messy,'undo':undo,'test':test}
    if a and a[0]=='sort' and len(a)>1: sort(a[1],'--go' in a)
    elif a and a[0] in f: f[a[0]]()
    else: sys.exit(__doc__)
