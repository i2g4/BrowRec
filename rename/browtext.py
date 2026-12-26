# written "Rec Room" -> "BrowRec" in scenes and prefabs (only lines a player reads). Room names (Rec Center, Rec Royale ...), web addresses, code names stay. Backups: link/brand/text/
import re,os,shutil,glob,sys
A='C:/RebornRec/port2018/ripped/ExportedProject/Assets/'; K='C:/RebornRec/port2018/link/brand/text/'; tot=0
KEY=re.compile(r'^\s*(- )?(m_Text|m_text|Message|defaultMessage|[A-Za-z]*Message|Description|Title|message|description|title|Tooltip\w*|Name|FriendlyName|DisplayName): ')
R=re.compile(r'#?(?:REC ROOM|Rec Room|RecRoom)')
def sub(m):
    t=m[0]; return '#BrowRec' if t[0]=='#' else 'BROWREC' if t=='REC ROOM' else 'BrowRec'
for f in [p for e in('unity','prefab','asset') for p in glob.glob(A+'**/*.'+e,recursive=True)]:
    if os.path.getsize(f)>400e6: continue
    b=open(f,'rb').read()
    if not re.search(rb'Rec Room|RecRoom|REC ROOM',b): continue
    s=b.decode('utf8'); L=s.split('\n'); on=False; n=0
    for i,l in enumerate(L):
        if re.match(r'\s*(- )?[A-Za-z_]\w*:( |$)',l) or l.startswith('---'): on=bool(KEY.match(l)) and not re.search(r'm_TypeName|assembly|Path|https?:|/r/',l)
        if on and R.search(l) and not re.search(r'RecRoom[.A-Z]\w*[.,+]|Recroom-',l): x=R.sub(sub,l); n+=x!=l; print(os.path.basename(f),i+1,x.strip()[:150]) if x!=l else 0; L[i]=x
    if n and 'apply' in sys.argv:
        o=K+f.replace('\\','/')[len(A):]; os.makedirs(os.path.dirname(o),exist_ok=True)
        if not os.path.exists(o): shutil.copy(f,o)
        open(f,'wb').write('\n'.join(L).encode('utf8'))
    tot+=n
print(tot,'lines')
