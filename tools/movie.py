"""movie.py [-p 간격] 이름… : OP·ED 동영상에 작은 한글 자막 → work/mov/<이름>.pkl (disk.py -m 이 기록). -p 는 미리보기 시트만"""
import sys,os,pickle;sys.path.insert(0,'tools')
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_dilation
import movsub2 as M,mdec as MD,mdecimg as MI
from moviek import flist
PAY=M.PAY;G14=('tools/Galmuri14.ttf',15)      # 갈무리체 원래 크기
TITLE=('노부나가의 야망 전국판',159,151)
# (시작, 다 보임, 흐려지기 시작, 끝, [(글, 가운데 x, 가운데 y)])  프레임 번호는 원본 글자가 나타나고 사라지는 때를 잰 값
def b(*t): return [(s,160,216-18*(len(t)-1-k)) for k,s in enumerate(t)]
SUB={'OP':[(200,219,262,279,[('역사 시뮬레이션 게임',160,146)]),(856,868,894,898,b('인간 세상 오십 년','하천의 세월에 견주면')),(898,902,934,938,b('덧없는 꿈과 같으니')),
  (938,942,972,984,b('한 번 태어나','죽지 않을 자 있으랴')),(1016,1024,9999,9999,[TITLE])],
 'ED':[(876,884,918,929,b('총괄 프로듀서  시부사와 코')),(930,938,970,979,b('프로듀서·디렉터  AS')),(983,990,1012,1021,b('기획  에모토 가즈아키')),(1022,1030,1048,1057,b('메인 프로그래머  구와타 다카유키')),
  (1058,1066,1085,1093,b('프로그래머  야마나카 슈이치')),(1094,1100,1128,1134,b('컴퓨터 그래픽')),(1135,1141,1162,1170,b('가메이 료타  오모리 마유코','호소카와 이즈미  마쓰바라 지호')),
  (1171,1178,1196,1205,b('작곡  간노 요코')),(1207,1214,1238,1245,b('사운드 프로그램·작곡  다카이 고')),(1246,1252,1272,1279,b('소프트웨어 매뉴얼 편집  스즈키 히데키')),
  (1282,1288,1310,1319,b('영상 협력  닛코 에도무라 촬영소')),(1677,1693,9999,9999,[('끝',243,214)])]}
def layer(I):
    f=np.zeros((240,320),bool);F=ImageFont.truetype(*G14)
    for t,x,y in I:
        i=Image.new('L',(400,60));d=ImageDraw.Draw(i);d.fontmode='1';d.text((40,20),t,font=F,fill=255);a=np.asarray(i)>0
        ys,xs=np.where(a);m=a[ys.min():ys.max()+1,xs.min():xs.max()+1];h,w=m.shape;assert w<300,(t,w);f[y-h//2:y-h//2+h,x-w//2:x-w//2+w]|=m
    k=5 if I[0][2]>190 and I[0][1]==160 else 3;return f[...,None],binary_dilation(f,np.ones((k,k)))[...,None]
def comp(n,fi,img):
    for a,p,q,z,I in SUB[n]:
        if a<=fi<z:
            al=min(1,(fi-a+1)/(p-a+1),(z-fi)/(z-q) if z<9999 else 1);f,o=layer(I);img=img*(1-o*al);img=img+f*al*245.
    return img
def enc(a):
    n,fi,(secs,h,bs)=a;hd,bl=MD.decode_frame(bs,1800);q=hd['qscale'];img=MI.decode_image(bl,320,240,q).astype(float)
    new=comp(n,fi,img).clip(0,255).astype(np.uint8);org=img.clip(0,255).astype(np.uint8)
    ch=(np.abs(new.astype(int)-org).max(-1)>3).reshape(15,16,20,16).any((1,3));ts={(x*15+y)*6:(y,x) for y,x in zip(*np.where(ch))}
    if not ts: return n,fi,secs,None,0,new
    B=len(secs)*PAY*8-200
    for td,tc in((0,64),(0,36),(1,24)):
        for q2 in range(max(q,1),min(q*3+6,62)):
            o=[M.requant(x,q,q2) for x in bl]
            for i,(y,x) in ts.items(): o[i:i+6]=MI.encode_macroblock(new[y*16:y*16+16,x*16:x*16+16],q2,td,tc)
            if M.bits(o)<=B:
                r=MD.encode_blocks(o,q2,hd.get('version',hd.get('ver',2)))
                if len(r)<=len(secs)*PAY: return n,fi,secs,r,q2-q,new
    return n,fi,secs,None,-1,new
if __name__=='__main__':
    A=sys.argv[1:];sp=0
    if A[0]=='-p': sp=int(A[1]);A=A[2:]
    os.makedirs('work/mov',exist_ok=True)
    for n in A:
        F=flist(n);J=[(n,i,F[i]) for a,_,_,z,_ in SUB[n] for i in range(a,min(z,len(F)))]
        if sp: J=J[::sp]
        with Pool(6) as P: R=P.map(enc,J,2)
        print(n,len(R),'실패',[r[1] for r in R if r[4]<0],'q 증가 최대',max(r[4] for r in R),flush=True)
        if sp:
            S=Image.new('RGB',(5*320,-(-len(R)//5)*240))
            for k,r in enumerate(R): I=Image.fromarray(r[5]);ImageDraw.Draw(I).text((0,0),str(r[1]),(255,255,0));S.paste(I,(k%5*320,k//5*240))
            S.save('work/im/mv_%s.png'%n)
        else: pickle.dump([(r[2],r[3]) for r in R if r[3]],open('work/mov/%s.pkl'%n,'wb'))
