/* Browser-Treiber: dieselbe generierte Netzlisten-Simulation, nur ohne stdio.
   Pro Aufruf von frame() wird genau ein Halbbild (312 Zeilen x 128 Takte) gerechnet. */
static unsigned char fb[312 * 128];
static float snd[312 * 3];
static int ballx = -1, bally = -1, lastV = 0, inited = 0;
static int iOSC, iF, i4, iA, iB, iR, iBIG, iML, iMR, iSY, iVID, iBALL, iSND, iH[7], iV[9];
static long hs = 0; static double oL = 150, oR = 150;
static int iJ[8], iT5, iPATG, iNEG, iJF, iJG, iSV; static int fxPat = 0, fxNeg = 0; static double t5per = 0, t5acc = 0; static int t5 = 0;

__attribute__((export_name("fbptr"))) unsigned char *fbptr(void) { return fb; }
__attribute__((export_name("sndptr"))) float *sndptr(void) { return snd; }
__attribute__((export_name("ballx"))) int bx(void) { return ballx; }
__attribute__((export_name("bally"))) int by(void) { return bally; }

static void init(void) {
  iOSC = netidx("OSC"); iF = netidx("SW_FAST"); i4 = netidx("SW_4ANG"); iA = netidx("SW_AUTO");
  iB = netidx("BTN_SERVE"); iR = netidx("BTN_RESET"); iBIG = netidx("SW_BIG"); iML = netidx("MOV_L"); iMR = netidx("MOV_R");
  iSY = netidx("SYNC_n"); iVID = netidx("VIDEO"); iBALL = netidx("BALL"); iSND = netidx("SOUND");
  char b[4] = {'H', 0, 0, 0};
  for (int i = 0; i < 7; i++) { b[1] = '0' + i; iH[i] = netidx(b); }
  b[0] = 'V'; for (int i = 0; i < 9; i++) { b[1] = '0' + i; iV[i] = netidx(b); }
  const char *jn[8] = {"JHA", "JHB", "JHOFF", "JVA", "JVB", "JVOFF", "MSA", "MSB"};
  for (int i = 0; i < 8; i++) iJ[i] = netidx(jn[i]);
  iT5 = netidx("T555"); iPATG = netidx("PATG"); iNEG = netidx("NEG"); iJF = netidx("JFL"); iJG = netidx("JGL"); iSV = netidx("SYNCV_n"); if (!iSV) iSV = iSY;
  v[1] = 1; v[iR] = 1; v[iJ[2]] = 1; v[iJ[5]] = 1; inited = 1;
}

/* Effekt-Jumper: jh/jv -1 = kein Jumper, 0..3 = H3..H6 bzw. V2..V5; ms 0 aus, 1 NE555, 2 Treffer;
   pat/neg: Jumper "Muster an" / "Negativ"; f555 in Hz */
__attribute__((export_name("fx2"))) void fx2(int flash, int glitch) { if (!inited) init(); if (iJF) v[iJF] = flash != 0; if (iJG) v[iJG] = glitch != 0; }
__attribute__((export_name("fx"))) void fx(int jh, int jv, int ms, int pat, int neg, double f555) {
  if (!inited) init();
  v[iJ[0]] = jh >= 0 && (jh & 1); v[iJ[1]] = jh >= 0 && (jh >> 1 & 1); v[iJ[2]] = jh < 0;
  v[iJ[3]] = jv >= 0 && (jv & 1); v[iJ[4]] = jv >= 0 && (jv >> 1 & 1); v[iJ[5]] = jv < 0;
  v[iJ[6]] = ms & 1; v[iJ[7]] = ms >> 1 & 1; fxPat = pat; fxNeg = neg;
  t5per = f555 > 0 ? 2.0e6 / f555 / 2.0 : 0;   /* halbe Periode in Takten (2 MHz) */
}
/* padL/padR: Schlägerposition in Zeilen (RC-Zeit des Potis), sw: Bit0 schnell, Bit1 4 Winkel, Bit2 Auto,
   Bit3 kleine Schläger, Bit4 Aufschlag-Taster, Bit5 Reset-Taster; sens: Anschnibbel-Schwelle Zeilen/Bild */
__attribute__((export_name("frame"))) int frame(double padL, double padR, int sw, double sens) {
  if (!inited) init();
  v[iF] = sw & 1; v[i4] = (sw >> 1) & 1; v[iA] = (sw >> 2) & 1; v[iBIG] = (sw >> 3) & 1;
  v[iB] = (sw >> 4) & 1; v[iR] = (sw >> 5) & 1;
  double dl = padL - oL, dr = padR - oR; if (dl < 0) dl = -dl; if (dr < 0) dr = -dr;
  v[iML] = sens > 0 && dl >= sens; v[iMR] = sens > 0 && dr >= sens; oL = padL; oR = padR;
  potT[0] = (long)((padL + 22) * 256); potT[1] = (long)((padR + 22) * 256);
  ballx = -1; bally = -1; int done = 0, guard = 0;
  while (!done && guard++ < 200000) {
    if (t5per > 0 && (hs & 1) == 0) { t5acc += 1.0; if (t5acc >= t5per) { t5acc -= t5per; t5 ^= 1; v[iT5] = t5; } }
    v[iOSC] = hs & 1; htime = hs; settle(); hs++;
    if (!(hs & 1)) continue;
    int h = 0, vv = 0;
    for (int i = 0; i < 7; i++) h |= v[iH[i]] << i;
    for (int i = 0; i < 9; i++) vv |= v[iV[i]] << i;
    if (vv >= 312) vv = 311;
    /* Helligkeit: 0 Sync, 10 Schwarz, 200 Weiß, Muster +80 (begrenzt 250) */
    { int lum; if (!v[iSV]) lum = 0; else { int w = fxNeg ? v[iNEG] : v[iVID]; lum = 10 + (w ? 190 : 0) + (fxPat && v[iPATG] ? 80 : 0); if (lum > 250) lum = 250; }
      fb[vv * 128 + h] = (unsigned char)lum; }
    if (v[iBALL]) { ballx = h; if (bally < 0) bally = vv; }
    if (h == 0 || h == 43 || h == 86) { int k = vv * 3 + (h == 0 ? 0 : h == 43 ? 1 : 2); snd[k] = v[iSND] ? 1.f : 0.f; }
    if (lastV == 311 && vv == 0) done = 1;
    lastV = vv;
  }
  return guard;
}
