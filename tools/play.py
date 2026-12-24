"""play.py 상태 씨앗 초 [시작 버튼…] : 에뮬 6개에서 씨앗 6개로 무작위 플레이(글자 전수 기록). 새 문장이 나온 화면만 work/im/k.png,
문장은 work/seen.json, 이상(창 밖·글꼴에 없는 글자)은 화면에 빨간 표시. 환경변수 W 로 버튼 비율 변경"""
import sys,os,time,random,json,re;sys.path.insert(0,'tools')
from concurrent.futures import ThreadPoolExecutor as TP
import threading,glog
from emu import Emu
from upd import upd
from PIL import Image,ImageDraw
st,sd,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);pre=sys.argv[4:]
SEEN=json.load(open('work/seen.json',encoding='utf8')) if os.path.exists('work/seen.json') else {}
nm=sorted({p for l in open('work/tr/names.txt',encoding='utf8') for p in re.findall('[가-힣]{2,}',l)},key=len,reverse=True);NR=re.compile('|'.join(nm))
LG=open('work/seen.log','a',encoding='utf8');lock=threading.Lock();OUT=[];BAD=[]
W=dict(a=50,down=9,right=14,left=9,up=8,b=int(os.environ.get('B','7')),start=1)
W.update(json.loads(os.environ.get('W','{}')))
def norm(t): return re.sub(r'\d+','#',NR.sub('N',t)).strip()
def go(i):
    p=47310+i;e=Emu(p);R=random.Random(sd*100+i);ap=lambda s:os.path.abspath('work/s/%s.st'%s);n=0
    e(cmd='load',path=ap(st%i if '%' in st else st));upd(e);glog.put(e);T=time.time();B=list(W);g=ap('_k%d'%p)[:-3]+'.png';q=list(pre)
    for ad,hx in [x.split(':') for x in os.environ.get('PATCH','').split()]: e(cmd='write',addr=ad,hex=hx)
    while time.time()-T<sec:
        if q: b,_,f=q.pop(0).partition(':');e.tap(b,4,int(f or 60))
        else: b=R.choices(B,[W[x] for x in B])[0];e.tap(b,4,R.choice((40,40,90,160)) if b=='a' else 16)
        n+=1;L=glog.get(e)
        new=[];bad=[]
        for x,y,t,x2 in L:
            k=norm(t)
            if '【' in t or x2>297 and len(t)>6 or x<24 and len(t)>1: bad.append((x,y,t,x2))
            if k and re.search('[가-힣]',k):
                with lock:
                    if k not in SEEN: SEEN[k]=t;new.append(k);LG.write('%d-%d|%d,%d|%s\n'%(i,n,x,y,t));LG.flush()
        if new or bad:
            e.shot(g);im=Image.open(g).convert('RGB').resize((320,240))
            with lock:
                if bad:
                    k=norm(bad[0][2])
                    if k in BAD: 
                        if not new: continue
                    else: BAD.append(k);print('이상',p,n,bad[:3],flush=True)
                d=ImageDraw.Draw(im);d.text((2,0),'%d-%d %s'%(i,n,b),fill=(255,0,0) if bad else (255,255,0));OUT.append((i,n,im))
    e(cmd='save',path=ap(os.environ.get('SV','k')+str(i)));return n
with TP(6) as x: N=list(x.map(go,range(6)))
OUT.sort(key=lambda a:a[:2]);C=6;OUT=OUT[:int(os.environ.get('MAX','66'))];S=Image.new('RGB',(C*322,max(1,-(-len(OUT)//C))*242))
for k,(i,n,im) in enumerate(OUT): S.paste(im,(k%C*322,k//C*242))
S.save('work/im/k.png');json.dump(SEEN,open('work/seen.json','w',encoding='utf8'),ensure_ascii=False,indent=0);print('단계',N,'새 화면',len(OUT),'누적 문장',len(SEEN))
