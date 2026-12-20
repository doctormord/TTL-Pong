"""Bausteinbibliothek + Netzliste -> C-Simulator (Takt-genau, iteratives Einschwingen)."""
import itertools, os, subprocess, textwrap

class Netlist:
    def __init__(self):
        self.nets = {'GND': 0, 'VCC': 1}
        self.insts = []          # (type, ref, unit, pins:dict, params)
        self.ext = []            # Nets, die der Testrahmen treibt
    def net(self, n):
        if n not in self.nets: self.nets[n] = len(self.nets)
        return self.nets[n]
    def add(self, typ, ref, unit=None, params=None, **pins):
        for p, n in pins.items():
            if isinstance(n, (list, tuple)):
                for x in n:
                    if isinstance(x,(list,tuple)):
                        for y in x: self.net(y)
                    else: self.net(x)
            else: self.net(n)
        self.insts.append((typ, ref, unit, pins, params or {}))
    def external(self, *names):
        for n in names: self.net(n); self.ext.append(n)

# ---------- C-Codegeneratoren ----------
def V(nl, n): return f"v[{nl.nets[n]}]"
def SET(nl, n, e): return f"{{unsigned char t_=(unsigned char)({e});if(v[{nl.nets[n]}]!=t_){{v[{nl.nets[n]}]=t_;ch=1;MK({nl.nets[n]});}}}}"

def gen_comb(nl, typ, ref, unit, pins, params):
    g = lambda p: V(nl, pins[p])
    ins = pins.get('I', [])
    if typ=='SCHMITT': return ''
    if typ.startswith(('NAND','NOR','AND','OR','DAND','DOR','XOR','XNOR')) or typ in ('INV','BUF'):
        if typ == 'INV': e = f"!{V(nl,ins[0])}"
        elif typ == 'BUF': e = V(nl, ins[0])
        elif typ.startswith('XNOR'): e = f"!({V(nl,ins[0])}^{V(nl,ins[1])})"
        elif typ.startswith('XOR'): e = f"({V(nl,ins[0])}^{V(nl,ins[1])})"
        else:
            base = typ.rstrip('0123456789')
            op = '&&' if base in ('NAND','AND','DAND') else '||'
            e = '(' + op.join(V(nl, x) for x in ins) + ')'
            if base in ('NAND','NOR'): e = '!' + e
        return SET(nl, pins['Y'], e)
    if typ == 'AOI':   # Y = !(sum of products); pins G = list of lists
        terms = ['(' + '&&'.join(V(nl, x) for x in grp) + ')' for grp in pins['G']]
        return SET(nl, pins['Y'], '!(' + '||'.join(terms) + ')')
    if typ == 'SWMUX':
        return SET(nl, pins['Y'], f"{g('S')}?{g('A')}:{g('B')}")
    if typ == 'DEC154':
        idx = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2)|({g('D')}<<3))"
        en = f"(!{g('G1n')}&&!{g('G2n')})"
        return '\n'.join(SET(nl, pins[f'Y{i}n'], f"!({en}&&{idx}=={i})") for i in range(16) if f'Y{i}n' in pins)
    if typ in ('DEC138', 'DEC138B'):
        idx = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2))"
        en = f"({g('G1')}&&!{g('G2An')}&&!{g('G2Bn')})"
        return '\n'.join(SET(nl, pins[f'Y{i}n'], f"!({en}&&{idx}=={i})") for i in range(8) if f'Y{i}n' in pins)
    if typ == 'DEC42':
        idx = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2)|({g('D')}<<3))"
        return '\n'.join(SET(nl, pins[f'Y{i}n'], f"!({idx}=={i})") for i in range(10) if f'Y{i}n' in pins)
    if typ == 'MUX151':
        sel = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2))"
        d = ','.join(V(nl, pins[f'D{i}']) for i in range(8))
        code = f"{{unsigned char d_[8]={{{d}}};unsigned char y_=(!{g('Gn')})&&d_[{sel}];"
        code += SET(nl, pins['Y'], 'y_')
        if 'Wn' in pins: code += SET(nl, pins['Wn'], '!y_')
        return code + '}'
    if typ in ('RMIX', 'RMIXN'):   # Widerstandsmischung (analoger Knoten, kein IC): Summe>0
        e = '||'.join(('!' if typ == 'RMIXN' else '') + V(nl, x) for x in ins)
        return SET(nl, pins['Y'], '(' + e + ')')
    if typ == 'MUX4051':  # 74HC4051 8:1 Analogschalter, Ausgang mit Pull-down
        sel = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2))"
        d = ','.join(V(nl, pins[f'D{i}']) for i in range(8))
        return f"{{unsigned char d_[8]={{{d}}};" + SET(nl, pins['Y'], f"(!{g('En')})&&d_[{sel}]") + '}'
    if typ == 'MUX4067':  # 74HC4067 16:1 Analogschalter, Ausgang mit Pull-down
        sel = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2)|({g('D')}<<3))"
        d = ','.join(V(nl, pins[f'D{i}']) for i in range(16))
        return f"{{unsigned char d_[16]={{{d}}};" + SET(nl, pins['Y'], f"(!{g('En')})&&d_[{sel}]") + '}'
    if typ == 'MUX153':  # eine Hälfte 74LS153
        sel = f"({g('A')}|({g('B')}<<1))"
        d = ','.join(V(nl, pins[f'C{i}']) for i in range(4))
        return f"{{unsigned char d_[4]={{{d}}};" + SET(nl, pins['Y'], f"(!{g('Gn')})&&d_[{sel}]") + '}'
    if typ == 'DEC48':   # 74LS48, Segmente aktiv high, Code 15 dunkel
        idx = f"({g('A')}|({g('B')}<<1)|({g('C')}<<2)|({g('D')}<<3))"
        segs = {'a':[0,2,3,5,7,8,9,12,14],'b':[0,1,2,3,4,7,8,9,13],'c':[0,1,3,4,5,6,7,8,9,11],
                'd':[0,2,3,5,6,8,10,11,12,14],'e':[0,2,6,8,10,14],'f':[0,4,5,6,8,9,12,13,14],
                'g':[2,3,4,5,6,8,9,10,11,12,13,14]}
        out = f"{{int i_={idx};int on_={g('BIn')}&&!(i_==0&&!{g('RBIn')});"
        for sg, ds in segs.items():
            m = sum(1 << x for x in ds)
            out += SET(nl, pins[sg], f"on_&&(({m}>>i_)&1)")
        return out + '}'
    raise KeyError(typ)

