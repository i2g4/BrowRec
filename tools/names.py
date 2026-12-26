import re,sys
# print only members with real (unscrambled) names, with their bodies' size
s=open(sys.argv[1],encoding='utf8').read().split('\n'); out=[]
for i,l in enumerate(s):
    m=re.match(r'^\t(?!\t)(?:public|private|protected|internal)[^=;(]*?\b([A-Za-z_]\w*)\s*(\(|;|=|$)',l)
    if m and not re.fullmatch(r'[A-Z]{11}',m[1]): out.append(f'{i+1}: {l.strip()[:150]}')
print('\n'.join(out[:int(sys.argv[2])]))
