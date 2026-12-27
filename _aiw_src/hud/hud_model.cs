// real models as reliefs in the console: every triangle is drawn into the height map with its own smooth normals and its picture
using System;
using System.Collections.Generic;
using System.IO;

public class Mesh
{
    public List<int> tw = new List<int>(), th = new List<int>(); public List<byte[]> px = new List<byte[]>(); public int[] tex, fl; public float[] d;     // d: 8 numbers a corner, 24 a triangle
    public double[] lo = { 1e9, 1e9, 1e9 }, hi = { -1e9, -1e9, -1e9 };
    static Dictionary<string, Mesh> had = new Dictionary<string, Mesh>();
    public static Mesh Load(string path)
    {
        Mesh m; if (had.TryGetValue(path, out m)) return m; m = new Mesh(); BinaryReader r = new BinaryReader(File.OpenRead(path)); r.ReadInt32(); int n = r.ReadInt32();
        for (int i = 0; i < n; i++) { int w = r.ReadInt32(), h = r.ReadInt32(); m.tw.Add(w); m.th.Add(h); m.px.Add(r.ReadBytes(w * h * 4)); }
        n = r.ReadInt32(); m.tex = new int[n]; m.fl = new int[n]; m.d = new float[24 * n];
        for (int i = 0; i < n; i++)
        {
            m.tex[i] = r.ReadInt32(); m.fl[i] = r.ReadInt32(); for (int k = 0; k < 24; k++) m.d[24 * i + k] = r.ReadSingle();
            for (int c = 0; c < 3; c++) for (int a = 0; a < 3; a++) { double q = m.d[24 * i + 8 * c + a]; if (q < m.lo[a]) m.lo[a] = q; if (q > m.hi[a]) m.hi[a] = q; }
        }
        r.Close(); had[path] = m; return m;
    }
}

public class Pose                                       // how a model is put into the console
{
    public double yaw, pitch, roll, scale = 1, x, y, z, deep = 1; public bool flip; public int carve = 0;      // carve 0: its own colours; > 0: cut from this material; -1: stone, gold and lapis by the colours of its picture
    public double ox, oy, oz;                           // the point of the model that comes to x, y
    public double y0 = -1e9, y1 = 1e9, x0 = -1e9, x1 = 1e9;     // cut off outside
    public double detail = 1; public Func<V, int> pick; public Func<double, double, bool> clip; public Func<V, V> glow; public double soft;       // glow: which colours of its picture shine, and how much; soft: 1 = its edges are not worn bright and it mirrors Look.glint
    public Pose(double sx, double sy, double sz, double sc) { x = sx; y = sy; z = sz; scale = sc; }
}

