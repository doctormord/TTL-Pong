"""Baut index.html: Simulator-Seite mit eingebetteter WASM-Netzlistensimulation (sim/build/tennis.wasm)."""
import base64, os
here = os.path.dirname(os.path.abspath(__file__))
wasm = os.path.join(here, '..', 'sim', 'build', 'tennis.wasm')
html = open(os.path.join(here, 'page.tpl.html')).read().replace('__WASM__', base64.b64encode(open(wasm, 'rb').read()).decode())
open(os.path.join(here, 'index.html'), 'w').write(html); print('ok', len(html) // 1024, 'KB')
