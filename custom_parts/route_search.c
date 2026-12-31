// Shortest square-cornered route on the wiring grid. Built and called by wiring.py.
// A node is a corner: the cell and the direction the cable arrived in. From each one it runs straight every other way,
// and may turn again only after enough length for two bends.
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float f, g; int s; } Item;
static Item *H; static int hn, hc;
static void push(float f, float g, int s) {
  if (hn == hc) { hc = hc ? hc*2 : 1 << 16; H = realloc(H, hc*sizeof(Item)); }
  int i = hn++; while (i && H[(i-1)/2].f > f) { H[i] = H[(i-1)/2]; i = (i-1)/2; } H[i] = (Item){f, g, s};
}
static Item pop(void) {
  Item r = H[0], x = H[--hn]; int i = 0;
  for (;;) { int c = 2*i+1; if (c >= hn) break; if (c+1 < hn && H[c+1].f < H[c].f) c++; if (H[c].f >= x.f) break; H[i] = H[c]; i = c; }
  H[i] = x; return r;
}
// cost: per cell. a, b: start and end cells; da: direction out of the start; db: direction arriving at the end.
// Returns the number of corners put in out (start side first), or -1.
int route(const float *cost, int nx, int ny, int nz, int a, int b, int da, int db, int mid, int end, float turn, float low, int *out, float *total) {
  int n = nx*ny*nz, st[6] = {1, -1, nx, -nx, nx*ny, -nx*ny}; float *G = malloc(sizeof(float)*(n*6L+1)); int *C = malloc(sizeof(int)*(n*6L+1));
  for (long i = 0; i <= n*6L; i++) G[i] = 1e18f; hn = 0; int E = n*6, bx = b%nx, by = b/nx%ny, bz = b/(nx*ny), s = -1, got = -1;
  for (;;) {
    int c0 = s < 0 ? a : s/6; float g0 = s < 0 ? 0 : G[s];
    for (int d = 0; d < 6; d++) {
      if (s < 0 ? d != da : d/2 == s%6/2) continue;
      int x = c0%nx, y = c0/nx%ny, z = c0/(nx*ny), q = c0; float g = g0;
      for (int k = 1;; k++) {
        if (d == 0) x++; else if (d == 1) x--; else if (d == 2) y++; else if (d == 3) y--; else if (d == 4) z++; else z--;
        if (x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz) break;
        q += st[d]; g += cost[q]; if (g > 1500) break;
        if (q == b && d == db && k >= (s < 0 ? 1 : end) && g < G[E]) { G[E] = g; C[E] = s; push(g, g, E); }
        if (k >= (s < 0 ? end : mid)) { int t = q*6+d; float h = g+turn; if (h < G[t]) { G[t] = h; C[t] = s; push(h + low*(abs(x-bx)+abs(y-by)+abs(z-bz)), h, t); } }
      }
    }
    int more = 0; while (hn) { Item i = pop(); if (i.g <= G[i.s]) { s = i.s; more = 1; break; } }
    if (!more) break; if (s == E) { got = 0; break; }
  }
  if (got == 0) { int m = 0; for (int t = C[E]; t >= 0; t = C[t]) m++; got = m; for (int t = C[E]; t >= 0; t = C[t]) out[--m] = t/6; *total = G[E]; }
  free(G); free(C); return got;
}