public static class Relief
{
    public static void Put(Canvas c, Mesh m, Pose p)
    {
        int n = c.z.Length; if (c.nx == null) { c.nx = new float[n]; c.ny = new float[n]; c.tx = new int[n]; for (int i = 0; i < n; i++) c.nx[i] = float.NaN; }
        if (p.glow != null && c.em == null) c.em = new float[4 * n]; double cy = Math.Cos(p.yaw * Math.PI / 180), sy = Math.Sin(p.yaw * Math.PI / 180), cp = Math.Cos(p.pitch * Math.PI / 180), sp = Math.Sin(p.pitch * Math.PI / 180), cr = Math.Cos(p.roll * Math.PI / 180), sr = Math.Sin(p.roll * Math.PI / 180);
        double[] X = new double[3], Y = new double[3], Z = new double[3], U = new double[3], W = new double[3], A = new double[3], B = new double[3], C = new double[3];
        for (int t = 0; t < m.tex.Length; t++)
        {
            for (int k = 0; k < 3; k++)
            {
                int o = 24 * t + 8 * k; double ax, ay, az; Turn(m.d[o] - p.ox, m.d[o + 1] - p.oy, m.d[o + 2] - p.oz, cy, sy, cp, sp, cr, sr, p.flip, out ax, out ay, out az);
                X[k] = p.x + ax * p.scale; Y[k] = p.y + ay * p.scale; Z[k] = p.z + az * p.scale * p.deep; Turn(m.d[o + 3], m.d[o + 4], m.d[o + 5], cy, sy, cp, sp, cr, sr, p.flip, out ax, out ay, out az); A[k] = ax; B[k] = ay; C[k] = az; U[k] = m.d[o + 6]; W[k] = m.d[o + 7];
            }
            double den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2]); if (Math.Abs(den) < 1e-9) continue; bool both = (m.fl[t] & 1) != 0; if (((den < 0) != p.flip) && !both) continue;
            double xa = Math.Max(p.x0, Math.Min(X[0], Math.Min(X[1], X[2]))), xb = Math.Min(p.x1, Math.Max(X[0], Math.Max(X[1], X[2]))), ya = Math.Max(p.y0, Math.Min(Y[0], Math.Min(Y[1], Y[2]))), yb = Math.Min(p.y1, Math.Max(Y[0], Math.Max(Y[1], Y[2])));
            int i0 = Math.Max(0, (int)Math.Floor((xa - c.X0) * c.S)), i1 = Math.Min(c.w, (int)Math.Ceiling((xb - c.X0) * c.S)), j0 = Math.Max(0, (int)Math.Floor((c.Y0 + c.H - yb) * c.S)), j1 = Math.Min(c.h, (int)Math.Ceiling((c.Y0 + c.H - ya) * c.S));
            int tw = m.tw[m.tex[t]], th = m.th[m.tex[t]]; byte[] px = m.px[m.tex[t]]; bool cut = (m.fl[t] & 2) != 0;
            for (int j = j0; j < j1; j++) for (int i = i0; i < i1; i++)
                {
                    double x = c.X0 + (i + .5) / c.S, y = c.Y0 + c.H - (j + .5) / c.S, a = ((Y[1] - Y[2]) * (x - X[2]) + (X[2] - X[1]) * (y - Y[2])) / den, b = ((Y[2] - Y[0]) * (x - X[2]) + (X[0] - X[2]) * (y - Y[2])) / den, g = 1 - a - b; if (a < 0 || b < 0 || g < 0) continue;
                    double zz = a * Z[0] + b * Z[1] + g * Z[2]; int o = j * c.w + i; if (zz <= c.z[o]) continue; if (p.clip != null && !p.clip(x, y)) continue;
                    double tu = a * U[0] + b * U[1] + g * U[2], tv = a * W[0] + b * W[1] + g * W[2]; double r0, g0, b0, a0; Sample(px, tw, th, tu, tv, out r0, out g0, out b0, out a0); if (cut && a0 < 128) continue;
                    V N = new V(a * A[0] + b * A[1] + g * A[2], a * B[0] + b * B[1] + g * B[2], a * C[0] + b * C[1] + g * C[2]).Unit(); if (N.z < 0) N = N * -1; if (N.z < .12) N = new V(N.x, N.y, .12).Unit();
                    c.z[o] = (float)zz; c.nx[o] = (float)N.x; c.ny[o] = (float)N.y; c.u[o] = (float)x; c.v[o] = (float)y; c.s[o] = .3f; c.tx[o] = (1 << 24) | ((int)r0 << 16) | ((int)g0 << 8) | (int)b0;
                    int mt = T.MODEL; V col = new V(r0 / 255, g0 / 255, b0 / 255); if (p.pick != null) mt = p.pick(col); else if (p.carve > 0) mt = p.carve; else if (p.carve < 0) mt = Kind(col); c.m[o] = (byte)mt;
                    if (c.em != null) { V e = p.glow != null ? p.glow(col) : new V(0, 0, 0); c.em[4 * o] = (float)e.x; c.em[4 * o + 1] = (float)e.y; c.em[4 * o + 2] = (float)e.z; c.em[4 * o + 3] = (float)p.soft; }
                }
        }
    }
    // the parts of a model that are light and nothing else: they are added to what stands behind them; a colour takes their place when tint is given
    public static void Veil(Canvas c, Mesh m, Pose p, double k, Func<V, V> tint)
    {
        if (c.em == null) c.em = new float[4 * c.z.Length]; double cy = Math.Cos(p.yaw * Math.PI / 180), sy = Math.Sin(p.yaw * Math.PI / 180), cp = Math.Cos(p.pitch * Math.PI / 180), sp = Math.Sin(p.pitch * Math.PI / 180), cr = Math.Cos(p.roll * Math.PI / 180), sr = Math.Sin(p.roll * Math.PI / 180); double[] X = new double[3], Y = new double[3], Z = new double[3];
        for (int t = 0; t < m.tex.Length; t++)
        {
            for (int q = 0; q < 3; q++) { int o = 24 * t + 8 * q; double ax, ay, az; Turn(m.d[o] - p.ox, m.d[o + 1] - p.oy, m.d[o + 2] - p.oz, cy, sy, cp, sp, cr, sr, p.flip, out ax, out ay, out az); X[q] = p.x + ax * p.scale; Y[q] = p.y + ay * p.scale; Z[q] = p.z + az * p.scale * p.deep; }
            double den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2]); if (Math.Abs(den) < 1e-9) continue; if (((den < 0) != p.flip) && (m.fl[t] & 1) == 0) continue;
            int i0 = Math.Max(0, (int)Math.Floor((Math.Min(X[0], Math.Min(X[1], X[2])) - c.X0) * c.S)), i1 = Math.Min(c.w, (int)Math.Ceiling((Math.Max(X[0], Math.Max(X[1], X[2])) - c.X0) * c.S)), j0 = Math.Max(0, (int)Math.Floor((c.Y0 + c.H - Math.Max(Y[0], Math.Max(Y[1], Y[2]))) * c.S)), j1 = Math.Min(c.h, (int)Math.Ceiling((c.Y0 + c.H - Math.Min(Y[0], Math.Min(Y[1], Y[2]))) * c.S)); int tw = m.tw[m.tex[t]], th = m.th[m.tex[t]]; byte[] px = m.px[m.tex[t]]; int w0 = 24 * t;
            for (int j = j0; j < j1; j++) for (int i = i0; i < i1; i++)
                {
                    double x = c.X0 + (i + .5) / c.S, y = c.Y0 + c.H - (j + .5) / c.S, a = ((Y[1] - Y[2]) * (x - X[2]) + (X[2] - X[1]) * (y - Y[2])) / den, b = ((Y[2] - Y[0]) * (x - X[2]) + (X[0] - X[2]) * (y - Y[2])) / den, g = 1 - a - b; if (a < 0 || b < 0 || g < 0) continue;
                    int o = j * c.w + i; if (c.z[o] <= Canvas.EMPTY || a * Z[0] + b * Z[1] + g * Z[2] < c.z[o] - 1.5) continue; if (p.clip != null && !p.clip(x, y)) continue;
                    double r0, g0, b0, a0; Sample(px, tw, th, a * m.d[w0 + 6] + b * m.d[w0 + 14] + g * m.d[w0 + 22], a * m.d[w0 + 7] + b * m.d[w0 + 15] + g * m.d[w0 + 23], out r0, out g0, out b0, out a0); V e = new V(M.ToLin(r0 / 255), M.ToLin(g0 / 255), M.ToLin(b0 / 255)) * (k * a0 / 255); if (tint != null) e = tint(e);
                    c.em[4 * o] += (float)e.x; c.em[4 * o + 1] += (float)e.y; c.em[4 * o + 2] += (float)e.z;
                }
        }
    }
    public static int Coin(V c) { double mx = Math.Max(c.x, Math.Max(c.y, c.z)), mn = Math.Min(c.x, Math.Min(c.y, c.z)); return c.x >= c.z * 1.5 && c.y > c.x * .42 && mx > .06 && (mx - mn) / Math.Max(mx, 1e-6) > .38 ? T.GOLD : T.STEEL; }
    public static int Kind(V c)
    {
        double mx = Math.Max(c.x, Math.Max(c.y, c.z)), mn = Math.Min(c.x, Math.Min(c.y, c.z)), sat = mx > 0 ? (mx - mn) / mx : 0; if (sat < .22) return T.MARBLE; if (c.x >= c.y && c.y > c.z && c.x > c.z * 1.25 && c.y > c.x * .55) return T.GOLD; if (c.z >= mx - 1e-9 && sat > .34) return T.LAPIS; return T.MARBLE;
    }
    static void Turn(double x, double y, double z, double cy, double sy, double cp, double sp, double cr, double sr, bool flip, out double a, out double b, out double d)      // +x looks at the player, z is up
    {
        double fx = cy * x - sy * y, fy = sy * x + cy * y; if (flip) fy = -fy; double ff = cp * fx + sp * z, fz = -sp * fx + cp * z; double ax = fy, ay = fz; a = cr * ax - sr * ay; b = sr * ax + cr * ay; d = ff;
    }
    static void Sample(byte[] p, int w, int h, double u, double v, out double r, out double g, out double b, out double a)
    {
        u = (u - Math.Floor(u)) * w - .5; v = (v - Math.Floor(v)) * h - .5; int x = (int)Math.Floor(u), y = (int)Math.Floor(v); double fx = u - x, fy = v - y; int x0 = (x + w) % w, x1 = (x + 1) % w, y0 = (y + h) % h, y1 = (y + 1) % h;
        int o00 = 4 * (y0 * w + x0), o10 = 4 * (y0 * w + x1), o01 = 4 * (y1 * w + x0), o11 = 4 * (y1 * w + x1); double k00 = (1 - fx) * (1 - fy), k10 = fx * (1 - fy), k01 = (1 - fx) * fy, k11 = fx * fy;
        r = p[o00] * k00 + p[o10] * k10 + p[o01] * k01 + p[o11] * k11; g = p[o00 + 1] * k00 + p[o10 + 1] * k10 + p[o01 + 1] * k01 + p[o11 + 1] * k11; b = p[o00 + 2] * k00 + p[o10 + 2] * k10 + p[o01 + 2] * k01 + p[o11 + 2] * k11; a = p[o00 + 3] * k00 + p[o10 + 3] * k10 + p[o01 + 3] * k01 + p[o11 + 3] * k11;
    }
}
