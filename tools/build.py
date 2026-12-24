"""build.py [-w] : 번역(work/tr) → work/new/PROGRAM/SLPS_012.10.  -w 폭 검사"""
import sys,re,struct,os;sys.path.insert(0,'tools')
import txt,dz
from collections import Counter
from kofont import glyph,ks2350
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
B=dz.B;src=dz.d;D=bytearray(src)
FONT=0x74614;TAB=0x86b34;NG=2345
NSYL=1950                                     # 한글 글자 수(나머지 글꼴 칸은 코드·자료)
JO=['은','이','을','과','으','ㅣ'];PAIR=['은는','이가','을를','과와','으','이']
O,R=txt.rows()
def tw(s): return sum(1 if ord(c)<0x80 else 2 for c in re.sub(r'¤[CBM].','',s))
def wrap(s,W=30):
    out=[];cur=''
    for wd in s.split(' '):
        t=cur+(' ' if cur else '')+wd
        if tw(t)>W: out.append(cur);cur=wd
        else: cur=t
    return '| '.join(out+[cur])
def load():
    T={}
    for f in ('a','b','c','bio'):
        for l in open('work/tr/%s.txt'%f,encoding='utf8'):
            l=l.rstrip('\n')
            if '|' in l and l[0]!='#':
                k,v=l.split('|',1);T[int(k,16)]=wrap(v) if f=='bio' else v
    ks=sorted(O);cur=None
    for l in open('work/tr/sets.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l.startswith('# '): cur=[k for k in ks if k>=int(l.split()[1],16)];continue
        if l: T[cur.pop(0)]=l
    return T
T=load()
# ---- 이름 토큰: (갈래, 한자, 한글)  갈래 1 성 2 이름 0 나라
NM=[];cl=0
for l in open('work/tr/names.txt',encoding='utf8'):
    if l[0]=='#': cl={'성':1,'이':2}.get(l[2:3],0);continue
    for p in l.strip().split('|'):
        if p: k,v=p.split(' ',1);NM.append((cl,k,v))
G1='大오 中나카 小오 上우에 白시라 高다카 吉요시 松마쓰 塚쓰카 伊이 新니이 宮미야 水미즈 木기 金가네 土쓰치 杉스기 江에 前마에 横요코 西니시 豊도요 内우치 北기타 丸마루 黒구로 倉구라 長나가 石이시 池이케'.split()
G2='原하라 田다 川카와 井이 部베 野노 平히라 村무라 山야마 沼누마 島시마 寺데라 町마치 藤후지 城시로 浦우라 本모토 坂사카 越코시 口구치 崎사키 場바 屋야 岸기시 沢사와 瀬세 淵부치 谷타니 辺베 岡오카'.split()
G3='義요시나리 兼가네쓰구 孝다카유키 隆다카카게 盛모리카쓰 茂시게토모 豊도요히사 正마사유키 忠다다오키 直나오타카 基모토나가 広히로타다 繁시게마사 範노리히데 貴다카토모 謙노리타카 輝데루모토 憲노리마사 英히데나리 誠마사토모 実사네히사 資스케사다 安야스마사 定사다카쓰 邦구니히로 照데루히사 雄다케히사 光미쓰히사 幸유키나가 為다메카즈 泰야스토모 弘히로마사 持모치히데 和가즈마사 尚나오마사 将마사노리 知도모카즈 成나리마사 宣노부카쓰 行유키히로 有아리마사 益마스히데 綾아야히사 惟고레마사 章아키히사 崇다카노부 尊다카마사 博히로유키 廉기요마사 美요시히데'.split()
GEN=[(0x64b98,1,G1),(0x64bd8,1,G2),(0x64c18,2,G3)]
tok={};TK=[]
def token(c,k,v):
    if (c,k,v) not in tok:
        while True:
            i=token.n;token.n+=1
            if 0x40+i%0xc0 not in (0x7f,0xfd,0xfe,0xff): break
        while len(TK)<=i: TK.append(None)
        TK[i]=(c,k,v);tok[c,k,v]=bytes([0xf0+i//0xc0,0x40+i%0xc0])
    return tok[c,k,v]
token.n=0
# ---- 글자 배정(가나다순 코드)
allT=list(T.values())+[v for _,_,v in NM]+[x[1:] for g in (G1,G2,G3) for x in g]+PAIR
GRID='가거고까나너노다더도따라러로마머모바버보빠사서소싸아어오자저조짜차처초카코타토파퍼포하허호'
assert len(GRID)==45,len(GRID)
han=Counter(c for s in allT for c in re.sub(r'\[.\]','',s) if '가'<=c<='힣')
use=set(han)|set(GRID)
JP=' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ';PR=[JP.index(c) for c in ' ㄴㅇㄹㄱㅁㅂㅅㅆㄷㅈㅊㅌㅍㅎㅋㄲㄺㄶㅄ']
def jong(c): return (ord(c)-0xac00)%28
def moeum(c): return (ord(c)-0xac00)//28%21
rest=sorted([c for c in ks2350() if c not in use],key=lambda c:((PR.index(jong(c)) if jong(c) in PR else 99)+(4 if moeum(c) in (3,7,10,15) else 0),c))
use|=set(rest[:NSYL-len(use)]);HS=sorted(use)
TR=list(range(0x40,0x7f))+list(range(0x80,0xfd))
code={c:(0x88+i//len(TR))<<8|TR[i%len(TR)] for i,c in enumerate(HS)}
t0=list(struct.unpack_from('<%dH'%NG,src,TAB));keep=[x for x in t0 if x<0x829b]      # 기호·숫자·로마자
inv={v:k for k,v in code.items()};tab=keep+[code[c] for c in HS];N=len(tab)
assert tab==sorted(tab) and tab[-1]<0xec8e
FREE=FONT+32*N;FEND=FONT+32*NG
for i,c in enumerate(tab):
    if c in inv:
        g=glyph(inv[c]);b=b''.join(sum(1<<(15-x) for x in range(16) if g[r,x]).to_bytes(2,'big') for r in range(15))+b'\0\0'
    else: j=t0.index(c);b=src[FONT+32*j:FONT+32*j+32]
    D[FONT+32*i:FONT+32*i+32]=b
D[FREE:FEND]=bytes(FEND-FREE)
struct.pack_into('<%dH'%NG,D,TAB,*(tab+[0xffff]*(NG-N)))
def wd(a,v,was=None):
    if was is not None: assert struct.unpack_from('<I',src,a-B)[0]==was,hex(a)
    struct.pack_into('<I',D,a-B,v)
wd(0x8004d9d0,0x24060000|(N-1),0x24060929)
bad=Counter()
def enc(s):
    o=bytearray();i=0;s=s.replace('·','・')
    while i<len(s):
        c=s[i]
        if c=='[' and s[i+2:i+3]==']' and s[i+1] in JO: o+=bytes([1,0x30+JO.index(s[i+1])]);i+=3;continue
        i+=1
        if c=='|': o.append(10)
        elif c=='¤': o.append(0x1b)
        elif c in '⟨⟩': o.append(4+'⟨⟩'.index(c))      # 사이를 화면에 쓰지 않음
        elif c=='⏎': o.append(6)      # 성과 이름 사이를 빈칸 대신 줄바꿈
        elif c=='¶': o.append(3)      # 창 오른쪽 끝(x=288)까지 빈칸
        elif c=='§': o.append(2)          # 시작 칸에 맞춘 줄바꿈
        elif c in code: o+=code[c].to_bytes(2,'big')
        elif ' '<=c<='~': o.append(ord(c))
        else:
            v=c.encode('cp932');o+=v
            if int.from_bytes(v,'big') not in keep: bad[c]+=1
    return bytes(o)
# ---- 이름 표
K={}
for c,k,v in NM: K.setdefault(k,[]).append((c,k,v))
def cls_at(o): # 표 위치로 갈래 결정
    for a,b,c in ((0x65200,0x65500,0),(0x66600,0x667c0,1),(0x667c0,0x66900,2),(0x68000,0x6818f,1),(0x6818f,0x68700,2),(0x68700,0x69000,0),(0x6cf00,0x6d500,1),(0x6d500,0x6d900,2)):
        if a<=o<b: return c
cnt=Counter()
for o in sorted(O):
    t=O[o][1]
    if 0x64f00<=o<0x6e000 and t in K and o not in T:
        c=cls_at(o);q=[x for x in K[t] if x[0]==c];assert q,(hex(o),t,c)
        n=len(O[o][0]);D[o:o+n]=token(*q[0]).ljust(n,b'\0');cnt[c]+=1
J=b'\xec\x8c\xec\x8d\xec\x8e'
for o in (0x68144,0x6d0a8,0x6d1ce,0x6d2ed):
    if src[o:o+6]!=J: o=src.index(J,o-8)
    D[o:o+6]=token(1,'長宗我部','조소카베').ljust(6,b'\0');cnt[1]+=1
for a,c,g in GEN:
    assert src[a:a+2*len(g)].decode('cp932')==''.join(x[0] for x in g),hex(a)
    for i,x in enumerate(g): D[a+2*i:a+2*i+2]=token(c,x[0],x[1:])
# 이름 위 반각 가나 독음은 비움
for m in re.finditer(rb'[\xa6-\xdf]{3,}(?=\0)',src[0x6fd00:0x70100]): D[0x6fd00+m.start():0x6fd00+m.end()]=bytes(m.end()-m.start())
# ---- 이름 입력 화면: 음 → 글자 묶음
for i,c in enumerate(GRID):
    e=HS.index(GRID[i+1]) if i+1<len(GRID) else len(HS)
    struct.pack_into('<H',D,0x4eb8+2*i,code[c]);struct.pack_into('<H',D,0x4e5c+2*i,code[HS[e-1]]);struct.pack_into('<H',D,0x4f14+2*i,code[c])
it=iter(GRID);o=0x505c
while src[o]:
    if src[o]>=0x81:
        if src[o:o+2]!=b'\x81\x40': D[o:o+2]=code[next(it)].to_bytes(2,'big')
        o+=2
    else: o+=1
assert next(it,None) is None
# ---- 문자열 배치
item=[];pool=[]
def hi(o): return (o+B+0x8000)>>16
bad_ref=[]
for o in T:
    b=O[o][0];r=[x for x in R.get(o,[]) if not(x[0]=='w' and FONT<=x[1]<TAB+2*NG)];e=enc(T[o]);end=o+len(b)
    fix=any(x[0]=='i' and x[3]!=9 for x in r);assert not fix or o in (0x2b60,0x31a0,0x31a8),('숫자 값을 번역함',hex(o))
    for x in range(o+1,end):
        if not fix and any(y[0]=='i' for y in R.get(x,[])): bad_ref.append((hex(o),hex(x),R[x]))
    if fix or not r or any(x[0]=='i' and not x[2] for x in r):       # 제자리
        z=end
        while src[z]==0: z+=1
        assert len(e)<z-o and len(e)<=(end-o+4&~3)-1,(hex(o),T[o],'제자리 넘침');D[o:end]=bytes(end-o);D[o:o+len(e)]=e;continue
    item.append((o,e,any(x[0]=='i' for x in r),r));pool.append([o,end+4&~3])
    assert not any(src[end:end+4&~3]),hex(o)
if bad_ref: print('문자열 중간 참조',bad_ref)
def merge(p):
    m=[]
    for a,e in sorted(p):
        if m and m[-1][1]==a: m[-1][1]=e
        else: m.append([a,e])
    return m
pool=merge(pool)
for a,e in pool: D[a:e]=bytes(e-a)
# ---- 코드
def asm(s,a):
    ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN);return bytes(ks.asm('.set noreorder\n.set noat\n'+s,a)[0])
def la(r,a): h,l=(a+0x8000)>>16,((a&0xffff)^0x8000)-0x8000;return 'lui %s,0x%x\naddiu %s,%s,%d\n'%(r,h,r,r,l)
P=FREE+3&~3
def put(b,al=4):
    global P
    P=P+al-1&~(al-1);a=P;D[P:P+len(b)]=b;P+=len(b);return a+B
JOS=put(b''.join(enc(p).ljust(4,b'\0') for p in PAIR));DIG=put(bytes([2,1,0,2,0,0,2,1,1,0]))   # 숫자 읽기 받침
kd=[0 if jong(c)==0 else 1 if jong(c)==8 else 2 for c in HS];bits=[0]*len(keep)+kd;bits+=[0]*(-len(bits)%4)
BIT=put(bytes(sum(bits[i+j]<<2*j for j in range(4)) for i in range(0,len(bits),4)))
st=b'\0\0';ot=[];sh={}
for x in TK:
    if x is None: ot.append(0);continue
    c,k,v=x;b=enc(v)+b'\0'+k.encode('cp932')+b'\0'
    if b not in sh: sh[b]=len(st);st+=b
    ot.append(sh[b]|c<<14)
assert len(st)<0x4000
STR=put(st);OFT=put(struct.pack('<%dH'%len(ot),*ot));LAST=put(bytes(4));BUF=put(bytes(0x400))
EXP=P+B
EX='''addiu $sp,$sp,-0x28
sw $ra,0x24($sp)
sw $s0,0x20($sp)
sw $s1,0x1c($sp)
sw $s2,0x18($sp)
sw $s3,0x14($sp)
sw $a1,0x10($sp)
move $s0,$a0
move $s1,$a1
ori $s2,$zero,3
ori $t8,$zero,0x20
'''+la('$v0',LAST)+'''lw $s3,0($v0)
loop: lbu $a0,0($s0)
nop
beqz $a0,fin
addiu $v0,$a0,-1
beqz $v0,mark
addiu $v0,$a0,-4
beqz $v0,hide
addiu $v0,$a0,-6
beqz $v0,brk
addiu $v0,$a0,-0x1b
beqz $v0,esc
addiu $v0,$a0,-0xf0
sltiu $v0,$v0,3
bnez $v0,tokn
sltiu $v0,$a0,0x81
bnez $v0,one
addiu $v0,$a0,-0xa0
sltiu $v0,$v0,0x40
bnez $v0,one
lbu $v1,1($s0)
addiu $s0,$s0,2
sb $a0,0($s1)
sb $v1,1($s1)
addiu $s1,$s1,2
sll $s3,$a0,8
or $s3,$s3,$v1
b loop
move $s2,$zero
one: sb $a0,0($s1)
addiu $s0,$s0,1
addiu $s1,$s1,1
move $s3,$a0
sltiu $v0,$a0,0x21
beqz $v0,loop
move $s2,$zero
b loop
ori $s2,$zero,3
esc: sb $a0,0($s1)
lbu $v0,1($s0)
nop
beqz $v0,loop
addiu $s0,$s0,1
lbu $v1,1($s0)
sb $v0,1($s1)
sb $v1,2($s1)
addiu $s0,$s0,2
b loop
addiu $s1,$s1,3
tokn: addiu $v0,$a0,-0xf0
sll $v1,$v0,7
sll $v0,$v0,6
addu $v0,$v0,$v1
lbu $v1,1($s0)
addiu $s0,$s0,2
addu $v0,$v0,$v1
addiu $v0,$v0,-0x40
sll $v0,$v0,1
'''+la('$v1',OFT)+'''addu $v0,$v0,$v1
lhu $a0,0($v0)
nop
srl $a2,$a0,14
andi $a0,$a0,0x3fff
addiu $v0,$a2,-2
bnez $v0,nosp
sltiu $v0,$s2,2
beqz $v0,nosp
nop
sb $t8,0($s1)
addiu $s1,$s1,1
nosp: move $s2,$a2
'''+la('$v1',STR)+'''addu $a0,$a0,$v1
cpy: lbu $v0,0($a0)
nop
beqz $v0,loop
lbu $v1,1($a0)
addiu $a0,$a0,2
sb $v0,0($s1)
sb $v1,1($s1)
addiu $s1,$s1,2
sll $s3,$v0,8
b cpy
or $s3,$s3,$v1
brk: ori $t8,$zero,2
b loop
addiu $s0,$s0,1
hide: lbu $v0,1($s0)
nop
beqz $v0,loop
addiu $s0,$s0,1
addiu $v0,$v0,-5
bnez $v0,hide
nop
b loop
addiu $s0,$s0,1
mark: lbu $v0,1($s0)
addiu $s0,$s0,2
addiu $s2,$v0,-0x30
sltiu $v0,$s3,0x100
bnez $v0,asc
addiu $v0,$s3,-0x30
addiu $v0,$s3,-0x7fff
addiu $v0,$v0,-0x250
sltiu $v1,$v0,10
bnez $v1,dig
nop
jal 0x8004d9cc
move $a0,$s3
srl $v1,$v0,2
'''+la('$a0',BIT)+'''addu $a0,$a0,$v1
lbu $a0,0($a0)
andi $v0,$v0,3
sll $v0,$v0,1
srlv $a0,$a0,$v0
b sel
andi $a0,$a0,3
asc: sltiu $v1,$v0,10
beqz $v1,sel
move $a0,$zero
dig: 
'''+la('$a0',DIG)+'''addu $a0,$a0,$v0
lbu $a0,0($a0)
nop
sel: addiu $v0,$s2,-4
bnez $v0,nl
addiu $v0,$a0,-1
beqz $v0,done
nop
nl: sll $v1,$s2,2
'''+la('$v0',JOS)+'''addu $v1,$v1,$v0
bnez $a0,cp
nop
addiu $v1,$v1,2
cp: lbu $v0,0($v1)
lbu $v1,1($v1)
beqz $v0,done
nop
sb $v0,0($s1)
sb $v1,1($s1)
addiu $s1,$s1,2
sll $s3,$v0,8
or $s3,$s3,$v1
done: b loop
move $s2,$zero
fin: sb $zero,0($s1)
'''+la('$v0',LAST)+'''sw $s3,0($v0)
lw $v1,0x10($sp)
lw $ra,0x24($sp)
lw $s0,0x20($sp)
subu $v0,$s1,$v1
lw $s1,0x1c($sp)
lw $s2,0x18($sp)
lw $s3,0x14($sp)
jr $ra
addiu $sp,$sp,0x28
'''
put(asm(EX,EXP))
PUTS=P+B;put(asm('''addiu $sp,$sp,-0x28
sw $ra,0x1c($sp)
sw $s0,0x18($sp)
sw $s1,0x14($sp)
sw $s2,0x20($sp)
sll $s1,$a1,16
sra $s1,$s1,16
lui $s2,0x800c
lh $s2,0xe20($s2)
'''+la('$a1',BUF)+f'''jal 0x{EXP:x}
move $s0,$a1
lp: lbu $a0,0($s0)
nop
beqz $a0,en
addiu $s0,$s0,1
addiu $v0,$a0,-2
bnez $v0,pc
lui $v1,0x800c
lh $v0,0xe22($v1)
sh $s2,0xe20($v1)
addiu $v0,$v0,16
b lp
sh $v0,0xe22($v1)
pc: addiu $v0,$v0,-1
bnez $v0,pc2
lui $v1,0x800c
lh $v0,0xe20($v1)
nop
slti $v0,$v0,288
beqz $v0,lp
ori $a0,$zero,0x20
addiu $s0,$s0,-1
pc2: jal 0x8004d430
move $a1,$s1
b lp
nop
en: lw $ra,0x1c($sp)
lw $s0,0x18($sp)
lw $s1,0x14($sp)
lw $s2,0x20($sp)
jr $ra
addiu $sp,$sp,0x28
''',PUTS))
DISPW=P+B;put(asm('''addiu $sp,$sp,-0x20
sw $ra,0x1c($sp)
'''+la('$v0',LAST)+'''lw $v1,0($v0)
nop
sw $v1,0x18($sp)
'''+la('$a1',BUF)+f'''jal 0x{EXP:x}
nop
'''+la('$a0',BUF)+la('$v1',LAST)+'''lw $a1,0x18($sp)
nop
sw $a1,0($v1)
c1: lbu $v1,0($a0)
nop
beqz $v1,c2
addiu $a0,$a0,1
addiu $v1,$v1,-0x1b
bnez $v1,c1
nop
b c1
addiu $v0,$v0,-3
c2: lw $ra,0x1c($sp)
nop
jr $ra
addiu $sp,$sp,0x20
''',DISPW))
PADF=P+B;put(asm(f'''addiu $sp,$sp,-0x20
sw $ra,0x1c($sp)
jal 0x8005ff24
sw $a0,0x18($sp)
move $s0,$v0
jal 0x{DISPW:x}
lw $a0,0x18($sp)
lw $ra,0x1c($sp)
subu $v0,$s5,$v0
jr $ra
addiu $sp,$sp,0x20
''',PADF))
CATJ=P+B;put(asm('''addiu $sp,$sp,-0x20
sw $ra,0x1c($sp)
sw $s0,0x18($sp)
sw $s1,0x14($sp)
move $s0,$a0
move $s1,$a1
q1: lbu $v0,0($s1)
nop
beqz $v0,q9
addiu $v0,$v0,-0xf0
sltiu $v1,$v0,3
beqz $v1,q1
addiu $s1,$s1,2
sll $v1,$v0,7
sll $v0,$v0,6
addu $v0,$v0,$v1
lbu $v1,-1($s1)
nop
addu $v0,$v0,$v1
addiu $v0,$v0,-0x40
sll $v0,$v0,1
'''+la('$v1',OFT)+'''addu $v0,$v0,$v1
lhu $a1,0($v0)
nop
andi $a1,$a1,0x3fff
'''+la('$v1',STR)+'''addu $a1,$a1,$v1
q2: lbu $v0,0($a1)
nop
bnez $v0,q2
addiu $a1,$a1,1
jal 0x8003c64c
move $a0,$s0
b q1
nop
q9: move $v0,$s0
lw $ra,0x1c($sp)
lw $s0,0x18($sp)
lw $s1,0x14($sp)
jr $ra
addiu $sp,$sp,0x20
''',CATJ))
LENJ=P+B;put(asm('''addiu $sp,$sp,-0x18
sw $ra,0x14($sp)
move $a1,$a0
'''+la('$a0',BUF)+f'''jal 0x{CATJ:x}
sb $zero,0($a0)
jal 0x8005ff24
move $a0,$v0
lw $ra,0x14($sp)
nop
jr $ra
addiu $sp,$sp,0x18
''',LENJ))
jal=lambda a:0x0c000000|(a&0xfffffff)>>2
wd(0x8004d1b4,0x08000000|(PUTS&0xfffffff)>>2,0x27bdffe0);wd(0x8004d1b8,0)
S24=jal(0x8005ff24);CAT=jal(0x8003c64c)
wd(0x8004e174,jal(PADF),S24);wd(0x8004e17c,0);wd(0x8004e180,0)
wd(0x800427b8,jal(DISPW),S24);wd(0x80047578,jal(LENJ),S24)
for a in (0x800475cc,0x8004765c,0x80047688): wd(a,jal(CATJ),CAT)
# 메모리카드 제목의 계절은 원문 한자(BIOS 화면용)
JS=put('春\0夏\0秋\0冬\0'.encode('cp932')+b'\0');JT=put(struct.pack('<4I',*(JS+3*i for i in range(4))))
wd(0x80047594,0x3c010000|(JT+0x8000)>>16);wd(0x8004759c,struct.unpack_from('<I',src,0x8004759c-B)[0]&0xffff0000|JT&0xffff)
# ---- 이름 칸 배치: 성/이름 두 줄 + 나라
wd(0x8001b2cc,0x24070028,0x24070020);wd(0x800242e0,0x24070028,0x24070020)
wd(0x80024210,0x24020028,0x24020020)
wd(0x80035460,0x24040017,0x2404000f);wd(0x80035468,0x2405000f,0x24050008)      # 새 게임 능력 창: 나이를 오른쪽 아래 칸으로
wd(0x800354e4,0x24020060,0x24020028);wd(0x80035504,0x24070048,0x24070008)
# 후계자 이름: 온전한 이름(G3)만 쓰고 아버지 이름의 둘째 글자는 붙이지 않음
for a_,o_ in((0x8003fe58,0x90227992),(0x8003fe6c,0x90227993)): wd(a_,0x24020000,o_)
CUR=P+B;put(asm('lui $at,0x800c\nori $v0,$zero,46\nsh $v0,0xe20($at)\nori $v0,$zero,24\njr $ra\nsh $v0,0xe22($at)\n',CUR));wd(0x80041364,jal(CUR),jal(0x8004e720))   # 날짜 칸
AGE=P+B;put(asm('''addiu $sp,$sp,-0x18
sw $ra,0x14($sp)
ori $a0,$zero,0x17
jal 0x8004e720
ori $a1,$zero,0xf
lui $v0,0x8007
lbu $v0,0x74a6($v0)
lui $at,0x8007
addu $at,$at,$v0
lbu $v0,0x77e8($at)
lui $a0,0x8001
sll $v0,$v0,3
lui $at,0x8007
addu $at,$at,$v0
lbu $a1,0x75d4($at)
jal 0x8004e664
addiu $a0,$a0,0x43f4
lw $ra,0x14($sp)
j 0x8004ca50
addiu $sp,$sp,0x18
''',AGE));wd(0x800352d0,jal(AGE),jal(0x8004ca50))      # 능력 칸을 지운 뒤 나이를 다시 씀
# ---- 전투 화면 왼쪽 칸: 이름을 두 줄로 쓰도록 칸을 위로 당김
def imm(a,old,new):
    w=struct.unpack_from('<I',D,a-B)[0];assert w>>26==9 and w&0xffff==old,(hex(a),hex(w));wd(a,w&0xffff0000|new)
for a,o,n in ((0x8002cf18,5,3),(0x8002cdd0,7,5),(0x8002cf34,7,5),(0x8002ce04,9,7),(0x8002cf5c,9,7),(0x8002cf7c,14,13),(0x8002ce24,16,15),(0x8002cf98,16,15),(0x8002ce44,18,17),(0x8002cfb8,18,17),
 (0x8002cfd8,11,9),(0x8002d0a4,20,19),(0x8002d158,0x28,0x18),(0x8002d194,0x70,0x68),(0x8002ceb8,7,5),(0x8002cee8,9,7),(0x80031f44,2,1),(0x80031f7c,2,1),(0x80031fb8,2,1),(0x80031fb0,0x12,0x14),(0x80032274,2,1),(0x80032290,2,1),(0x80032220,0x28,0x18)): imm(a,o,n)
D[0x8002ceac-B:0x8002ceb8-B]=asm('sll $v0,$s1,1\nsll $s0,$s1,3\naddu $s0,$s0,$v0',0x8002ceac)
for a in (0x8003063c,0x800306d4): wd(a,0)      # 양군 비교 창의 이름 칸(10칸)에는 성만 씀
# ---- 배치 실행
P=P+3&~3;pool.append([P,FEND]);D[P:FEND]=bytes(FEND-P)
done={};over=[]
def setref(o,na,r):
    for x in r:
        if x[0]=='w': struct.pack_into('<I',D,x[1],na+B);continue
        _,a,l,op=x;v=na+B;y=struct.unpack_from('<I',D,a)[0];lw=struct.unpack_from('<I',D,l)[0]
        assert (lw&0xffff)==(v+0x8000)>>16,('상위 주소 다름',hex(o));struct.pack_into('<I',D,a,y&0xffff0000|v&0xffff)
for o,b,im,r in sorted(item,key=lambda x:(not x[2],-len(x[1]))):
    k=(b,hi(o) if im else 0);n=len(b)+4&~3
    q=next((v for (bb,h),v in done.items() if bb==b and (not im or h==hi(o))),None) if k not in done else done[k]
    if q is None:
        c=[q for q in pool if q[1]-q[0]>=n and (not im or hi(q[0])==hi(o)==hi(q[0]+n))]
        if not c: over.append((hex(o),len(b)));continue
        p=min(c,key=lambda q:q[1]-q[0]);q=p[0];D[q:q+len(b)]=b;p[0]+=n
    done[b,hi(q)]=q;setref(o,q,r)
print('한글',len(HS),'(쓰인',len(han),') 칸',N,'/',NG,'이름',dict(cnt),'토큰',len(tok),'코드 끝',hex(P),'한계',hex(FEND),'남은 공간',sum(e-a for a,e in pool),'넘침',len(over),over[:9])
if bad: print('글꼴에 없는 글자',dict(bad))
os.makedirs('work/new/PROGRAM',exist_ok=True);open('work/new/PROGRAM/SLPS_012.10','wb').write(D)
if '-w' in sys.argv:
    n=0
    for o in sorted(T):
        a=O[o][1].split('|');b=re.sub(r'\[ㅣ\]|\[으\]','',re.sub(r'\[[은이을과]\]','은',T[o])).split('|')
        A=max(map(tw,a));C=max(map(tw,b))
        if C>max(A,30) or len(b)>len(a): n+=1;print('%x %d→%d 줄%d→%d %s'%(o,A,C,len(a),len(b),T[o]))
    print(n)
import json;json.dump({c:(inv.get(c) or c.to_bytes(2,'big').decode('cp932')) if c>255 else chr(c) for c in tab},open('work/code.json','w'))
