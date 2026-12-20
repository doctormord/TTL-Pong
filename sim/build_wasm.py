import sys, importlib, re, subprocess
from lib import build
nl = importlib.import_module(sys.argv[1]).design()
src = build(nl, open('wasm_drv.c').read(), out='wasm', cc='none')
src = re.sub(r'#include <[^>]+>\n', '', src)
src = src.replace('fprintf(stderr,"no net %s\\n",n);exit(1);', 'return 0;')
pre = '''typedef unsigned long size_t;
void *memcpy(void *d, const void *s, size_t n){unsigned char*a=d;const unsigned char*b=s;while(n--)*a++=*b++;return d;}
void *memset(void *d, int c, size_t n){unsigned char*a=d;while(n--)*a++=(unsigned char)c;return d;}
static int strcmp(const char*a,const char*b){while(*a&&*a==*b){a++;b++;}return (unsigned char)*a-(unsigned char)*b;}
'''
open('build/wasm.c', 'w').write(pre + src)
r = subprocess.run(['clang', '--target=wasm32', '-O3', '-nostdlib', '-fno-builtin-memcpy', '-Wl,--no-entry',
                    '-o', 'build/tennis.wasm', 'build/wasm.c'], capture_output=True, text=True)
print(r.stderr[:2000]); print('ok' if r.returncode == 0 else 'FEHLER')