SEQ = {'SPIN','C390','C393','JK107','D74','C161','C191','SR279','MONO556','C4026','D174','D175'}

def VSN(nl, n): return f"vs[{nl.nets[n]}]"
def gen_seq(nl, typ, ref, unit, pins, params, sid):
    """liefert (deklarationen, code); liest Eingänge aus Schnappschuss vs[]"""
    g = lambda p: VSN(nl, pins[p])
    V = VSN
    s = f"s{sid}"
    if typ == 'C393':   # 4 Bit, zählt bei fallender Flanke, CLR aktiv high
        d = f"static unsigned char {s}q,{s}c=0;"
        c = (f"if({g('CLR')}){{{s}q=0;{s}c=v[{nl.nets[pins['CLK']]}];}}else{{if({s}c&&!{g('CLK')}){s}q=({s}q+1)&15;{s}c={g('CLK')};}}")
        for i in range(4):
            if f'Q{i}' in pins: c += SET(nl, pins[f'Q{i}'], f"({s}q>>{i})&1")
        return d, c
    if typ == 'JK107':  # fallende Flanke, CLRn
        d = f"static unsigned char {s}q,{s}c=0;"
        c = (f"if(!{g('CLRn')}){s}q=0;else if({s}c&&!{g('CLK')}){{unsigned char j_={g('J')},k_={g('K')};"
             f"{s}q=(j_&&k_)?!{s}q:(j_?1:(k_?0:{s}q));}}{s}c={g('CLK')};")
        c += SET(nl, pins['Q'], f"{s}q")
        if 'Qn' in pins: c += SET(nl, pins['Qn'], f"!{s}q")
        return d, c
    if typ == 'D74':
        d = f"static unsigned char {s}q,{s}c=0;"
        c = (f"if(!{g('PREn')}&&!{g('CLRn')}){s}q=2;else if(!{g('PREn')}){s}q=1;else if(!{g('CLRn')}){s}q=0;"
             f"else{{if({s}q==2){s}q=1; if(!{s}c&&{g('CLK')}){s}q={g('D')};}}{s}c={g('CLK')};")
        c += SET(nl, pins['Q'], f"{s}q!=0") if 'Q' in pins else ''
        c += SET(nl, pins['Qn'], f"{s}q!=1") if 'Qn' in pins else ''
        return d, c
    if typ in ('D174', 'D175'):
        d = f"static unsigned char {s}q,{s}c=0;"
        c = f"if(!{g('CLRn')}){s}q=0;else if(!{s}c&&{g('CLK')}){s}q={g('D')};{s}c={g('CLK')};"
        c += SET(nl, pins['Q'], f"{s}q")
        if 'Qn' in pins: c += SET(nl, pins['Qn'], f"!{s}q")
        return d, c
    if typ == 'C161':
        d = f"static unsigned char {s}q,{s}c=0;"
        data = '|'.join(f"({V(nl,pins['D%d'%i])}<<{i})" for i in range(4)) if 'D0' in pins else '0'
        c = (f"if(!{g('CLRn')}){s}q=0;else if(!{s}c&&{g('CLK')}){{if(!{g('LOADn')}){s}q={data};"
             f"else if({g('ENP')}&&{g('ENT')}){s}q=({s}q+1)&15;}}{s}c={g('CLK')};")
        for i in range(4):
            if f'Q{i}' in pins: c += SET(nl, pins[f'Q{i}'], f"({s}q>>{i})&1")
        if 'RCO' in pins: c += SET(nl, pins['RCO'], f"{s}q==15&&{g('ENT')}")
        return d, c
    if typ == 'C191':   # auf/ab, CTENn, DU (1=ab), steigende Flanke
        d = f"static unsigned char {s}q,{s}c=0;"
        c = (f"if(!{s}c&&{g('CLK')}&&!{g('CTENn')}){s}q=({s}q+({g('DU')}?15:1))&15;{s}c={g('CLK')};")
        for i in range(4):
            if f'Q{i}' in pins: c += SET(nl, pins[f'Q{i}'], f"({s}q>>{i})&1")
        mm = f"({g('DU')}?{s}q==0:{s}q==15)"
        if 'MAXMIN' in pins: c += SET(nl, pins['MAXMIN'], mm)
        if 'RCOn' in pins: c += SET(nl, pins['RCOn'], f"!({mm}&&!{g('CTENn')}&&!{g('CLK')})")
        return d, c
    if typ == 'SR279':
        d = f"static unsigned char {s}q;"
        sets = [V(nl, x) for x in pins['S']]
        sl = '||'.join(f"!{x}" for x in sets)
        c = f"if({sl}){s}q=1;else if(!{g('Rn')}){s}q=0;" + SET(nl, pins['Q'], f"{s}q")
        return d, c
    if typ == 'MONO556':   # Trigger bei low, Dauer pot[k] Halbschritte
        k = params['k']
        d = f"static long {s}t=0;"
        c = (f"if(!{g('TRIG')}&&{s}t<=0){s}t=potT[{k}];"
             f"if({s}t>0&&tick_{s}!=htime){{tick_{s}=htime;{s}t--;if({s}t==0&&!{g('TRIG')}){s}t=1;}}")
        d += f"static long tick_{s}=-1;"
        c += SET(nl, pins['OUT'], f"{s}t>0")
        return d, c
    if typ == 'C4026':
        d = f"static unsigned char {s}q,{s}c=0,{s}i=0;"
        c = (f"if({g('RST')}){s}q=0;else{{if(!{s}c&&{g('CLK')}&&!{g('CI')}){s}q=({s}q+1)%10;"
             f"if({s}i&&!{g('CI')}&&{g('CLK')}){s}q=({s}q+1)%10;}}{s}c={g('CLK')};{s}i={g('CI')};")
        segs = {'a':[0,2,3,5,6,7,8,9],'b':[0,1,2,3,4,7,8,9],'c':[0,1,3,4,5,6,7,8,9],'d':[0,2,3,5,6,8,9],
                'e':[0,2,6,8],'f':[0,4,5,6,8,9],'g':[2,3,4,5,6,8,9]}
        for sg, ds in segs.items():
            if sg in pins:
                m = sum(1 << x for x in ds)
                c += SET(nl, pins[sg], f"{g('DEI')}&&(({m}>>{s}q)&1)")
        if 'CO' in pins: c += SET(nl, pins['CO'], f"{s}q<5")
        if 'CNT' in pins: pass
        return d, c
    if typ == 'SPIN':   # LM339-Fensterkomparatoren (Schlägerbewegung), offene Kollektoren am XQ-Knoten.
        # Seitenwahl über RIGHT mit RC-Verzögerung (~20 Zeilen), damit Folge-Treffer in den nächsten Zeilen
        # noch den treffenden Spieler sehen.
        d = f"static unsigned char {s}r=0,{s}l=0; static long {s}t=0;"
        c = (f"if({g('RIGHT')}!={s}l){{{s}l={g('RIGHT')};{s}t=htime;}} if(htime-{s}t>5120){s}r={s}l;")
        c += SET(nl, pins['Y'], f"{g('XQ')}&&!({g('ML')}&&!{s}r)&&!({g('MR')}&&{s}r)")
        return d, c
    if typ == 'C390':   # 1/2 74LS390: /2 (CKA->QA) und /5 (CKB->QB..QD), fallende Flanken, CLR high
        d = f"static unsigned char {s}a,{s}b,{s}ca=0,{s}cb=0;"
        c = (f"if({g('CLR')}){{{s}a=0;{s}b=0;}}else{{if({s}ca&&!{g('CKA')}){s}a^=1;if({s}cb&&!{g('CKB')}){s}b=({s}b+1)%5;}}"
             f"{s}ca={g('CKA')};{s}cb={g('CKB')};")
        c += SET(nl, pins['QA'], f"{s}a")
        for i, p in enumerate(('QB', 'QC', 'QD')):
            if p in pins: c += SET(nl, pins[p], f"({s}b>>{i})&1")
        return d, c
    raise KeyError(typ)

