"""seed8.py : 시나리오별로 8인 플레이 시작 상태 z0~z5(사투리 켬)를 무작위 다이묘로 만듦"""
import sys,os,random;sys.path.insert(0,'tools')
from concurrent.futures import ThreadPoolExecutor as T
from emu import Emu;import glog;from upd import upd
from PIL import Image
sd=int(sys.argv[1])
def go(i):
    e=Emu(47310+i);R=random.Random(sd*10+i);p=lambda s:os.path.abspath('work/s/'+s)
    e(cmd='load',path=p('t0.st'));upd(e);glog.put(e);sc=[1,2,3,4,0,1][i];H=[]
    e.tap('a',4,60)
    for _ in range(sc): e.tap('down',4,20)
    e.tap('a',4,120);e.tap('a',4,60);e.tap('left',4,20);e.tap('a',4,60);glog.get(e)
    for _ in range(2 if sc==4 else 4): e.tap('up',4,15)
    e.tap('a',4,60)
    for n in range(110):
        t=' '.join(l[2] for l in glog.get(e))
        if t and (not H or H[-1]!=t): H.append(t[:70])
        if '명령을 내려' in t or '차례' in t: break
        if '맡으시' in (t or H[-1]):
            (lambda f1,f2:(e(cmd='tap',btn=R.choice(['up','down']),frames=f1,run=f1+2),e(cmd='tap',btn=R.choice(['left','left','right']),frames=f2,run=f2+2)))(R.randint(2,25),R.randint(2,60))
        e.tap('a',4,40)
    e(cmd='save',path=p('z%d.st'%i));e.shot(p('z%d.png'%i));return n,[h for h in H if '이지요' in h],H[-2:]
with T(6) as x: R=list(x.map(go,range(6)))
for r in R: print(r)
M=Image.new('RGB',(3*352,2*242))
for i in range(6): M.paste(Image.open('work/s/z%d.png'%i).convert('RGB').resize((350,240)),(i%3*352,i//3*242))
M.save('work/im/z.png')
