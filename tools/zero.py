"""zero.py 포트 이름 초 [이어할상태] : 플레이어 0명(컴퓨터끼리)으로 치트 없이 엔딩까지 진행. 글은 work/zero_이름.log, 새 문장 화면은 work/im/z_이름_*.png.
글 기록기(glog)만 메모리에 심고 게임 값은 건드리지 않음"""
import sys,os,re,time,json;sys.path.insert(0,'tools')
from emu import Emu;import glog;from upd import upd
p,nm,sec=int(sys.argv[1]),sys.argv[2],float(sys.argv[3]);A=lambda s:os.path.abspath('work/s/%s.st'%s)
e=Emu(p);st=sys.argv[4] if len(sys.argv)>4 else 't0';e(cmd='load',path=A(st));upd(e);glog.put(e)
F=open('work/zero_%s.log'%nm,'a',encoding='utf8');T=time.time();fr=0;SC=int(os.environ.get('SC','0'));S=set();last=t='';n=0;own=None;sv=time.time()
def tap(b,w=30):
    global fr;e.tap(b,8,w);fr+=w
while time.time()-T<sec:
    L=glog.get(e);t=' / '.join(l[2] for l in L if re.search('[가-힣]',l[2]))
    if t and t!=last:
        last=t;bad=max(l[3] for l in L)>297 or any('【' in l[2] for l in L)
        F.write('%d %d %s%s\n'%(time.time()-T,fr,t[:200],' !!' if bad else ''));F.flush();k=re.sub(r'\d+','#',t)
        if (k not in S and len(S)<60) or bad or '천하' in t or '수고' in t: e.shot('work/im/z_%s_%05d.png'%(nm,n))
        S.add(k)
    if st=='t0' and '몇 명이' in t: tap('a',60)
    elif '시나리오를 골라' in t:
        for _ in range(SC): tap('down',24)
        tap('a',60)
    elif '컴퓨터끼리' in t: tap('left',10);e.shot('work/im/z_%s_see.png'%nm);tap('a',60)
    elif '사투리' in t: tap('left',10);tap('a',60)
    else: tap('a',60 if fr<8000 else 120)
    n+=1
    if n%25==0:
        w=e.read(0x800777e8,50)
        if w!=own: own=w;F.write('  세력 %d %s\n'%(len({x for x in w if x<50}),w.hex()));F.flush()
    if time.time()-sv>120: e(cmd='save',path=A('zr_'+nm));sv=time.time()
    if '수고하셨' in t: F.write('끝\n');break
e(cmd='save',path=A('zr_'+nm));print('프레임',fr,'단계',n,last[:80])
