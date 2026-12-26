# the announcer's "Please quit Rec Room": "Brow" out of the announcer's own "Bonus round" + the line's own "Rec"
import sys; sys.path.insert(0,'C:/RebornRec/port2018/tools'); from browvoice import *
a=load(V+'orig/AnnounceNewUpdate.ogg'); q=load(S['Bonus round'],1)[:,0]; G=int(.012*R)
def join(p,g=G):
    y=p[0]
    for x in p[1:]: h=min(g,len(y),len(x)); w=np.linspace(0,1,h); y=np.concatenate([y[:-h],y[-h:]*(1-w)+x[:h]*w,x[h:]])
    return y
for name,b1,r0,r1 in(('1',.075,.36,.60),('2',.06,.375,.63),('3',.085,.35,.56)):
    r=a[int(4.32*R):int(4.70*R)].mean(1); c=join([q[int(.0*R):int(b1*R)],q[int(r0*R):int(r1*R)]]); k=(f0(a[int(3.66*R):int(5.0*R)]) or 230)/(f0(c) or 280); c=fade(shift(c,min(1.2,max(.75,k))),.004,.02); c*=loud(r)/loud(c); m=join([c,r]); m=fade(m,.004,.03)
    x=a.copy(); y=np.concatenate([x[:int(4.315*R)],np.repeat(m[:,None],2,1),np.zeros((int(.12*R),2)),x[int(5.06*R):]]); print(name,round(k,2),len(m)/R,len(y)/R)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(R),'-i','-','-c:a','libvorbis','-q:a','7',V+f'ann/{name}.ogg'],input=np.clip(y,-.99,.99).astype(np.float32).tobytes(),check=True)

for name,e,k,h in(('4',.372,1.12,0),('5',.372,1.25,0),('6',.36,1.2,1)):   # Coach's "Brow", moved to the announcer's pitch
    r=a[int(4.32*R):int(4.70*R)].mean(1); b=rec('coach_browrec_welcome',.09,e)
    b=fade(shift(b,k),.004,.02); b*=loud(r)/loud(b)*(1.1 if h else 1); m=fade(join([b,r],int(.01*R)),.004,.03)
    y=np.concatenate([a[:int(4.315*R)],np.repeat(m[:,None],2,1),np.zeros((int(.12*R),2)),a[int(5.06*R):]])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(R),'-i','-','-c:a','libvorbis','-q:a','7',V+f'ann/{name}.ogg'],input=np.clip(y,-.99,.99).astype(np.float32).tobytes(),check=True)
