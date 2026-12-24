"""glog.py : 글자 그리기(0x8004d760: x,y,코드)를 에뮬 메모리에 기록(배포본과 무관). put(e) 심기, get(e) → [(x,y,글,끝x)]"""
import sys,struct;sys.path.insert(0,'tools')
from keystone import *
H=0x801dd000;L=0x801d0000;N=8000
def asm(s,a): return bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN).asm('.set noreorder\n.set noat\n'+s,a)[0])
C=asm(f'''lui $t0,0x801d
lw $t1,0($t0)
nop
sltiu $t2,$t1,{N}
beqz $t2,o
addiu $t2,$t1,1
sw $t2,0($t0)
sll $t2,$t1,1
addu $t1,$t1,$t2
sll $t1,$t1,1
addu $t0,$t0,$t1
sh $a0,4($t0)
sh $a1,6($t0)
sh $a2,8($t0)
o: addiu $sp,$sp,-0x130
j 0x8004d768
sw $s1,0x124($sp)''',H);J=asm(f'j {H}\nnop',0x8004d760)
_M=None
def table():
    global _M
    if _M is None:
        D=open('work/new/PROGRAM/SLPS_012.10','rb').read();import re
        s=open('tools/build.py',encoding='utf8').read();_M={}
        import json;_M=json.load(open('work/code.json'));_M={int(k):v for k,v in _M.items()}
    return _M
def put(e):
    e(cmd='write',addr='%x'%L,hex='00000000');e(cmd='write',addr='%x'%H,hex=C.hex());e(cmd='write',addr='8004d760',hex=J.hex())
def get(e):
    n=struct.unpack('<I',e.read(L,4))[0]
    if not n: return []
    assert n<=N,hex(n);b=e.read(L+4,n*6);e(cmd='write',addr='%x'%L,hex='00000000');T=table();R=[]
    for i in range(n):
        x,y,c=struct.unpack_from('<hhH',b,i*6)
        t=T.get(c) if c>255 else chr(c) if 32<=c<127 else '<%02x>'%c
        if t is None: t='【%04x】'%c
        w=16 if c>255 else 8
        if R and R[-1][1]==y and R[-1][3]==x: R[-1][2]+=t;R[-1][3]=x+w
        else: R.append([x,y,t,x+w])
    return R
