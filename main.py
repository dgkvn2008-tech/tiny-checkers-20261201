import os,json,urllib.request as U
# 36-bit ghost layout: square p=r*4+f//2 sits at bit q=p+(r+1)//2; neighbours are +-4,+-5
Q=[p+(p//4+1)//2 for p in range(32)]
BD=sum(1<<q for q in Q)
ROW=[sum(1<<Q[r*4+c] for c in range(4)) for r in range(8)]
AL=(4,5,-4,-5)
def sh(x,d):return(x<<d if d>0 else x>>-d)&BD
def J(s,kg,m,o,k,ds,cr,R,c):
 f=0
 for d in ds:
  a=sh(s,d)
  if a&o:
   b=sh(a,d)
   if b and not b&(m|o):
    f=1;m2=m^s^b;o2=o^a;k2=k&~a
    if kg:J(b,1,m2,o2,k2^s^b,ds,cr,R,1)
    elif b&cr:R.append((m2,o2,k2|b))
    else:J(b,0,m2,o2,k2,ds,cr,R,1)
 if c and not f:R.append((m,o,k))
def gen(m,o,k,u):
 fw=(4,5)if u else(-4,-5);cr=ROW[7]if u else ROW[0];e=BD&~(m|o);R=[];j=0
 for d in AL:j|=sh(sh(e,-d)&o,-d)&(m if d in fw else m&k)
 while j:
  s=j&-j;j^=s;J(s,s&k,m,o,k,AL if s&k else fw,cr,R,0)
 if R:return R,1
 for d in AL:
  t=sh(m if d in fw else m&k,d)&e
  while t:
   b=t&-t;t^=b;s=sh(b,-d)
   R.append((m^s^b,o,k^s^b)if s&k else(m^s^b,o,k|b&cr))
 return R,0
# eval terms: (mask for the side moving up, weight); down side uses mirrored mask
def mir(x):return int(bin(x|1<<36)[3:][::-1],2)
TM=[(ROW[r],w)for r,w in((2,3),(3,6),(4,10),(5,15),(6,21))]+[(1<<Q[1]|1<<Q[2],8),(sum(1<<Q[i] for i in(13,14,17,18)),4)]
TM=[(a,mir(a),w)for a,w in TM]
KC=sum(1<<Q[i] for i in(9,10,13,14,17,18,21,22));KE=sum(1<<Q[i] for i in(0,3,28,31))
def ev(m,o,k,u):
 mm=m&~k;om=o&~k;mk=m&k;ok=o&k
 nm=mm.bit_count();no=om.bit_count();km=mk.bit_count();ko=ok.bit_count()
 mat=100*(nm-no)+135*(km-ko)
 s=mat+mat*(24-nm-no-km-ko)//48
 for a,b,w in TM:s+=w*((mm&(a if u else b)).bit_count()-(om&(b if u else a)).bit_count())
 s+=6*((mk&KC).bit_count()-(ok&KC).bit_count())-6*((mk&KE).bit_count()-(ok&KE).bit_count())
 return s
M=10**6;T={};N=0;L=0
class X(Exception):pass
def S(m,o,k,u,d,a,b,c,p):
 global N
 if c>=40:return 0
 N+=1
 if N>L:raise X
 R,cp=gen(m,o,k,u)
 if not R:return p-M
 if d<=0 and not cp:return ev(m,o,k,u)
 if len(R)==1 and p:d+=1
 key=(m,o,k,u,c>20 and c);e=T.get(key);bi=0
 if e:
  ed,fl,sc,bi=e
  if ed>=d and(fl==0 or fl>0 and sc>=b or fl<0 and sc<=a):return sc
  R.sort(key=lambda x:x!=bi)
 a0=a;best=-M;bj=0
 for i,(m2,o2,k2)in enumerate(R):
  v=-S(o2,m2,k2,not u,d-1,-b,-a,0 if cp else c+1,p+1)
  if v>best:
   best=v;bj=R[i]
   if v>a:
    a=v
    if a>=b:break
 T[key]=(d,0 if a0<best<b else(1 if best>=b else-1),best,bj)
 return best
def think(m,o,k,u,c,ch,lim):
 global N,L
 N=0;L=lim;bm=0
 if len(ch)<2:return 0
 if len(T)>5e5:T.clear()
 try:
  for d in range(1,60):
   a=-M;cur=bm;bv=-M
   for i in [bm]+[i for i in range(len(ch))if i!=bm]:
    m2,o2,k2,cp=ch[i]
    v=-S(o2,m2,k2,not u,d-1,-M,-a,0 if cp else c+1,1)
    if v>a:a=v;cur=i
   bm=cur
   if a>M-999:break
 except X:
  if a>-M:bm=cur
 return bm
def sq(t):f=ord(t[0])-97;r=int(t[1])-1;return 1<<Q[r*4+f//2]
def apply(m,o,k,u,mv):
 P=[sq(mv[i:i+2])for i in range(0,len(mv),2)];s=P[0];b=P[-1];cp=0
 for x,y in zip(P,P[1:]):
  if abs(Q.index(x.bit_length()-1)//4-Q.index(y.bit_length()-1)//4)==2:
   mid=1<<((x.bit_length()+y.bit_length()-2)//2);o&=~mid;k&=~mid;cp=1
 m=m^s^b
 k=k^s^b if s&k else k|b&ROW[7 if u else 0]
 return m,o,k,cp
def post(p,b):return json.load(U.urlopen(U.Request(os.environ['MAKEFUN_ENV_URL']+p,json.dumps(b).encode(),{'content-type':'application/json'})))
if __name__=='__main__':
 sp=0;TOT=1.2e7
 while 1:
  g=post('/game',{})
  if g['status']=='done':break
  T.clear()
  while g['status']=='your_move':
   ps,sd,c=g['position'].split();B=W=K=0
   for i,ch in enumerate(ps):
    q=1<<Q[i]
    if ch in'bB':B|=q
    if ch in'wW':W|=q
    if ch in'BW':K|=q
   u=sd=='b';m,o=(B,W)if u else(W,B)
   lm=g['legal_moves'];ch=[apply(m,o,K,u,x)for x in lm]
   lim=max(5000,min(200000,(TOT-sp)/(30*(25-g['game']))))
   i=think(m,o,K,u,int(c),ch,lim);sp+=N
   g=post('/move',{'game':g['game'],'move':lm[i]})
