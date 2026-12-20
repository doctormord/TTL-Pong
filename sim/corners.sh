cd /home/claude/ttl/sim
python3 tsim.py $1 >/dev/null
./build/tsim 300 0 > /tmp/c_typ.txt; ./build/tsim 300 1 > /tmp/c_max.txt
for s in 1 2 3 4 5 6 7 8 9 10 11 12; do timeout 300 ./build/tsim 300 2 $s > /tmp/c_r$s.txt; done
python3 - <<'PY'
import glob
def parse(fn):
    L=open(fn).read().splitlines(); g={}; s={}
    if len(L)<3: return (L[0] if L else 'FEHLER'),g,s
    for tok in L[1].split()[1:]:
        n,c,w,l,h=tok.rsplit(':',4); g[n]=(int(c),float(w),int(l),int(h))
    for tok in L[2].split()[1:]:
        a,b=tok.rsplit(':',1); s[a]=int(b)
    return L[0],g,s
W=['VIDEO','SYNCr_n','PLr','PRr','NETr','BALLr','BARTr','BARBr','DIGBr','DIGVr','TENVLr','TENVRr','HIT','HIT_n','MISSR_n','WT_n','WB_n','REL_n','VRST','PCK_L','PCK_R','RIGHT','COL','COR']
for fn in ['/tmp/c_typ.txt','/tmp/c_max.txt']+sorted(glob.glob('/tmp/c_r*.txt'),key=lambda x:int(x[8:-4])):
    hdr,g,s=parse(fn)
    print(fn[5:-4],hdr)
    print('   ',' '.join(f"{n}:{g[n][0]}x{g[n][1]:.0f}" for n in W if n in g))
    if s: print('    SETUP',s)
PY
