import re,unicodedata,random,json,base64,numpy as np,sys
sys.path.insert(0,'.'); from insegna import F
import os
ESCLUDI=set()
if os.environ.get('ESAME'):
    sys.path.insert(0,'prove'); from esame import ESAME
    ESCLUDI={x for v in ESAME.values() for x in v}
from frasi import R
random.seed(3); np.random.seed(3); D=4096; H=int(os.environ.get('H','64'))
def liscia(t): t=unicodedata.normalize('NFD',t.lower()); t=''.join(c for c in t if not '\u0300'<=c<='\u036f'); return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',t)).strip()
def h(s):
    x=2166136261
    for c in s: x=((x^ord(c))*16777619)&0xffffffff
    return x%D
def tratti(t):
    t=liscia(t); v={}
    for w in t.split(' '):
        if not w: continue
        v[h('='+w)]=1.0; q='<'+w+'>'
        for n in(3,4):
            for i in range(len(q)-n+1): v[h(q[i:i+n])]=.6
    p=t.split(' ')
    for a,b in zip(p,p[1:]): v[h(a+'_'+b)]=.8
    s=sum(x*x for x in v.values())**.5 or 1; return {k:x/s for k,x in v.items()}
def denso(ts):
    M=np.zeros((len(ts),D),np.float32)
    for i,t in enumerate(ts):
        for k,x in tratti(t).items(): M[i,k]=x
    return M
K=list(F); PRE=['','','','oggi ','senti ','uffa ','oddio ','guarda ','boh ','ma ','sai che ','allora ','ti dico che ']; POST=['','','',' oggi',' davvero',' da morire',' tantissimo',' adesso',' un sacco',' ultimamente']
def refuso(s):
    if len(s)<6: return s
    i=random.randrange(1,len(s)-1); r=random.random()
    return s[:i]+s[i+1:] if r<.35 else s[:i]+s[i]+s[i:] if r<.6 else s[:i]+s[i+1]+s[i]+s[i+2:] if r<.9 else s[:i]+random.choice('abcdeilmnorst')+s[i+1:]
def genere(s): return re.sub(r'(stanc|content|arrabbiat|preoccupat|stressat|annoiat|agitat|esaust|distrutt|sol|malat|furios|nervos)(o|a)\b',lambda m:m.group(1)+random.choice('oa'),s)
def aumenta(base,n):
    o=[]
    for _ in range(n):
        s=genere(random.choice(base))
        if len(s.split())>1: s=random.choice(PRE)+s+random.choice(POST)
        for _ in range(random.choice([0,0,0,1,1,2])): s=refuso(s)
        o.append(s)
    return o
tr,te=[],[]
for i,k in enumerate(K):
    f=[x for x in F[k].split('|') if liscia(x) not in ESCLUDI]; random.shuffle(f); n=max(3,min(9,len(f)//7)); te+= [(x,i) for x in f[:n]]; tr.append(f)
def allena(insiemi,ep=26):
    X=[];Y=[]
    for i,f in enumerate(insiemi):
        a=f+aumenta(f,520 if K[i]!='altro' else 900); X+=a; Y+=[i]*len(a)
    M=denso(X); Y=np.array(Y); W1=np.random.randn(D,H).astype(np.float32)*.05; b1=np.zeros(H,np.float32); W2=np.random.randn(H,len(K)).astype(np.float32)*.1; b2=np.zeros(len(K),np.float32); P=[W1,b1,W2,b2]; m=[np.zeros_like(p) for p in P]; v=[np.zeros_like(p) for p in P]; t=0
    for e in range(ep):
        o=np.random.permutation(len(Y))
        for s in range(0,len(o),128):
            j=o[s:s+128]; x=M[j]*(np.random.rand(len(j),D)>.15); z=np.tanh(x@W1+b1); l=z@W2+b2; q=np.exp(l-l.max(1,keepdims=True)); q/=q.sum(1,keepdims=True); g=q; g[np.arange(len(j)),Y[j]]-=1; g/=len(j); gz=(g@W2.T)*(1-z*z); G=[x.T@gz+1e-5*W1,gz.sum(0),z.T@g+1e-5*W2,g.sum(0)]; t+=1
            for p,gg,a,bb in zip(P,G,m,v): a*=.9; a+=.1*gg; bb*=.999; bb+=.001*gg*gg; p-=.004*(a/(1-.9**t))/(np.sqrt(bb/(1-.999**t))+1e-8)
    return P
def prevedi(P,ts): z=np.tanh(denso(ts)@P[0]+P[1]); l=z@P[2]+P[3]; q=np.exp(l-l.max(1,keepdims=True)); return q/q.sum(1,keepdims=True),z
tf=[[x for x in f if x not in {a for a,j in te if j==i}] for i,f in enumerate(tr)]
P=allena(tf); q,_=prevedi(P,[a for a,_ in te]); y=np.array([j for _,j in te]); print('frasi mai viste: giuste',round((q.argmax(1)==y).mean(),3),'su',len(y),'| quando e sicuro (>.6):',round((q.argmax(1)==y)[q.max(1)>.6].mean(),3),'copre',round((q.max(1)>.6).mean(),2))
P=allena(tr); extra=["sn stanchissima","nn ce la faccio","ho un sonno bestiale","mi sento un po sola stasera","che nervi il cliente","domani ho un esame ho paura","raga ce l ho fatta","ke si mangia","ti vojo bene","fammi una giravolta","come mi conosci","sono incazzata con mia sorella","mi fa male il ginocchio","non mi viene in mente niente da disegnare","il cane abbaia","ho perso il portafoglio","chi t ha creato"]
q,_=prevedi(P,extra); [print(f'{e:45}{K[q[i].argmax()]:14}{q[i].max():.2f}') for i,e in enumerate(extra)]
def pk(a): s=float(np.abs(a).max())/127; return [round(s,8),base64.b64encode(np.round(a/s).astype(np.int8).tobytes()).decode()]
json.dump({'k':K,'d':D,'h':H,'w1':pk(P[0]),'b1':pk(P[1]),'w2':pk(P[2]),'b2':pk(P[3])},open(os.environ.get('OUT','rete.json'),'w'),separators=(',',':'))
json.dump({e:[K[q[i].argmax()],round(float(q[i].max()),3)] for i,e in enumerate(extra)},open('atteso.json','w'),ensure_ascii=False)
print(os.path.getsize(os.environ.get('OUT','rete.json'))//1024,'KB')
