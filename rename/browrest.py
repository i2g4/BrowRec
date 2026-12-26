import sys,os,json; sys.path[:0]=['C:/RebornRec/port2018/tools','C:/RebornRec/web/tools/lib']; from browquad import *; from PIL import ImageDraw
J=[['Quest_Pirate1_Coin_Compass_Plate_Norm',68,506,56,60,0],['Grenade_PirateSkin_norm',408,720,200,216,0],['Coach_Trophy_Normal',504,796,100,108,0],['Quest_Dracula1_Coin_Compass_Plate_Norm',884,316,80,80,0],['CrossBow_Bow_Normal',144,580,76,80,0],['Shield_Texture_Wood_Normal',464,208,192,192,0],['RecCenter_CafeAssets_norm',296,424,50,54,0],['Quest_Dracula1_Coin_Compass_Plate_Norm',780,204,76,80,0],['Shield_RockSkin_Norm',464,192,192,192,0],['Quest_Pirate1_Coin_Compass_Plate_Norm',162,600,60,60,0],['MakerPen_Skin_Luxury_Spec',596,24,48,44,90]]; V=[]
for n in sorted({j[0] for j in J}):
    if len(sys.argv)>1 and sys.argv[1] not in n: continue
    p='Texture2D/'+n+'.png'; b=R+'link/brand/before_quad/'
    if not os.path.exists(O+p): shutil.copyfile(A+p,O+p)
    if not os.path.exists(b+n+'.png'): shutil.copyfile(A+p,b+n+'.png')
    im=Image.open(b+n+'.png'); a=np.asarray(im.convert('RGBA')).astype('f4').copy(); o=im.convert('RGBA'); fits=[]
    for _,x,y,w,h,rot in [j for j in J if j[0]==n]: fits.append((one_face(a,turned(x,y,w,h,rot),log=n,bump='norm' in n.lower()),x,y,w,h))
    q=Image.fromarray(a.clip(0,255).round().astype('u1'),'RGBA'); r=q.convert(im.mode); [r.save(P+p) for P in(N,A)]
    for s,x,y,w,h in fits: m=round(max(w,h)*.3); V.append((n,s,[z.crop((x-m,y-m,x+w+m,y+h+m)) for z in(o,q)]))
S=Image.new('RGB',(1520,1000)); d=ImageDraw.Draw(S)
for i,(n,s,z) in enumerate(V[:40]):
    for k,c in enumerate(z): g=Image.new('RGBA',c.size,(60,110,150,255)); g.alpha_composite(c); S.paste(g.resize((94,94),Image.BICUBIC).convert('RGB'),(i%8*190+k*95,i//8*200+14))
    d.text((i%8*190,i//8*200),f'{n[-26:]} {s:.2f}',fill=(255,255,0))
S.save(R+'shots/rest.png')
