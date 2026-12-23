/* Schnelle Kerne für die Strömungssimulationen in effekte.py (wird beim ersten Aufruf mit cc übersetzt).
   Felder liegen als float [x][y][z]: x nach rechts, y Höhe, z zum Betrachter hin. Einheit: Zellen. */
#include <math.h>
#include <stdlib.h>
#define KL(a, lo, hi) ((a) < (lo) ? (lo) : (a) > (hi) ? (hi) : (a))
static inline float tri(const float *f, int nx, int ny, int nz, float x, float y, float z) {
  x = KL(x, 0.f, nx - 1.001f); y = KL(y, 0.f, ny - 1.001f); z = KL(z, 0.f, nz - 1.001f);
  int i = (int)x, j = (int)y, k = (int)z; float a = x - i, b = y - j, c = z - k; long s = ny * (long)nz; const float *p = f + i * s + j * (long)nz + k;
  float p00 = p[0] + (p[1] - p[0]) * c, p01 = p[nz] + (p[nz + 1] - p[nz]) * c, p10 = p[s] + (p[s + 1] - p[s]) * c, p11 = p[s + nz] + (p[s + nz + 1] - p[s + nz]) * c;
  float q0 = p00 + (p01 - p00) * b, q1 = p10 + (p11 - p10) * b; return q0 + (q1 - q0) * a;
}
/* Rauschwürfel (Kante n = Zweierpotenz), nach allen Seiten fortgesetzt */
static inline float triw(const float *f, int n, float x, float y, float z) {
  float fx = floorf(x), fy = floorf(y), fz = floorf(z); int m = n - 1, i = (int)fx & m, j = (int)fy & m, k = (int)fz & m, i1 = (i + 1) & m, j1 = (j + 1) & m, k1 = (k + 1) & m; float a = x - fx, b = y - fy, c = z - fz;
#define F(i, j, k) f[((long)(i) * n + (j)) * n + (k)]
  float p00 = F(i, j, k) + (F(i, j, k1) - F(i, j, k)) * c, p01 = F(i, j1, k) + (F(i, j1, k1) - F(i, j1, k)) * c, p10 = F(i1, j, k) + (F(i1, j, k1) - F(i1, j, k)) * c, p11 = F(i1, j1, k) + (F(i1, j1, k1) - F(i1, j1, k)) * c;
  float q0 = p00 + (p01 - p00) * b, q1 = p10 + (p11 - p10) * b; return q0 + (q1 - q0) * a;
}
/* Felder mit der Strömung tragen (zurückverfolgt, zweiter Ordnung) */
void advekt(int nx, int ny, int nz, const float *u, const float *v, const float *w, float dt, int nf, const float **in, float **out) {
  long q = 0;
  for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) for (int k = 0; k < nz; k++, q++) {
    float hx = i - .5f * dt * u[q], hy = j - .5f * dt * v[q], hz = k - .5f * dt * w[q];
    float x = i - dt * tri(u, nx, ny, nz, hx, hy, hz), y = j - dt * tri(v, nx, ny, nz, hx, hy, hz), z = k - dt * tri(w, nx, ny, nz, hx, hy, hz);
    for (int f = 0; f < nf; f++) out[f][q] = tri(in[f], nx, ny, nz, x, y, z);
  }
}
/* Wirbelverstärkung: gibt den kleinen Wirbeln die Kraft zurück, die das grobe Gitter ihnen nimmt */
void wirbelkraft(int nx, int ny, int nz, float *u, float *v, float *w, float eps, float *o /* 4 Felder Platz */) {
  long s = ny * (long)nz, N = nx * s; float *ox = o, *oy = o + N, *oz = o + 2 * N, *b = o + 3 * N;
  for (long q = 0; q < 4 * N; q++) o[q] = 0;
  for (int i = 1; i < nx - 1; i++) for (int j = 1; j < ny - 1; j++) for (int k = 1; k < nz - 1; k++) { long q = i * s + j * (long)nz + k;
    ox[q] = .5f * ((w[q + nz] - w[q - nz]) - (v[q + 1] - v[q - 1])); oy[q] = .5f * ((u[q + 1] - u[q - 1]) - (w[q + s] - w[q - s])); oz[q] = .5f * ((v[q + s] - v[q - s]) - (u[q + nz] - u[q - nz])); b[q] = sqrtf(ox[q] * ox[q] + oy[q] * oy[q] + oz[q] * oz[q]); }
  for (int i = 2; i < nx - 2; i++) for (int j = 2; j < ny - 2; j++) for (int k = 2; k < nz - 2; k++) { long q = i * s + j * (long)nz + k;
    float gx = b[q + s] - b[q - s], gy = b[q + nz] - b[q - nz], gz = b[q + 1] - b[q - 1], l = sqrtf(gx * gx + gy * gy + gz * gz) + 1e-5f; gx /= l; gy /= l; gz /= l;
    u[q] += eps * (gy * oz[q] - gz * oy[q]); v[q] += eps * (gz * ox[q] - gx * oz[q]); w[q] += eps * (gx * oy[q] - gy * ox[q]); }
}
/* Optische Tiefe zum Licht hin, Schicht für Schicht von oben (ly > 0) */
void lichttiefe(int nx, int ny, int nz, const float *d, float lx, float ly, float lz, float *t) {
  float dx = lx / ly, dz = lz / ly, l = 1.f / ly; long s = ny * (long)nz;
  for (int j = ny - 1; j >= 0; j--) for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++) { long q = i * s + j * (long)nz + k; float e = 0;
    if (j < ny - 1) { float x = i + dx, z = k + dz; if (x >= 0 && z >= 0 && x < nx - 1 && z < nz - 1) { int a = (int)x, c = (int)z; float fa = x - a, fc = z - c; long r = a * s + (j + 1) * (long)nz + c;
      float t0 = (t[r] + d[r] * l) * (1 - fc) + (t[r + 1] + d[r + 1] * l) * fc, t1 = (t[r + s] + d[r + s] * l) * (1 - fc) + (t[r + s + 1] + d[r + s + 1] * l) * fc; e = t0 + (t1 - t0) * fa; } }
    t[q] = e; }
}
/* Strahlen durch die Wolke. P: Kennwerte (siehe effekte.py male). Ergebnis je Bildpunkt: rgb linear vormultipliziert, Deckung, Leuchten allein (rgb) */
void marsch(int nx, int ny, int nz, const float *d, const float *T, const float *tau, const float *amb, const float *glueh, const float **C, float mischung, int nn, const float *R, const float *lut, const float *P, int B, int H, float *aus) {
  float zpp = P[0], ox = P[1], oz = P[2], ax = P[3], ay = P[4], cp = P[5], sp = P[6], ds = P[7], dicht = P[8], frass = P[9], f1 = P[10], tz = P[11], leucht = P[12], tdicht = P[13], tab = P[14], tief = P[15], weich = P[16]; const float *alb = P + 20, *so = P + 23, *hi = P + 26, *gl = P + 29;
  for (int py = 0; py < H; py++) for (int px = 0; px < B; px++) {
    float X = ((px + .5f) / B - ax) * B * zpp, Y = ((H - py - .5f) / H - ay) * H * zpp, tr = 1, r[3] = {0, 0, 0}, e[3] = {0, 0, 0}; float jit = ((px * 7 + py * 13) % 16) / 16.f * ds;
    for (float s = -tief + jit; s < tief; s += ds) {
      float y = Y * cp - s * sp, z = -Y * sp - s * cp; if (y < 0) break; if (y >= ny - 1) continue;
      float x = X + ox, zz = z + oz; if (x < 0 || x > nx - 1 || zz < 0 || zz > nz - 1) continue;
      float d0 = tri(d, nx, ny, nz, x, y, zz), T0 = T ? tri(T, nx, ny, nz, x, y, zz) : 0; if (d0 < .004f && T0 < .06f) continue;
      float n = 0; for (int c = 0; c < 2; c++) { float g = c ? mischung : 1 - mischung; if (g < .02f) continue; const float **K = C + c * 3; float a = tri(K[0], nx, ny, nz, x, y, zz) * f1, b = tri(K[1], nx, ny, nz, x, y, zz) * f1, q = tri(K[2], nx, ny, nz, x, y, zz) * f1;
        n += g * (.55f * triw(R, nn, a, b, q) + .29f * triw(R, nn, a * 2.13f + 11, b * 2.13f, q * 2.13f + 5) + .16f * triw(R, nn, a * 4.4f, b * 4.4f + 7, q * 4.4f)); }
      float k = frass * (1 - n), dd = d0 > k * weich ? (d0 - k * weich) / (1 - k * weich + 1e-4f) : 0, Tt = T0 * (1 + tz * (n - .5f) * 2);
      if (dd <= 0 && Tt < .06f) continue;
      float sm = dd * dicht * ds, fe = Tt > tab ? (Tt - tab) * tdicht * ds : 0, a = 1 - expf(-sm - fe);
      float su = expf(-tri(tau, nx, ny, nz, x, y, zz)), am = tri(amb, nx, ny, nz, x, y, zz), gw = glueh ? tri(glueh, nx, ny, nz, x, y, zz) : 0;
      float an = sm / (sm + fe + 1e-6f); int li = (int)(KL(Tt, 0.f, 1.f) * 255); const float *L = lut + li * 3;
      for (int c = 0; c < 3; c++) { float w = alb[c] * (so[c] * su + hi[c] * am + gl[c] * gw) * a * an * tr, f = L[c] * leucht * (a * (1 - an) + .25f * a * an) * tr; r[c] += w + f; e[c] += f; }
      tr *= 1 - a; if (tr < .01f) break;
    }
    float *o = aus + ((long)py * B + px) * 7; for (int c = 0; c < 3; c++) { o[c] = r[c]; o[4 + c] = e[c]; } o[3] = 1 - tr;
  }
}
