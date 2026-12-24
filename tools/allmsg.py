"""allmsg.py : 모든 번역문을 게임의 메시지 창 함수(0x80023590)로 실제로 띄워 글자·폭·줄 수를 전수 검사. 상태 q0 필요(명령 종료 '가' 직전)"""
import sys,os,re,time,threading;sys.path.insert(0,'tools');SH=(sys.argv[1:]+['0/1'])[0].split('/');sys.argv=['x']
exec(open('tools/build.py',encoding='utf8').read().split('# ---- 문자열 배치')[0])
import glog
from emu import Emu;from upd import upd
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image
def nm(s,k):  # %s 채우기
    S,G_,L=[('宇都宮','広綱','三河'),('斎藤','義龍','土佐中村')][k]
    f=lambda c,h: token(*next(x for x in NM if x[0]==c and x[1]==h))
    o=b'';parts=re.split('(%s%s|%s)',s)
    for p in parts: o+=f(1,S)+f(2,G_) if p=='%s%s' else (f(0,L) if re.search('영지였던|나라',s) or s.startswith('%s의') and p is parts[1] else f(1,S)) if p=='%s' else enc(re.sub(r'%\d*d','900',p).replace('%%','%'))
    return o
W=[(o,T[o],k) for o in sorted(T) if o<0x70000 and '%-' not in T[o] and '¤' not in T[o] for k in range(2 if '%s' in T[o] else 1)]
W=W[int(SH[0])::int(SH[1])];R=[];lock=threading.Lock();it=iter(W)
def go(p):
    e=Emu(p);s=os.path.abspath('work/s/q0.st')
    while 1:
        with lock: x=next(it,None)
        if x is None: return
        o,t,k=x;e(cmd='load',path=s);upd(e);glog.put(e)
        e(cmd='write',addr='801dc000',hex=(nm(t,k)+b'\0').hex());e(cmd='write',addr='8001dde0',hex='1e80043c');e(cmd='write',addr='8001dde4',hex='00c08424')
        e.tap('a',4,40);L=[l for l in glog.get(e) if l[1]>=170]
        bad=[]
        if not L: bad.append('안 나옴')
        else:
            y0=min(l[1] for l in L)
            if len({l[1] for l in L})>2: bad.append('줄 수')
            if max(l[3] for l in L)>288: bad.append('폭 %d'%max(l[3] for l in L))
            if any('【' in l[2] or '%s' in l[2] for l in L): bad.append('글자')
        q=None
        if bad: q='work/s/_a%d.png'%p;e.shot(q);q=Image.open(q).convert('RGB').resize((350,240)).crop((0,170,350,240))
        with lock: R.append((o,k,t,bad,' / '.join(l[2] for l in L),q))
t=time.time()
with TP(6) as x: list(x.map(go,[int(p) for p in os.environ.get('PORTS','47310 47311 47312 47313 47314 47315').split()]))
R.sort(key=lambda r:r[:2]);B_=[r for r in R if r[3]]
open('work/allmsg.txt','w',encoding='utf8').write('\n'.join('%x|%s|%s|%s'%(r[0],r[2],','.join(r[3]),r[4]) for r in R))
print('검사',len(R),'이상',len(B_),'%.0f초'%(time.time()-t))
for r in B_: print('%x %s %s'%(r[0],r[3],r[2]),'→',r[4])
if B_:
    C=5;M=Image.new('RGB',(C*352,-(-min(len(B_),150)//C)*72))
    for i,r in enumerate(B_[:150]): M.paste(r[5],(i%C*352,i//C*72))
    M.save('work/im/a.png')
