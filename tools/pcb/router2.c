/* 2-layer grid router, PathFinder (negotiated congestion).
   Input  (stdin-like file): see pcb_grid.py
   Output: per net the routed paths as node lists. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static int NX, NY, NN, NNET;
static int *tz, *tzp, *vz;    /* tz/tzp per node, vz per cell: -1 free, -2 blocked, else owner net */
static float *soft;
static int *nfix, **fix;
static float BEND = 0.8f;
static int *occ;              /* per node: number of nets using it */
static int *who;              /* last net using node */
static float STACK = 2.0f;
static int *fown;
static float *hist;
static int *nterm, **term;    /* terminals (cell idx) per net */
static int *ispwr, *nid;
static int **pathbuf, *plen, *pcap;   /* per net: concatenated paths, -1 separates */
static float *dist; static int *prev, *stamp, curstamp = 0;
static int *heap, hn; static float *hkey;
static float pres_fac = 0.5f, VIA = 28.0f;
static int hard = 0; static float VIAMUL = 4.0f;   /* Via-Minimierung: belegte Knoten tabu, Vias teurer */

#define CELL(n) ((n) % (NX*NY))
#define LAY(n)  ((n) / (NX*NY))

static void hpush(int n, float k) {
    int i = hn++; heap[i] = n; hkey[i] = k;
    while (i > 0) { int p = (i - 1) / 2; if (hkey[p] <= hkey[i]) break;
        int t = heap[p]; heap[p] = heap[i]; heap[i] = t; float f = hkey[p]; hkey[p] = hkey[i]; hkey[i] = f; i = p; }
}
static int hpop(float *k) {
    int r = heap[0]; *k = hkey[0]; hn--; heap[0] = heap[hn]; hkey[0] = hkey[hn];
    int i = 0; for (;;) { int l = 2 * i + 1, rr = l + 1, m = i;
        if (l < hn && hkey[l] < hkey[m]) m = l; if (rr < hn && hkey[rr] < hkey[m]) m = rr;
        if (m == i) break; int t = heap[m]; heap[m] = heap[i]; heap[i] = t; float f = hkey[m]; hkey[m] = hkey[i]; hkey[i] = f; i = m; }
    return r;
}
static void padd(int k, int v) {
    if (plen[k] >= pcap[k]) { pcap[k] = pcap[k] * 2 + 64; pathbuf[k] = realloc(pathbuf[k], pcap[k] * sizeof(int)); }
    pathbuf[k][plen[k]++] = v;
}
static float ncost(int n, int k) {
    float b = 1.0f + hist[n];
    return b * (1.0f + pres_fac * occ[n]);
}
static char *intree; static int *istarget;
/* route net k; returns number of failed connections */
static int route_net(int k) {
    int fails = 0, nt = nterm[k];
    if (nt < 2 && !nfix[k]) return 0;
    plen[k] = 0;
    static int *tree = 0; static int tcap = 0; int tn = 0;
    if (!tree) { tcap = 1 << 16; tree = malloc(tcap * sizeof(int)); }
    int *done = calloc(nt, sizeof(int));
    #define TADD(x) do { if (!intree[x]) { intree[x] = 1; if (tn >= tcap) { tcap *= 2; tree = realloc(tree, tcap * sizeof(int)); } tree[tn++] = x; } } while (0)
    int t0 = 1;
    if (nfix[k]) { for (int q = 0; q < nfix[k]; q++) TADD(fix[k][q]); t0 = 0; }
    else { TADD(term[k][0]); TADD(term[k][0] + NX * NY); done[0] = 1; }
    int rem = 0;   /* Anschlüsse, die schon am festen Baum liegen (inkrementelles Routen), gelten als verbunden */
    for (int t = t0; t < nt; t++) { int tc = term[k][t]; if (intree[tc] || intree[tc + NX * NY]) done[t] = 1; }
    for (int t = 0; t < nt; t++) if (!done[t]) rem++;
    for (int t = t0; t < nt; t++) istarget[term[k][t]] = t + 1;
    for (int c = 0; c < rem; c++) {
        curstamp++; hn = 0;
        for (int i = 0; i < tn; i++) { int n = tree[i]; stamp[n] = curstamp; dist[n] = 0; prev[n] = -1; hpush(n, 0); }
        int found = -1; float key;
        while (hn) {
            int n = hpop(&key); if (key > dist[n]) continue;
            int cell = CELL(n), l = LAY(n);
            if (istarget[cell] && !done[istarget[cell] - 1] && !intree[n]) { found = n; break; }
            int i = cell % NX, j = cell / NX;
            int nb[5], nm = 0; float bc[5];
            if (i > 0)      { nb[nm] = n - 1;  bc[nm++] = l == 0 ? 1.0f : 1.6f; }
            if (i < NX - 1) { nb[nm] = n + 1;  bc[nm++] = l == 0 ? 1.0f : 1.6f; }
            if (j > 0)      { nb[nm] = n - NX; bc[nm++] = l == 1 ? 1.0f : 1.6f; }
            if (j < NY - 1) { nb[nm] = n + NX; bc[nm++] = l == 1 ? 1.0f : 1.6f; }
            if (((i + j) & 1) == 0 && (vz[cell] == -1 || vz[cell] == nid[k])) { nb[nm] = l ? n - NX * NY : n + NX * NY; bc[nm++] = hard ? VIA * VIAMUL : VIA; }
            int pv = prev[n]; int pd = (pv >= 0 && LAY(pv) == l) ? n - pv : 0;
            int *own = ispwr[k] ? tzp : tz;
            for (int q = 0; q < nm; q++) {
                int m = nb[q], mc = CELL(m);
                if (own[m] != -1 && own[m] != nid[k]) continue;
                if (hard && occ[m] > 0) continue;
                float b = bc[q] + soft[mc];
                { int o = m < NX * NY ? m + NX * NY : m - NX * NY; if ((occ[o] > 0 && who[o] != k) || (fown[o] >= 0 && fown[o] != k)) b += STACK; }
                if (pd && LAY(m) == l && (m - n) != pd) b += BEND;
                float d = dist[n] + b * ncost(m, k);
                if (stamp[m] != curstamp || d < dist[m]) { stamp[m] = curstamp; dist[m] = d; prev[m] = n; hpush(m, d); }
            }
        }
        if (found < 0) { fails++; break; }
        int tc = CELL(found); done[istarget[tc] - 1] = 1;
        /* Pfad zurückverfolgen */
        int n = found; padd(k, -1);
        while (n >= 0) { padd(k, n); TADD(n); n = prev[n]; }
        TADD(tc); TADD(tc + NX * NY);
    }
    for (int i = 0; i < tn; i++) intree[tree[i]] = 0;
    for (int t = 0; t < nt; t++) istarget[term[k][t]] = 0;
    free(done);
    return fails;
}
static void occ_net(int k, int s) {  /* add/remove occupancy of net k (unique nodes) */
    static char *mark = 0; if (!mark) mark = calloc(NN, 1);
    for (int i = 0; i < plen[k]; i++) { int n = pathbuf[k][i]; if (n >= 0 && !mark[n]) { mark[n] = 1; occ[n] += s; if (s > 0) who[n] = k; } }
    for (int i = 0; i < plen[k]; i++) { int n = pathbuf[k][i]; if (n >= 0) mark[n] = 0; }
}
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); int maxit = argc > 3 ? atoi(argv[3]) : 200;
    if (fscanf(f, "%d %d %d", &NX, &NY, &NNET) != 3) return 1;
    NN = 2 * NX * NY;
    tz = malloc(NN * sizeof(int)); tzp = malloc(NN * sizeof(int)); vz = malloc(NX * NY * sizeof(int)); soft = malloc(NX * NY * sizeof(float));
    for (int i = 0; i < NN; i++) if (fscanf(f, "%d", &tz[i]) != 1) return 2;
    for (int i = 0; i < NN; i++) if (fscanf(f, "%d", &tzp[i]) != 1) return 2;
    for (int i = 0; i < NX * NY; i++) if (fscanf(f, "%d", &vz[i]) != 1) return 3;
    for (int i = 0; i < NX * NY; i++) if (fscanf(f, "%f", &soft[i]) != 1) return 3;
    nterm = calloc(NNET, sizeof(int)); term = calloc(NNET, sizeof(int *)); ispwr = calloc(NNET, sizeof(int)); nid = calloc(NNET, sizeof(int)); nfix = calloc(NNET, sizeof(int)); fix = calloc(NNET, sizeof(int *));
    for (int k = 0; k < NNET; k++) {
        int id, p, n; if (fscanf(f, "%d %d %d", &id, &p, &n) != 3) return 4;
        ispwr[k] = p; nid[k] = id; nterm[k] = n; term[k] = malloc(n * sizeof(int));
        for (int t = 0; t < n; t++) if (fscanf(f, "%d", &term[k][t]) != 1) return 5;
        if (fscanf(f, "%d", &nfix[k]) != 1) return 6; fix[k] = malloc((nfix[k] + 1) * sizeof(int));
        for (int t = 0; t < nfix[k]; t++) if (fscanf(f, "%d", &fix[k][t]) != 1) return 7;
    }
    fclose(f);
    occ = calloc(NN, sizeof(int)); who = calloc(NN, sizeof(int));
    fown = malloc(NN * sizeof(int)); for (int i = 0; i < NN; i++) fown[i] = -1;
    for (int k = 0; k < NNET; k++) for (int t = 0; t < nfix[k]; t++) fown[fix[k][t]] = k; hist = calloc(NN, sizeof(float));
    dist = malloc(NN * sizeof(float)); prev = malloc(NN * sizeof(int)); stamp = calloc(NN, sizeof(int));
    heap = malloc(NN * 6 * sizeof(int)); hkey = malloc(NN * 6 * sizeof(float));
    intree = calloc(NN, 1); istarget = calloc(NX * NY, sizeof(int));
    pathbuf = calloc(NNET, sizeof(int *)); plen = calloc(NNET, sizeof(int)); pcap = calloc(NNET, sizeof(int));
    int best = 1 << 30; int *nfail = calloc(NNET, sizeof(int));
    for (int it = 0; it < maxit; it++) {
        int fails = 0;
        for (int k = 0; k < NNET; k++) {
            /* nur Netze mit Konflikt neu routen (nach der ersten Runde) */
            if (it > 0 && (it % 4) && !nfail[k]) { int bad = 0;
                for (int i = 0; i < plen[k] && !bad; i++) { int n = pathbuf[k][i]; if (n >= 0 && occ[n] > 1) bad = 1; }
                if (!bad && plen[k] > 0) continue; }
            occ_net(k, -1);
            nfail[k] = route_net(k); fails += nfail[k];
            occ_net(k, +1);
        }
        fails = 0; for (int q = 0; q < NNET; q++) fails += nfail[q];
        int over = 0; for (int n = 0; n < NN; n++) if (occ[n] > 1) { over++; hist[n] += 0.4f * (occ[n] - 1); }
        fprintf(stderr, "it %d overused %d fails %d pres %.2f\n", it, over, fails, pres_fac);
        pres_fac *= 1.2f; if (pres_fac > 1000) pres_fac = 1000;
        if (over == 0 && fails == 0) break;
        if (over < best) best = over;
    }
    /* Reparatur: bleiben wenige Konflikte, betroffene Netze einzeln mit belegten Knoten als Sperre neu legen */
    for (int r = 0; r < 12; r++) {
        int over = 0; for (int n = 0; n < NN; n++) if (occ[n] > 1) over++;
        if (!over) break;
        int fixed_ = 0;
        for (int k = 0; k < NNET; k++) {
            int bad = 0; for (int i = 0; i < plen[k] && !bad; i++) { int n = pathbuf[k][i]; if (n >= 0 && occ[n] > 1) bad = 1; }
            if (!bad) continue;
            int *save = malloc(plen[k] * sizeof(int)); int sl = plen[k]; memcpy(save, pathbuf[k], sl * sizeof(int));
            occ_net(k, -1); float vm = VIAMUL; VIAMUL = 1.0f; hard = 1; int fl = route_net(k); hard = 0; VIAMUL = vm;
            if (fl) { plen[k] = sl; memcpy(pathbuf[k], save, sl * sizeof(int)); } else { fixed_++; nfail[k] = 0; }
            occ_net(k, +1); free(save);
        }
        fprintf(stderr, "repair %d: Konfliktknoten %d, neu gelegt %d\n", r, over, fixed_);
    }
    /* Reparatur 2: um einen Konfliktknoten alle Netze im Fenster herausreißen, in zufälliger Reihenfolge hart neu legen */
    srand(12345);
    for (int att = 0; att < 2400; att++) {   /* v20: reihum über alle Konfliktknoten, größere Fenster */
        int cl[4096], nc = 0; for (int n = 0; n < NN && nc < 4096; n++) if (occ[n] > 1) cl[nc++] = n;
        if (!nc) break;
        int cn = cl[(att / 10) % nc];
        int rad = 3 + (att % 10) * 3, cx = CELL(cn) % NX, cy = CELL(cn) / NX;
        int ids[256], ni = 0;
        for (int k = 0; k < NNET && ni < 256; k++) {
            if (ispwr[k]) continue; int hit = 0;
            for (int i = 0; i < plen[k] && !hit; i++) { int n = pathbuf[k][i]; if (n < 0) continue;
                int x = CELL(n) % NX, y = CELL(n) / NX; if (abs(x - cx) <= rad && abs(y - cy) <= rad) hit = 1; }
            if (hit) ids[ni++] = k;
        }
        for (int q = ni - 1; q > 0; q--) { int j2 = rand() % (q + 1); int t = ids[q]; ids[q] = ids[j2]; ids[j2] = t; }
        int *sl = malloc(ni * sizeof(int)); int **sv = malloc(ni * sizeof(int *));
        for (int q = 0; q < ni; q++) { int k = ids[q]; sl[q] = plen[k]; sv[q] = malloc((plen[k] + 1) * sizeof(int)); memcpy(sv[q], pathbuf[k], plen[k] * sizeof(int)); occ_net(k, -1); }
        int done_ = 0; hard = 1; float vm = VIAMUL; VIAMUL = 1.0f;
        for (; done_ < ni; done_++) { int k = ids[done_]; if (route_net(k)) break; occ_net(k, +1); }
        hard = 0; VIAMUL = vm;
        int ok = done_ == ni;
        if (!ok) {
            for (int q = 0; q < done_; q++) occ_net(ids[q], -1);
            for (int q = 0; q < ni; q++) { int k = ids[q]; plen[k] = sl[q]; memcpy(pathbuf[k], sv[q], sl[q] * sizeof(int)); occ_net(k, +1); }
        }
        for (int q = 0; q < ni; q++) free(sv[q]); free(sv); free(sl);
        if (ok) fprintf(stderr, "repair2 %d: Fenster %d, %d Netze neu gelegt\n", att, rad, ni);
    }
    { int over = 0; for (int n = 0; n < NN; n++) if (occ[n] > 1) over++; fprintf(stderr, "repair2 Ende: Konfliktknoten %d\n", over); }
    /* Nachoptimierung: Netz für Netz mit teuren Vias neu legen, nur übernehmen wenn konfliktfrei und weniger Vias */
    int rounds = argc > 4 ? atoi(argv[4]) : 0;
    for (int r = 0; r < rounds; r++) {
        int gain = 0, tot = 0;
        for (int k = 0; k < NNET; k++) {
            if (ispwr[k] || plen[k] == 0) continue;
            int ov = 0, ol = 0; for (int i = 1; i < plen[k]; i++) { int a = pathbuf[k][i - 1], b = pathbuf[k][i]; if (a >= 0 && b >= 0) { ol++; if (CELL(a) == CELL(b)) ov++; } }
            tot += ov; if (ov == 0 && r > 0) continue;
            int *save = malloc(plen[k] * sizeof(int)); int sl = plen[k]; memcpy(save, pathbuf[k], sl * sizeof(int));
            occ_net(k, -1); hard = 1; int fl = route_net(k); hard = 0;
            int nv = 0, nl = 0; for (int i = 1; i < plen[k]; i++) { int a = pathbuf[k][i - 1], b = pathbuf[k][i]; if (a >= 0 && b >= 0) { nl++; if (CELL(a) == CELL(b)) nv++; } }
            if (fl || nv > ov || (nv == ov && nl > ol * 1.0)) { plen[k] = sl; memcpy(pathbuf[k], save, sl * sizeof(int)); }
            else gain += ov - nv;
            occ_net(k, +1); free(save);
        }
        fprintf(stderr, "viaopt %d: Vias vorher %d, gespart %d\n", r, tot, gain);
        if (!gain) break;
    }
    for (int k = 0; k < NNET; k++) if (nfail[k]) fprintf(stderr, "FAILNET %d %d\n", k, nid[k]);   /* FAILNET */
    { int cnt = 0; for (int n = 0; n < NN && cnt < 60; n++) if (occ[n] > 1) { fprintf(stderr, "OVERNODE %d %d %d\n", CELL(n) % NX, CELL(n) / NX, LAY(n)); cnt++; } }
    FILE *o = fopen(argv[2], "w");
    for (int k = 0; k < NNET; k++) {
        fprintf(o, "N %d\n", k);
        for (int i = 0; i < plen[k]; i++) { int n = pathbuf[k][i];
            if (n < 0) { if (i) fprintf(o, "\n"); fprintf(o, "P"); } else fprintf(o, " %d", n); }
        if (plen[k]) fprintf(o, "\n");
    }
    fclose(o);
    return 0;
}
