"""upd.py : upd(e) 상태 저장(이전 빌드 기준)의 메모리에 이전 빌드와 지금 빌드가 다른 곳만 덮어씀. 기준 파일 work/s/base.exe(환경변수 BASE)"""
import sys,os;sys.path.insert(0,'tools')
def upd(e):
    A=open(os.environ.get('BASE','work/s/base.exe'),'rb').read();N=open('work/new/PROGRAM/SLPS_012.10','rb').read();n=0;o=0x800
    if A==N: return 0
    while o<len(N):
        if A[o:o+64]==N[o:o+64]: o+=64;continue
        a=o
        while o<len(N) and A[o:o+64]!=N[o:o+64] and o-a<4096: o+=64
        e(cmd='write',addr='%x'%(0x8000f800+a),hex=N[a:o].hex());n+=1
    return n
