import sys,json,base64,re,unicodedata,numpy as np
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from esame import ESAME
def liscia(t): t=unicodedata.normalize('NFD',t.lower()); t=''.join(c for c in t if not '\u0300'<=c<='\u036f'); return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',t)).strip()
def carica(p):
    j=json.load(open(p)); f=lambda a:(np.frombuffer(base64.b64decode(a[1]),np.int8).astype(np.float32)*a[0])
    return j['k'],j['d'],j['h'],f(j['w1']).reshape(j['d'],j['h']),f(j['b1']),f(j['w2']).reshape(j['h'],len(j['k'])),f(j['b2'])
def h(s,D):
    x=2166136261
    for c in s: x=((x^ord(c))*16777619)&0xffffffff
    return x%D
def tratti(t,D):
    t=liscia(t); v={}
    for w in t.split(' '):
        if not w: continue
        v[h('='+w,D)]=1.0; q='<'+w+'>'
        for n in(3,4):
            for i in range(len(q)-n+1): v[h(q[i:i+n],D)]=.6
    p=t.split(' ')
    for a,b in zip(p,p[1:]): v[h(a+'_'+b,D)]=.8
    s=sum(x*x for x in v.values())**.5 or 1; return {k:x/s for k,x in v.items()}
K,D,H,W1,B1,W2,B2=carica(sys.argv[1])
ok=tot=0; sbagli=[]
for k,fr in ESAME.items():
    for f in fr:
        z=B1.copy()
        for i,x in tratti(f,D).items(): z+=W1[i]*x
        l=np.tanh(z)@W2+B2; p=np.exp(l-l.max()); p/=p.sum(); j=int(p.argmax()); tot+=1
        if K[j]==k: ok+=1
        else: sbagli.append((f,k,K[j],round(float(p[j]),2)))
print(f'capisce {ok} frasi su {tot} ({100*ok//tot}%)')
if '-v' in sys.argv: [print(f'  {f:38} voleva {k:11} ha capito {g} {p}') for f,k,g,p in sbagli]
