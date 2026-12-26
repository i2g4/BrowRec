# the real logo letters as separate shapes (measured from the 3D logo), plus B and W in the same style
O,C='#da5c37','#e9d9ca'
L={ # name: (outline, holes)  capital height 256
'R':('M0 6Q0 0 6 0L118 0C160 0 197 40 197 91C197 130 178 158 150 176Q147 179 150 183L193 248Q197 256 189 256L129 256Q121 256 117 249L83 193Q76 186 76 194L76 247Q76 256 67 256L6 256Q0 256 0 250z','M76 84Q76 78 82 78L103 78C118 78 124 88 124 96C124 104 118 111 104 111L82 113Q76 113 76 107z'),
'B':('M0 6Q0 0 6 0L112 0C152 0 182 28 182 68C182 92 171 111 154 122C181 132 201 154 201 187C201 228 169 256 122 256L6 256Q0 256 0 250z','M76 64Q76 58 82 58L98 58C111 58 117 66 117 76C117 86 111 94 98 94L82 94Q76 94 76 88zM76 160Q76 154 82 154L105 154C120 154 127 164 127 175C127 187 120 197 105 197L82 197Q76 197 76 191z'),
'E':('M0 6Q0 0 6 0L173 0Q179 0 179 6L179 72Q179 77 174 77L84 77Q76 77 76 85Q76 94 84 94L166 94Q171 94 171 99L171 161Q171 166 166 166L84 166Q76 166 76 174Q76 183 84 183L173 183Q179 183 179 189L179 250Q179 256 173 256L6 256Q0 256 0 250z',''),
'C':('M240 75L176 102Q172 104 168 102A49 54 0 1 0 169 153Q172 149 176 151L240 181A125 138 0 1 1 240 75z',''),
'O':('M0 131A129 137 0 0 1 258 131A129 137 0 0 1 0 131z','M79 131A50 54 0 0 0 179 131A50 54 0 0 0 79 131z'),
'M':('M0 6Q0 0 6 0L72 0L137 82L201 0L258 0Q264 0 264 6L264 250Q264 259 255 259L209 259Q200 259 200 250L197 108Q196 101 190 106L137 167Q134 170 131 167L73 104Q67 101 67 108L69 248Q69 259 59 259L8 259Q0 259 0 250z','')}
def flip(d,w,h): # half a turn: M becomes W
    import re; t=re.findall(r'[MLQCz]|-?\d+',d); o=''; k=0
    for x in t:
        if x.isalpha(): o+=x; k=0
        else: o+=('%d'%((w if k%2==0 else h)-int(x)))+' '; k+=1
    return o.replace(' z','z')
L['W']=(flip(L['M'][0],264,256),'')
def face(x,y,w,h,s=23):
    X=x+w; Y=y+h; r='<rect x="%g" y="%g" width="%g" height="%g" rx="24" fill="%s" stroke="%s" stroke-width="%d"/>'%(x,y,w,h,C,O,s); l=lambda d:'<path d="%s" fill="none" stroke="%s" stroke-width="%d"/>'%(d,O,s)
    b=y+54; return r+l('M%g %gL%g %g'%(x,b,X,b))+l('M%g %gL%g %g'%(x+w*.322,b,x+w*.322,y+h*.526))+l('M%g %gL%g %g'%(x+w*.674,b,x+w*.674,y+h*.526))+l('M%g %gQ%g %g %g %g'%(x,y+h*.623,x+w/2,y+h*.902,X,y+h*.623))
def make(name,W,H,letters,f,fill):
    s='<svg version="1.1" xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0,0,%d,%d">'%(W,H,W,H)
    x,y,w,h=f; s+='<rect x="%g" y="%g" width="%g" height="%g" rx="55" fill="%s" stroke="none"/>'%(x-31.5,y-31.5,w+63,h+63,C)+''.join('<path d="%s" fill="%s" stroke="none"/>'%(d,C) for d in fill)
    for c,a,b in letters: s+='<path transform="translate(%g,%g)" d="%s" fill="%s" stroke="%s" stroke-width="40" stroke-linejoin="round"/>'%(a,b,L[c][0],C,C)
    for c,a,b in letters: s+='<path transform="translate(%g,%g)" d="%s" fill="%s" fill-rule="evenodd" stroke="none"/>'%(a,b,L[c][0]+L[c][1],O)
    open(name,'w',newline='\n').write(s+face(*f)+'</svg>'); print(name,len(s))
make('RecRoom-letters.svg',970,678,[('R',26,127),('E',217,127),('C',386,127),('R',26,384),('O',205,384),('O',443,384),('M',680,384)],(621.5,37.5,311,341),['M60 160L900 160L900 520L60 520z','M60 500L640 500L640 600L200 575z'])
# BROW on top, REC and the face below: the same trick as the original, turned around
w=[('B',26,26),('R',222,26),('O',401,26),('W',638,26)]; y=282
make('BrowRec-logo.svg',928,678,w+[('R',26,y),('E',217,y),('C',386,y)],(611.5,y+12,279,333),['M60 80L640 80L690 200L705 262L767 196L830 262L860 262L860 480L60 480z'])
im=lambda n,x,yy,w:'<img src="%s" style="position:absolute;left:%dpx;top:%dpx;width:%dpx">'%(n,x,yy,w)
open('k.html','w').write('<body style="margin:0;background:#222">'+im('logo1.svg',10,10,460)+im('RecRoom-letters.svg',480,10,460)+'<div style="position:absolute;left:10px;top:350px;width:460px">'+im('logo1.svg',0,0,460)+im('RecRoom-letters.svg',0,0,460)[:-2]+';mix-blend-mode:difference"></div>'+im('BrowRec-logo.svg',480,350,460))
