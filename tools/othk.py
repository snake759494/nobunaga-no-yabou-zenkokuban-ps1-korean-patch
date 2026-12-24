"""othk.py : CG/OTHER.TIM 의 글자 단추·표찰을 한글로 다시 그림 → work/new/CG/OTHER.TIM, 확인용 work/im/othk.png"""
import sys,os;sys.path.insert(0,'tools')
import tim,numpy as np
from collections import Counter
from PIL import Image
from kimg import fit,bits,G as GF,FIT,near
d=bytearray(open('work/ex/CG/OTHER.TIM','rb').read());src=bytes(d);L=tim.find(src)
rgb=lambda k:tim.to_rgb(src,L[k][1])[...,:3].astype(int)
lum=lambda a:(a*[.3,.59,.11]).sum(-1)
PA={102:'정보',104:'배신',106:'대기',108:'퇴각',110:'위임',139:'군사',141:'전쟁',143:'이동',145:'병사/고용',147:'닌자/고용',149:'민란',151:'병란',153:'제방',155:'암살',157:'방화',159:'훈련',161:'편성',163:'민정',165:'연공',167:'수송',169:'개발',171:'마을',173:'치수',175:'개간',177:'상인',179:'차입',181:'상환',183:'쌀/판매',185:'쌀/구매',187:'무구',189:'베풂',191:'쌀을/백성',193:'쌀을/병사',195:'금을/백성',197:'금을/병사',199:'외교',201:'동맹',203:'혼인',205:'배신',207:'기타',209:'정보',211:'속령',213:'자국',215:'타국',217:'직할',219:'위임',221:'각국',223:'휴양',225:'기능',227:'중단',229:'저장',231:'로드',233:'종료',235:'설정',237:'애니',239:'속도',241:'전쟁',243:'말투',245:'음악',247:'속령',249:'상업',251:'군사',253:'균형',255:'생산',257:'직할'}
ONE={89:'나이',90:'건강',91:'야심',92:'운',93:'매력',94:'지력',259:'병력',260:'병심',261:'무장',262:'훈련',263:'금',264:'군량',265:'민심',266:'민재',267:'마을',268:'치수',269:'석고',270:'빚',271:'결정',278:'금',279:'무기',280:'닌자',281:'군량',282:'병사'}
SM={125:'가',126:'가',127:'부',128:'부',129:'측',130:'측',131:'본',132:'상',133:'군',134:'균',135:'생',136:'직',137:'병'}
W={k:v for k,v in PA.items()};W.update({k+1:v for k,v in PA.items()});W.update(ONE)
GR=[[102,104,106,108,110],[139,163,199,207,225],[141,143,145,147,159,161,165,167,169,177,189,201,203,205,209,211,223,227,235]]
GR.append([k for k in PA if not any(k in g for g in GR)]);GR+=[[k+1 for k in g] for g in GR];GR+=[[k for k in ONE if k<278],[k for k in ONE if k>=278]]
def mask(t,w,h):
    if '/' in t:
        a,b=t.split('/');A,B=[bits(x,GF%'9',10,1) for x in (a,b)];o=np.zeros((max(A.shape[0]+B.shape[0]+1,1),max(A.shape[1],B.shape[1])))
        o[:A.shape[0],(o.shape[1]-A.shape[1])//2:][:,:A.shape[1]]=A;o[-B.shape[0]:,(o.shape[1]-B.shape[1])//2:][:,:B.shape[1]]=B;return o
    return fit(t,w,h)
def shadow(m):
    s=np.zeros_like(m);s[1:]=np.maximum(s[1:],m[:-1]);s[:,1:]=np.maximum(s[:,1:],m[:,:-1]);s[1:,1:]=np.maximum(s[1:,1:],m[:-1,:-1]);return s*(1-m)
def write(k,im):
    p,t=L[k];off=t['img']['off']+(p if t['img']['off']<p else 0);co=t['clut']['off']+(p if t['clut']['off']<p else 0)
    P=np.frombuffer(src[co:co+512],'<u2').astype(int);C=np.stack([(P&31)<<3,(P>>5&31)<<3,(P>>10&31)<<3],-1)
    used=np.unique(np.frombuffer(src,np.uint8,im.shape[0]*im.shape[1],off))
    ok=[i for i in range(256) if P[i]!=0 or i in used];d[off:off+im.size//3]=near(im,C,ok).tobytes()
def draw(k,bg,Tc,Sc,t,mw,mh):
    h,w=bg.shape[:2];m=mask(t,mw,mh);y=(h-m.shape[0])//2;x=max(1,(w-m.shape[1])//2)
    M=np.zeros((h,w));M[y:y+m.shape[0],x:x+m.shape[1]]=m;s=shadow(M);s[-1]=0;s[:,-1]=0
    o=np.where(M[...,None]>0,Tc,np.where(s[...,None]>0,Sc,bg));write(k,o);OUT.append((k,o))
OUT=[]
for g in GR:
    A=np.stack([rgb(k) for k in g]);U=lum(A);h,w=A.shape[1:3]
    inner=U[:,2:-2,2:-2];hi=np.percentile(inner,97);base=np.median(U[:,1:3,2:-2]);th=base+(hi-base)*.42;sh_=base*.6
    bg=np.zeros((h,w,3),float);Tc=np.zeros((h,w,3));Tk=np.zeros((h,w),bool);Bk=np.zeros((h,w),bool)
    ed=np.zeros((h,w),bool);ed[0]=ed[-1]=ed[:,0]=ed[:,-1]=True
    for y in range(h):
        for x in range(w):
            v=A[:,y,x];l=U[:,y,x]
            if ed[y,x]: bg[y,x]=Counter(map(tuple,v)).most_common(1)[0][0];Bk[y,x]=1;continue
            b=v[(l<th)&(l>sh_)];q=v[l>=th]
            if len(b): bg[y,x]=Counter(map(tuple,b)).most_common(1)[0][0];Bk[y,x]=1
            if len(q): Tc[y,x]=np.median(q,0);Tk[y,x]=1
    ks=np.argwhere(Bk&~ed)
    for y,x in np.argwhere(~Bk): q=ks[np.abs(ks-[y,x]).sum(1).argsort()[:4]];bg[y,x]=bg[tuple(q[(x*7+y*3)%4])]
    Y,X=np.mgrid[:h,:w];M=np.stack([X[Tk],Y[Tk],np.ones(Tk.sum())],1)
    F=np.stack([np.c_[X.ravel(),Y.ravel(),np.ones(h*w)]@np.linalg.lstsq(M,Tc[Tk][:,c],rcond=None)[0] for c in range(3)],-1).reshape(h,w,3).clip(0,248)
    dk=A[U<sh_];Sc=np.median(dk,0) if len(dk) else np.zeros(3)
    print(g[0],'글자',F.mean((0,1)).round(),'그림자',Sc,'모름',(~Bk).sum())
    for k in g: draw(k,bg,F,Sc,W[k],23,h-2 if h>16 else 13)
for k,t in SM.items():
    a=rgb(k);l=lum(a);h,w=l.shape;inn=l[1:-1,1:-1];hi=np.percentile(inn,96);lo=np.percentile(inn,3)
    med=np.median(np.r_[l[1,1:-1],l[-2,1:-1],l[1:-1,1],l[1:-1,-2]]);txt=l>med+(hi-med)*.5;sd=l<med-(med-lo)*.55
    bad=(txt|sd);bad[0]=bad[-1]=bad[:,0]=bad[:,-1]=False;bg=a.astype(float);ok=~bad;ok[0]=ok[-1]=ok[:,0]=ok[:,-1]=False;ks=np.argwhere(ok)
    for y,x in np.argwhere(bad): q=ks[np.abs(ks-[y,x]).sum(1).argsort()[:4]];bg[y,x]=a[tuple(q[(x*5+y*3)%4])]
    yy,xx=np.where(txt[1:-1,1:-1]);Tc=np.broadcast_to(np.median(a[1:-1,1:-1][txt[1:-1,1:-1]],0),a.shape);Sc=np.median(a[1:-1,1:-1][sd[1:-1,1:-1]],0) if sd[1:-1,1:-1].any() else np.zeros(3)
    print(k,'원본 잉크',xx.min()+1,xx.max()+1,yy.min()+1,yy.max()+1);draw(k,bg,Tc,Sc,t,14,14)
os.makedirs('work/new/CG',exist_ok=True);open('work/new/CG/OTHER.TIM','wb').write(d);assert len(d)==len(src)
OUT.sort(key=lambda x:x[0]);N=tim.find(bytes(d));S=np.full((26*2*9,25*20,3),60,'u1')
for i,(k,_) in enumerate(OUT):
    for j,(b,q) in enumerate(((src,L),(bytes(d),N))):
        r=tim.to_rgb(b,q[k][1])[...,:3];y=i//20*52+j*26;x=i%20*25;S[y:y+r.shape[0],x:x+r.shape[1]]=r
Image.fromarray(S).resize((S.shape[1]*3,S.shape[0]*3),0).save('work/im/othk.png');print(Counter(FIT.values()),len(OUT))