def _flat(x):
    if isinstance(x, list):
        for y in x: yield from _flat(y)
    else: yield x

def topo(nl):
    """Kombinatorik in Signalflussreihenfolge, damit ein Durchlauf meist reicht (Semantik unverändert)."""
    idx = [i for i, t in enumerate(nl.insts) if t[0] not in SEQ]
    outs, ins = {}, {}
    for i in idx:
        typ, ref, unit, pins, params = nl.insts[i]
        o = {v for k, v in pins.items() if k in ('Y', 'Wn') or (k.startswith('Y') and k.endswith('n'))
             or (typ == 'DEC48' and k in 'abcdefg')}
        outs[i] = o; ins[i] = {x for k, v in pins.items() if not (isinstance(v, str) and v in o) for x in _flat(v)}
    prod = {n: i for i in idx for n in outs[i]}
    done, order = set(), []
    def visit(i, stack=()):
        if i in done or i in stack: return
        for n in ins[i]:
            if n in prod: visit(prod[n], stack + (i,))
        done.add(i); order.append(i)
    for i in idx: visit(i)
    return order + [i for i, t in enumerate(nl.insts) if t[0] in SEQ]

def build(nl, tb_code, out='sim', cc=None):
    """Ereignisgesteuert: ein Gatter wird nur neu berechnet, wenn sich einer seiner Eingänge geändert hat.
    Reihenfolge topologisch, Flipflops wie bisher zweiphasig. Der eingeschwungene Zustand ist derselbe."""
    comb, decl, seq = [], [], []
    order = topo(nl); cidx = {}
    for i in order:
        typ, ref, unit, pins, params = nl.insts[i]
        if typ in SEQ:
            d, c = gen_seq(nl, typ, ref, unit, pins, params, i); decl.append(d); seq.append((i, typ, c))
        else:
            k = len(comb); cidx[i] = k
            comb.append(f"if(dg[{k}]){{dg[{k}]=0;" + gen_comb(nl, typ, ref, unit, pins, params) + "}")
    OUTP = ('Q', 'Qn', 'RCO', 'RCOn', 'MAXMIN', 'CO', 'OUT', 'Y', 'QA', 'QB', 'QC', 'QD')
    seqc, always = [], []
    for j, (i, typ, c) in enumerate(seq):
        k = len(comb) + j; cidx[i] = k
        if typ in ('MONO556', 'SPIN'): always.append(k)
        seqc.append(f"if(sd[{j}]){{" + c + "}")
    fan = [[] for _ in range(len(nl.nets))]
    for i, k in cidx.items():
        typ = nl.insts[i][0]
        if typ in SEQ:
            for p, val in nl.insts[i][3].items():
                if p in OUTP or (p.startswith('Q') and p[1:].isdigit()) or (typ == 'C4026' and p in 'abcdefg'): continue
                for x in _flat(val):
                    if x in nl.nets and k not in fan[nl.nets[x]]: fan[nl.nets[x]].append(k)
            continue
        for p, val in nl.insts[i][3].items():
            for x in _flat(val):
                if x in nl.nets and k not in fan[nl.nets[x]]: fan[nl.nets[x]].append(k)
    fs, fl = [0], []
    for f in fan: fl += sorted(f); fs.append(len(fl))
    ext = [nl.nets[n] for n in nl.ext]
    names = sorted(nl.nets, key=lambda k: nl.nets[k])
    src = f"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NN {len(nl.nets)}
