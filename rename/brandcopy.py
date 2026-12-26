# copies every changed picture from link/brand/new into the project; every one must have its original kept and the same size
import glob,os,shutil,sys; sys.path.insert(0,'C:/RebornRec/web/tools/lib'); from PIL import Image
R='C:/RebornRec/port2018/'; A=R+'ripped/ExportedProject/Assets/'; O=R+'link/brand/orig/'; N=R+'link/brand/new/'; L=[]; t=0
for p in glob.glob(N+'**/*.png',recursive=True):
    n=p.replace('\\','/')[len(N):]; t+=1; assert os.path.exists(O+n),'no original kept: '+n; a=Image.open(p); a.load(); assert a.size==Image.open(O+n).size,'size: '+n
    if open(p,'rb').read()!=open(A+n,'rb').read(): shutil.copyfile(p,A+n); L.append(n.split('/')[-1])
print(t,'changed pictures in all, copied now',len(L),L)
