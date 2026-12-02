import os,json,socket,http.client as hc
from urllib.parse import urlsplit
# 36-bit ghost layout: square p=r*4+f//2 sits at bit q=p+(r+1)//2; neighbours are +-4,+-5
Q=[p+(p//4+1)//2 for p in range(32)]
BD=sum(1<<q for q in Q)
ROW=[sum(1<<Q[r*4+c] for c in range(4)) for r in range(8)]
AL=(4,5,-4,-5)
def sh(x,d):return(x<<d if d>0 else x>>-d)&BD
def J(s,kg,m,o,k,ds,cr,R,c):
 f=0;E=BD&~(m|o)
 for d in ds:
  if d>0:a=s<<d;b=a<<d
  else:a=s>>-d;b=a>>-d
  if a&o and b&E:
   f=1;m2=m^s^b;o2=o^a;k2=k&~a
   if kg:J(b,1,m2,o2,k2^s^b,ds,cr,R,1)
   elif b&cr:R.append((m2,o2,k2|b))
   else:J(b,0,m2,o2,k2,ds,cr,R,1)
 if c and not f:R.append((m,o,k))
def caps(m,o,k,u):
 e=BD&~(m|o);mk=m&k
 if u:j=((e>>4&o)>>4|(e>>5&o)>>5)&m|((e<<4&o)<<4|(e<<5&o)<<5)&mk;fw=(4,5);cr=ROW[7]
 else:j=((e>>4&o)>>4|(e>>5&o)>>5)&mk|((e<<4&o)<<4|(e<<5&o)<<5)&m;fw=(-4,-5);cr=ROW[0]
 R=[]
 while j:s=j&-j;j^=s;J(s,s&k,m,o,k,AL if s&k else fw,cr,R,0)
 return R
def quiet(m,o,k,u):
 e=BD&~(m|o);mk=m&k;R=[];A=R.append
 Up,Dn,cr=(m,mk,ROW[7])if u else(mk,m,ROW[0])
 for d in(4,5):
  t=Up<<d&e
  while t:b=t&-t;t^=b;s=b>>d;A((m^s^b,o,k^s^b)if s&k else(m^s^b,o,k|b&cr))
  t=Dn>>d&e
  while t:b=t&-t;t^=b;s=b<<d;A((m^s^b,o,k^s^b)if s&k else(m^s^b,o,k|b&cr))
 return R
def gen(m,o,k,u):
 R=caps(m,o,k,u)
 return(R,1)if R else(quiet(m,o,k,u),0)
def mir(x):return int(bin(x|1<<36)[3:][::-1],2)
def P(*a):return sum(1<<Q[i]for i in a)
# piece-square tables from the mover's side (p=0 its back rank), non-negative; VM,VK carry the material
WM=[0,8,8,3]+[0]*4+[3]*4+[6,6,10,10]+[10,14,14,10]+[15]*4+[21]*4+[0]*4
WM[13]+=4;WM[14]+=4;WM[17]+=4;WM[18]+=4
WK=[0]*32
for p in range(32):r=p//4;f=p%4*2+r%2;WK[p]=5+5*(2<=r<=5 and 2<=f<=5)-5*(r in(0,7)or f in(0,7))
VM=100;VK=135;MB=2;TR=40;MU=2
def sl(W,n):return[(j,sum(1<<Q[p]for p in range(32)if W[p]>>j&1),sum(1<<Q[31-p]for p in range(32)if W[p]>>j&1))for j in range(n)]
def setup():
 global PU,PD,KU,KD
 PU=sl(WM,7);PD=[(j,b,a)for j,a,b in PU];KU=sl(WK,6);KD=[(j,b,a)for j,a,b in KU]
setup()
XY=[(p//4,p%4*2+p//4%2)for p in range(32)]
DI={1<<Q[a]|1<<Q[b]:max(abs(XY[a][0]-XY[b][0]),abs(XY[a][1]-XY[b][1]))for a in range(32)for b in range(32)if a!=b}
def bits(x):
 while x:b=x&-x;x^=b;yield b
def ev(m,o,k,u):
 mm=m&~k;om=o&~k;mk=m&k;ok=o&k;e=BD&~(m|o)
 nm=mm.bit_count();no=om.bit_count();km=mk.bit_count();ko=ok.bit_count()
 mat=VM*(nm-no)+VK*(km-ko);n=nm+no+km+ko
 s=mat+mat*(24-n)//TR
 for j,a,b in(PU if u else PD):s+=((mm&a).bit_count()-(om&b).bit_count())<<j
 if km|ko:
  for j,a,b in(KU if u else KD):s+=((mk&a).bit_count()-(ok&b).bit_count())<<j
 if u:s+=MB*(((m<<4|m<<5|mk>>4|mk>>5)&e).bit_count()-((o>>4|o>>5|ok<<4|ok<<5)&e).bit_count())
 else:s+=MB*(((m>>4|m>>5|mk<<4|mk<<5)&e).bit_count()-((o<<4|o<<5|ok>>4|ok>>5)&e).bit_count())
 if n<9 and mat:
  # mop-up: the side ahead brings its kings next to the other side's pieces
  A,Bm=(mk,o)if mat>0 else(ok,m)
  s-=MU*sum(DI[x|y]for x in bits(A)for y in bits(Bm))*(1 if mat>0 else-1)
 return s
M=10**6;T={};H={};N=0;L=0
class X(Exception):pass
def S(m,o,k,u,d,a,b,c,p):
 global N
 if c>=40:return 0
 N+=1
 if N>L:raise X
 R=caps(m,o,k,u);cp=1
 if not R:
  if d<=0:return ev(m,o,k,u)
  R=quiet(m,o,k,u);cp=0
  if not R:return p-M
 if len(R)==1:d+=1
 key=(m,o,k,u,c>20 and c);e=T.get(key);bi=0
 if e:
  ed,fl,sc,bi=e
  if ed>=d and(fl==0 or fl>0 and sc>=b or fl<0 and sc<=a):return sc
 if len(R)>1:R.sort(key=lambda x:(x[0]!=bi,-H.get(x[0]^m,0)))
 a0=a;best=-M;bj=0;nc=0 if cp else c+1
 for i,(m2,o2,k2)in enumerate(R):
  if i:
   v=-S(o2,m2,k2,not u,d-2,-a-1,-a,nc,p+1)if i>2 and d>2 and not cp else a+1
   if v>a:v=-S(o2,m2,k2,not u,d-1,-a-1,-a,nc,p+1)
   if a<v<b:v=-S(o2,m2,k2,not u,d-1,-b,-v,nc,p+1)
  else:v=-S(o2,m2,k2,not u,d-1,-b,-a,nc,p+1)
  if v>best:
   best=v;bj=m2
   if v>a:
    a=v
    if a>=b:
     if not cp:H[m2^m]=H.get(m2^m,0)+d*d
     break
 T[key]=(d,0 if a0<best<b else(1 if best>=b else-1),best,bj)
 return best
def think(m,o,k,u,c,ch,lim):
 global N,L
 N=0;L=lim;bm=0
 if len(ch)<2:return 0
 if len(T)>4e5:T.clear()
 H.clear()
 try:
  for d in range(1,60):
   a=-M;cur=bm
   for i in [bm]+[i for i in range(len(ch))if i!=bm]:
    m2,o2,k2,cp=ch[i];nc=0 if cp else c+1
    if a>-M:
     v=-S(o2,m2,k2,not u,d-1,-a-1,-a,nc,1)
     if v>a:v=-S(o2,m2,k2,not u,d-1,-M,-v,nc,1)
    else:v=-S(o2,m2,k2,not u,d-1,-M,M,nc,1)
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
C=None
def post(p,b):
 global C
 for t in(0,1):
  try:
   if not C:z=urlsplit(os.environ['MAKEFUN_ENV_URL']);C=hc.HTTPConnection(socket.gethostbyname(z.hostname),z.port or 80)
   C.request('POST',p,json.dumps(b),{'content-type':'application/json'});return json.load(C.getresponse())
  except(OSError,hc.HTTPException):
   C.close();C=None
   if t:raise
if __name__=='__main__':
 sp=0;TOT=2e7;TK=[0]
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
   t0=__import__('time').perf_counter();i=think(m,o,K,u,int(c),ch,lim);sp+=N;t1=__import__('time').perf_counter();TK[0]+=t1-t0
   g=post('/move',{'game':g['game'],'move':lm[i]})
  print(g['game'],g['outcome'],g['reason'],sp,TK,g.get('clock_left_ms'),file=__import__('sys').stderr)