#define NC {len(comb)}
unsigned char v[NN],vs[NN]; static int ch; long htime=0; long potT[4];
#define NS {len(seq)}
static unsigned char dg[NC+NS+1], sd[NS+1];
static const short fs[NN+1]={{{','.join(map(str,fs))}}};
static const short fl[]={{{','.join(map(str,fl)) or '0'}}};
#define MK(n) {{for(int q_=fs[n];q_<fs[(n)+1];q_++)dg[fl[q_]]=1;}}
static const short extn[]={{{','.join(map(str,ext)) or '0'}}}; static unsigned char extl[{max(1,len(ext))}]; static int first=1;
{chr(10).join(decl)}
static void comb(void){{
{chr(10).join(comb)}
}}
static void seq(void){{
memcpy(vs,v,NN); memcpy(sd,dg+NC,NS); memset(dg+NC,0,NS);
{chr(10).join(seqc)}
}}
int settle(void){{int it;
 if(first){{memset(dg,1,sizeof dg);first=0;}}
 {''.join(f'dg[{k}]=1;' for k in always)}
 for(int e=0;e<{len(ext)};e++)if(v[extn[e]]!=extl[e]){{extl[e]=v[extn[e]];MK(extn[e]);}}
 for(it=0;it<200;it++){{ch=0;comb();seq();if(!ch)return it;}}return -1;}}
const char *netname[NN]={{{','.join('"%s"' % n for n in names)}}};
int netidx(const char*n){{for(int i=0;i<NN;i++)if(!strcmp(netname[i],n))return i;fprintf(stderr,"no net %s\\n",n);exit(1);}}
{tb_code}
"""
    os.makedirs('build', exist_ok=True)
    open(f'build/{out}.c', 'w').write(src)
    if cc == 'none': return src
    r = subprocess.run(['gcc', '-O3', '-o', f'build/{out}', f'build/{out}.c'], capture_output=True, text=True)
    if r.returncode: print(r.stderr[:3000]); raise SystemExit(1)
    return f'build/{out}'
