"""title.py : 타이틀 화면(START.TIM 두 장)의 원본 로고 아래에 작은 한글 자막. 동영상 끝 장면과 같은 자리"""
import sys,os;sys.path.insert(0,'tools')
import numpy as np,tim
from iso0 import Disc,src
from movie import layer,TITLE
D=Disc(src());n=next(k for k,_,_ in D.walk() if k.endswith('START.TIM'));f=open(src(),'rb')
l,z=next((l,z) for k,l,z in D.walk() if k==n);f.seek(l*2352);b=f.read(-(-z//2048)*2352);d=bytearray(b''.join(b[i*2352+24:i*2352+2072] for i in range(-(-z//2048)))[:z])
m=layer([TITLE])[0][...,0]
for o,t in tim.find(bytes(d)):
    c=np.frombuffer(bytes(d),'<u2',256,t['clut']['off']);v=(c&31)+(c>>5&31)+(c>>10&31);w=int(v.argmax());i=t['img'];a=np.frombuffer(bytes(d),np.uint8,320*240,i['off']).reshape(240,320).copy()
    bg=a[m];assert (v[bg]<6).all(),v[bg].max();a[m]=w;d[i['off']:i['off']+76800]=a.tobytes();print(hex(o),'흰색',w,hex(c[w]))
os.makedirs('work/new/CG',exist_ok=True);open('work/new/CG/START.TIM','wb').write(d)
