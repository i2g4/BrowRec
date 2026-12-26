import sys,os; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browface import *
for n in('caution','Plaid','Wood'):
  n='Texture2D/PaintBallMachineGun_Texture_'+n+'.png'; keep(n); im=Image.open(O+n); a=np.asarray(im.convert('RGBA')).astype('f4').copy(); x0,y0,x1,y1=556,378,716,550; p=a[y0:y1,x0:x1]; bg=np.median(p.reshape(-1,4),0); ink=np.median(p[p[...,0]>bg[0]+35],0); print(bg,ink)
  hole=np.zeros(p.shape[:2],bool); hole[6:-6,6:-6]=True; f=heal(p.copy(),hole); r=np.random.RandomState(3); f[hole]+=r.randn(int(hole.sum()),1)*np.array([1,1,1,0])*.8
  s=138; m=np.zeros(p.shape[:2],'f4'); m[17:17+s,12:12+s]=one(s,.066); d=2
  sh=np.clip(gauss(m,3.2)*1.25,0,1)*(1-m); f[...,:3]*=1-.8*sh[...,None]; hi=np.clip(m-np.roll(m,(d,d),(0,1)),0,1); lo=np.clip(m-np.roll(m,(-d,-d),(0,1)),0,1); f=f*(1-m[...,None])+ink*m[...,None]; f[...,:3]+=(hi*0-lo*0)[...,None]
  a[y0:y1,x0:x1]=f; q=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA').convert(im.mode)
  for P in(N,A): q.save(P+n)
  v=Image.new('RGB',(1500,750)); [v.paste(z.convert('RGB').crop((520,340,760,580)).resize((740,740),Image.BICUBIC),(i*755,0)) for i,z in enumerate((im,q))]; v.save(R+'shots/gun_'+n[38:-4]+'.png')
