"""evrun.py 초 설정… : 설정마다 에뮬 하나. 설정 = 상태,씨앗,패치이름+패치이름. 사건 확률만 올려 실제 장면을 띄우고 새 문장 화면을 모음(work/im/ev.png)"""
import sys,os,time,random,re,json;sys.path.insert(0,'tools')
from concurrent.futures import ThreadPoolExecutor as T
from emu import Emu;import glog;from upd import upd
from PIL import Image,ImageDraw
N='00000000'
def li(a,r,v): return ('%x'%a,(0x24000000|r<<16|v).to_bytes(4,'little').hex())   # addiu r,zero,v
PT=dict(
 mohan=[li(0x80029940,16,1),li(0x80029794,4,5),li(0x80029798,4,5)],
 ikki=[li(0x80029940,16,0),li(0x80029680,4,5)],
 honno=[('%x'%a,N) for a in (0x80028270,0x80028298,0x800282b0,0x80028378,0x80028390)]+[('800297a8',N)],
 dipl=[('80029958',N),('800293a4',N)],
 now=[('8001dde8',(0x0c000000|(0x80029920&0xfffffff)>>2).to_bytes(4,'little').hex())],
 ikkih=[('80026a84',N),('80026ad4',N)],
 iklose=[('80026858','2c000010')],
 h2=[('80028254',N)],
 hon2=[('%x'%a,N) for a in (0x80028254,0x80028270,0x800282b0,0x80028378,0x80028390)],
 win=[('80028998',N)],
 home=[],
 lose=[li(0x80027ef8,2,1)],
)
sec=float(sys.argv[1]);CF=[c.split(',') for c in sys.argv[2:]]
nm=sorted({p for l in open('work/tr/names.txt',encoding='utf8') for p in re.findall('[가-힣]{2,}',l)},key=len,reverse=True);NR=re.compile('|'.join(nm))
norm=lambda t:re.sub(r'\d+','#',NR.sub('N',t)).strip()
A=os.path.abspath
KEY=re.compile(os.environ.get('KEY','모반|혼노지|아케치|히데요시|잇키|설득|정규군'))
def go(ic):
    i,(st,sd,ps)=ic;e=Emu(47310+i);R=random.Random(int(sd))
    def ld():
        e(cmd='load',path=A('work/s/%s.st'%st));upd(e);glog.put(e);e.run(R.randint(1,60))
        for p in ps.split('+'):
            if p:
                for a,h in PT[p]: e(cmd='write',addr=a,hex=h)
    def home():
        ow=e.read(0x800777e8,50);h=e.read(0x80077784,100);v=int.from_bytes(e.read(0x80078001,1));nb={1:0x18,2:0x11,3:0xd}[v]
        q=bytearray(h)
        for k in range(50):
            if ow[k]==nb and (h[2*k] or h[2*k+1]): q[60:62]=h[2*k:2*k+2];q[2*k:2*k+2]=bytes(2) if k!=30 else q[2*k:2*k+2]
        e(cmd='write',addr='80077784',hex=bytes(q).hex());e(cmd='write',addr='%x'%(0x800777e8+30),hex='%02x'%nb)
    if 'home' in ps: PT['home']=[]
    ld();S=set()
    if 'home' in ps: home()
    out=[];lines=[];t0=time.time();n=0;sv=0;last=''
    while time.time()-t0<sec:
        L=glog.get(e);t=' '.join(l[2] for l in L)
        if t:
            if 'now' in ps and 'honno' not in ps and '의 차례' in t: ld();continue
            last=t;new=[l[2] for l in L if re.search('[가-힣]',l[2]) and norm(l[2]) not in S]
            ov=[l for l in L if l[3]>290 and len(l[2])>6 or '【' in l[2]]
            if new or ov:
                S.update(norm(x) for x in new);f=A('work/s/_e%d.png'%i);e.shot(f);out.append((n,bool(KEY.search(t)),Image.open(f).convert('RGB').resize((350,240))));lines.append('%d-%d %s%s'%(i,n,'!!넘침 ' if ov else '',' / '.join(l[2] for l in L)[:200]))
            if KEY.search(t) and sv<3: e(cmd='save',path=A('work/s/ev%d_%d.st'%(i,sv)));sv+=1
        if '습니까' in t or '니까' in t or '정해' in t or '십시오' in t and '명령을' not in t:
            if '마치' in t: e.tap('left',4,8)
            elif R.random()<.3: e.tap(R.choice(['left','right']),4,12)
            e.tap('a',4,60)
        elif t and '명령을' not in t: e.tap('a',4,40)
        else: e.tap('b' if R.random()<float(os.environ.get('PB','.8')) else 'a',4,30)
        n+=1
    e(cmd='save',path=A('work/s/evz%d.st'%i));return i,n,out,lines
with T(6) as x: Q=list(x.map(go,enumerate(CF)))
with open('work/ev.txt','w',encoding='utf8') as f:
    for i,n,o,l in Q: print(i,n,len(o));f.write('\n'.join(l)+'\n')
L=[(i,n,im) for i,_,o,_ in Q for n,k,im in o if k or os.environ.get('ALL')]
print('사건 화면',len(L));C=6
if L:
    M=Image.new('RGB',(C*352,-(-len(L)//C)*242));D=ImageDraw.Draw(M)
    for k,(i,n,im) in enumerate(L): M.paste(im,(k%C*352,k//C*242));D.text((k%C*352+2,k//C*242),'%d-%d'%(i,n),fill=(255,255,0))
    M.save('work/im/ev.png')
