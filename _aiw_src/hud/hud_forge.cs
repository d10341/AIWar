// the HUD forge: a console is carved as a height map (every shape has a height, the highest one shows), then lit like a painting:
// key light from above, sky and ground light, contact shadows, worn edges, dirt in the grooves, metals, gems and glow.
// 1 unit here = 1 texel of the console = 1/2000 of the screen's 0.6 high frame. x from the left of the 4:3 area, y up from the bottom.
// C# 5 only: the csc.exe that every Windows has must be able to build it.
using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;

public struct V
{
    public double x, y, z;
    public V(double a, double b, double c) { x = a; y = b; z = c; }
    public static V operator +(V a, V b) { return new V(a.x + b.x, a.y + b.y, a.z + b.z); }
    public static V operator -(V a, V b) { return new V(a.x - b.x, a.y - b.y, a.z - b.z); }
    public static V operator *(V a, double k) { return new V(a.x * k, a.y * k, a.z * k); }
    public static V operator *(V a, V b) { return new V(a.x * b.x, a.y * b.y, a.z * b.z); }
    public double Dot(V b) { return x * b.x + y * b.y + z * b.z; }
    public double Len() { return Math.Sqrt(x * x + y * y + z * z); }
    public V Unit() { double l = Len(); return l > 1e-12 ? this * (1 / l) : new V(0, 0, 1); }
    public static V Mix(V a, V b, double t) { return new V(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t); }
    public double Lum() { return .3 * x + .59 * y + .11 * z; }
}

public struct P2 { public double x, y; public P2(double a, double b) { x = a; y = b; } }

public static class M
{
    public static double Sat(double x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
    public static double Clamp(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
    public static double Mix(double a, double b, double t) { return a + (b - a) * t; }
    public static double Smooth(double a, double b, double x) { x = Sat((x - a) / (b - a)); return x * x * (3 - 2 * x); }
    public static double Mod(double a, double b) { a %= b; return a < 0 ? a + b : a; }
    public static double ToLin(double c) { return c <= .04045 ? c / 12.92 : Math.Pow((c + .055) / 1.055, 2.4); }
    public static double ToSrgb(double c) { return c <= .0031308 ? 12.92 * c : 1.055 * Math.Pow(c, 1 / 2.4) - .055; }
    public static V Hex(int c) { return new V(ToLin(((c >> 16) & 255) / 255.0), ToLin(((c >> 8) & 255) / 255.0), ToLin((c & 255) / 255.0)); }

    static int Hs(int x, int y, int s)
    {
        unchecked { uint h = (uint)(x * 374761393 + y * 668265263 + s * 1274126177); h = (h ^ (h >> 13)) * 1274126177u; return (int)(h ^ (h >> 16)); }
    }
    public static double Hash(int x, int y, int s) { return (Hs(x, y, s) & 0xffffff) / 16777216.0; }
    static double Gr(int xi, int yi, int s, double x, double y)
    {
        switch (Hs(xi, yi, s) & 7)
        {
            case 0: return x + y; case 1: return x - y; case 2: return -x + y; case 3: return -x - y;
            case 4: return 1.414 * x; case 5: return -1.414 * x; case 6: return 1.414 * y; default: return -1.414 * y;
        }
    }
    static int Fl(double x) { int i = (int)x; return x < i ? i - 1 : i; }
    public static double Ns(double x, double y, int s)            // gradient noise, about -1..1
    {
        int xi = Fl(x), yi = Fl(y); double a = x - xi, b = y - yi;
        double u = a * a * a * (a * (a * 6 - 15) + 10), v = b * b * b * (b * (b * 6 - 15) + 10);
        double p = Mix(Gr(xi, yi, s, a, b), Gr(xi + 1, yi, s, a - 1, b), u), q = Mix(Gr(xi, yi + 1, s, a, b - 1), Gr(xi + 1, yi + 1, s, a - 1, b - 1), u);
        return Mix(p, q, v);
    }
    public static double Fbm(double x, double y, int oct, int s)
    {
        double r = 0, a = .5; for (int i = 0; i < oct; i++) { r += a * Ns(x, y, s + i * 17); x = x * 2.03 + 11.3; y = y * 2.03 + 7.7; a *= .5; } return r * 1.25;
    }
    public static double Ridge(double x, double y, int oct, int s)     // 0..1, sharp crests at 1
    {
        double r = 0, a = .5, n = 0; for (int i = 0; i < oct; i++) { double k = 1 - Math.Abs(Ns(x, y, s + i * 17)); r += a * k * k; n += a; x = x * 2.07 + 5.1; y = y * 2.07 + 9.2; a *= .5; } return r / n;
    }
    public static void Cell(double x, double y, int s, out double f1, out double f2, out double id)
    {
        int xi = Fl(x), yi = Fl(y); f1 = 9; f2 = 9; id = 0;
        for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++)
            {
                double px = xi + i + .1 + .8 * Hash(xi + i, yi + j, s), py = yi + j + .1 + .8 * Hash(xi + i, yi + j, s + 91);
                double d = Math.Sqrt((px - x) * (px - x) + (py - y) * (py - y));
                if (d < f1) { f2 = f1; f1 = d; id = Hash(xi + i, yi + j, s + 7); } else if (d < f2) f2 = d;
            }
    }
    // ---- distances, negative inside
    public static double Box(double x, double y, double x0, double y0, double x1, double y1, double r)
    {
        double qx = Math.Abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, qy = Math.Abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r;
        double ax = Math.Max(qx, 0), ay = Math.Max(qy, 0); return Math.Sqrt(ax * ax + ay * ay) + Math.Min(Math.Max(qx, qy), 0) - r;
    }
    public static double Seg(double x, double y, double ax, double ay, double bx, double by, out double t)
    {
        double dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy; t = l > 0 ? Sat(((x - ax) * dx + (y - ay) * dy) / l) : 0;
        double ex = x - ax - dx * t, ey = y - ay - dy * t; return Math.Sqrt(ex * ex + ey * ey);
    }
    public static double Poly(double x, double y, P2[] p)
    {
        double d = 1e18; bool c = false; int n = p.Length;
        for (int i = 0, j = n - 1; i < n; j = i++)
        {
            double ex = p[j].x - p[i].x, ey = p[j].y - p[i].y, wx = x - p[i].x, wy = y - p[i].y;
            double t = Sat((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12)); double bx = wx - ex * t, by = wy - ey * t; d = Math.Min(d, bx * bx + by * by);
            if ((p[i].y > y) != (p[j].y > y) && x < (p[j].x - p[i].x) * (y - p[i].y) / (p[j].y - p[i].y) + p[i].x) c = !c;
        }
        return c ? -Math.Sqrt(d) : Math.Sqrt(d);
    }
    // ---- edge profiles: t = how far inside, b = how wide the edge is, h = how high it gets
    public static double Round(double t, double b, double h) { if (t <= 0) return 0; if (t >= b) return h; double q = 1 - t / b; return h * Math.Sqrt(1 - q * q); }
    public static double Cham(double t, double b, double h) { return t <= 0 ? 0 : t >= b ? h : h * t / b; }
    public static double Ogee(double t, double b, double h) { return h * Smooth(0, b, t); }
}

public struct Px { public double z, u, v, s; public int m; }
public delegate bool Fn(double x, double y, ref Px p);

public class Light { public double x, y, z, r, k; public V c; public Light(double a, double b, double d, double rr, double kk, V cc) { x = a; y = b; z = d; r = rr; k = kk; c = cc; } }

public class Canvas
{
    public readonly int W, H, S, w, h; public readonly double X0, Y0;
    public float[] z, u, v, s, nx, ny, em; public byte[] m; public int[] tx;       // em: light of its own that a figure brings, 3 numbers a pixel, and a fourth: how little its edges are worn bright
    public const float EMPTY = -400f; public const int MAX = 0, OVER = 1;
    public List<Light> lights = new List<Light>();
    public Canvas(double x0, double y0, int ww, int hh, int ss)
    {
        X0 = x0; Y0 = y0; W = ww; H = hh; S = ss; w = W * S; h = H * S; int n = w * h;
        z = new float[n]; u = new float[n]; v = new float[n]; s = new float[n]; m = new byte[n]; for (int i = 0; i < n; i++) z[i] = EMPTY;
    }
    public void Draw(double xa, double ya, double xb, double yb, int mode, Fn f)
    {
        int i0 = Math.Max(0, (int)Math.Floor((xa - X0) * S)), i1 = Math.Min(w, (int)Math.Ceiling((xb - X0) * S));
        int j0 = Math.Max(0, (int)Math.Floor((Y0 + H - yb) * S)), j1 = Math.Min(h, (int)Math.Ceiling((Y0 + H - ya) * S));
        if (i0 >= i1 || j0 >= j1) return;
        Action<int> row = delegate(int j)
        {
            double y = Y0 + H - (j + .5) / S; int k = j * w + i0; Px p = new Px();
            for (int i = i0; i < i1; i++, k++)
            {
                p.z = z[k]; p.u = u[k]; p.v = v[k]; p.s = s[k]; p.m = m[k];
                if (!f(X0 + (i + .5) / S, y, ref p)) continue;
                if (mode == MAX && p.z <= z[k]) continue;
                z[k] = (float)p.z; u[k] = (float)p.u; v[k] = (float)p.v; s[k] = (float)p.s; m[k] = (byte)p.m;
                if (nx != null) { nx[k] = float.NaN; tx[k] = 0; } if (em != null) em[4 * k] = em[4 * k + 1] = em[4 * k + 2] = em[4 * k + 3] = 0;
            }
        };
        if ((long)(i1 - i0) * (j1 - j0) < 6000) for (int j = j0; j < j1; j++) row(j); else Parallel.For(j0, j1, row);
    }
    public double At(double x, double y)                      // the height that is there now
    {
        int i = (int)((x - X0) * S), j = (int)((Y0 + H - y) * S); return i < 0 || j < 0 || i >= w || j >= h ? EMPTY : z[j * w + i];
    }
}

// ------------------------------------------------------------------------------------------------ mouldings
public class Seg
{
    public double w, h, per; public int kind, mat, mat2; public Func<double, double, double> pat;
    public Seg(int k, double ww, double hh, int m, double p, int m2) { kind = k; w = ww; h = hh; mat = m; per = p; mat2 = m2; }
    public static Seg Bead(double w, double h, int m) { return new Seg(0, w, h, m, 0, m); }
    public static Seg Pearl(double w, double h, int m, double per, int back) { return new Seg(1, w, h, m, per, back); }
    public static Seg Rope(double w, double h, int m, double per) { return new Seg(2, w, h, m, per, m); }
    public static Seg Flat(double w, double h, int m) { return new Seg(3, w, h, m, 0, m); }
    public static Seg CoveUp(double w, double h, int m) { return new Seg(4, w, h, m, 0, m); }           // from 0 up to h
    public static Seg CoveDn(double w, double h, int m) { return new Seg(5, w, h, m, 0, m); }           // from h down to 0
    public static Seg Dent(double w, double h, int m, double per) { return new Seg(6, w, h, m, per, m); }
    public static Seg Egg(double w, double h, int m, double per, int m2) { return new Seg(7, w, h, m, per, m2); }
    public static Seg Inlay(double w, double h, int m, int m2, Func<double, double, double> pat) { Seg s = new Seg(8, w, h, m, 0, m2); s.pat = pat; return s; }
    public static Seg Leafy(double w, double h, int m, double per) { return new Seg(9, w, h, m, per, m); }
}

public delegate bool Map(double x, double y, out double along, out double across);

public class Kit                                                       // the carving tools
{
    public Canvas c; public Random rnd = new Random(7);
    public Kit(Canvas cv) { c = cv; }
    public double R(double a, double b) { return a + (b - a) * rnd.NextDouble(); }

    static bool Prof(Seg[] sg, double tot, double al, double ac, ref Px p, double z0)
    {
        double q = 0; for (int i = 0; i < sg.Length; i++)
        {
            Seg g = sg[i]; if (ac > q + g.w && i < sg.Length - 1) { q += g.w; continue; }
            double t = M.Clamp((ac - q) / g.w, 0, 1), a = 2 * t - 1, h = 0; p.m = g.mat; p.u = al; p.v = ac; p.s = i;
            switch (g.kind)
            {
                case 0: h = g.h * Math.Sqrt(Math.Max(0, 1 - a * a)); break;
                case 1:
                    {
                        double per = g.per, e = M.Mod(al, per) - per / 2, rr = Math.Min(g.w, per) / 2 * .97, f = (ac - q) - g.w / 2, d = (e * e + f * f) / (rr * rr);
                        if (d < 1) h = g.h * Math.Sqrt(1 - d); else { h = 0; p.m = g.mat2; } p.s = Math.Floor(al / per); break;
                    }
                case 2: { double k = M.Mod(al / g.per + t * 1.1, 1); h = g.h * Math.Sqrt(Math.Max(0, 1 - a * a)) * (.62 + .38 * Math.Sin(Math.PI * k)); break; }
                case 3: h = g.h; break;
                case 4: h = g.h * (1 - Math.Sqrt(Math.Max(0, 1 - t * t))); break;
                case 5: h = g.h * (1 - Math.Sqrt(Math.Max(0, 1 - (1 - t) * (1 - t)))); break;
                case 6: { double k = M.Mod(al, g.per); double e = Math.Min(k, g.per * .62 - k); h = e > 0 ? g.h * M.Sat(e / 1.2) : 0; p.s = Math.Floor(al / g.per); break; }
                case 7:
                    {
                        double per = g.per, e = M.Mod(al, per) - per / 2, rx = per * .33, ry = g.w * .56, f = (ac - q) - g.w * .5, d = e * e / (rx * rx) + f * f / (ry * ry);
                        double d2 = e * e / (rx * rx * 1.75) + f * f / (ry * ry * 1.6);
                        if (d < 1) h = g.h * (.25 + .75 * Math.Sqrt(1 - d)); else if (d2 < 1) { h = g.h * .12; p.m = g.mat2; } else h = g.h * .55; p.s = Math.Floor(al / per); break;
                    }
                case 8: { double k = g.pat(al, ac - q); h = g.h + (k > 0 ? Math.Min(k, 1) * 1.1 : 0); if (k > 0) p.m = g.mat2; break; }
                case 9:
                    {
                        double per = g.per, e = M.Mod(al, per) - per / 2, k = Math.Abs(e) / (per * .5), lim = Math.Sqrt(M.Sat(1 - Math.Pow(t, 1.7))); double q2 = k / Math.Max(lim, 1e-6);
                        if (q2 < 1) h = g.h * (.35 + .65 * Math.Sqrt(1 - q2 * q2)) * (1 - .35 * t) - (Math.Abs(e) < .55 ? g.h * .22 : 0); else h = 0; p.s = Math.Floor(al / per); break;
                    }
            }
            p.z = z0 + h; return true;
        }
        return false;
    }
    public static double Sum(Seg[] sg) { double r = 0; foreach (Seg g in sg) r += g.w; return r; }
    public void Mould(double xa, double ya, double xb, double yb, double z0, Seg[] sg, Map map)
    {
        double tot = Sum(sg); c.Draw(xa, ya, xb, yb, Canvas.MAX, delegate(double x, double y, ref Px p)
        { double al, ac; if (!map(x, y, out al, out ac) || ac < 0 || ac > tot) return false; return Prof(sg, tot, al, ac, ref p, z0); });
    }
    public void MouldH(double x0, double x1, double yTop, double z0, params Seg[] sg)            // from the top edge down
    { Mould(x0, yTop - Sum(sg), x1, yTop, z0, sg, delegate(double x, double y, out double a, out double b) { a = x; b = yTop - y; return x >= x0 && x <= x1; }); }
    public void MouldV(double xl, double y0, double y1, double z0, params Seg[] sg)              // from the left edge to the right
    { Mould(xl, y0, xl + Sum(sg), y1, z0, sg, delegate(double x, double y, out double a, out double b) { a = y; b = x - xl; return y >= y0 && y <= y1; }); }
    public void MouldRect(double x0, double y0, double x1, double y1, double z0, params Seg[] sg)   // around a hole, first piece at the hole
    {
        double t = Sum(sg); Mould(x0 - t, y0 - t, x1 + t, y1 + t, z0, sg, delegate(double x, double y, out double a, out double b)
        { double dx = Math.Max(x0 - x, x - x1), dy = Math.Max(y0 - y, y - y1); b = Math.Max(dx, dy); a = dx > dy ? y - (y0 + y1) / 2 : x - (x0 + x1) / 2; return b >= 0; });
    }
    public void MouldArc(double cx, double cy, double r0, double a0, double a1, double z0, params Seg[] sg)   // rings and arches, first piece inside; angles in degrees
    {
        double t = r0 + Sum(sg); Mould(cx - t, cy - t, cx + t, cy + t, z0, sg, delegate(double x, double y, out double a, out double b)
        {
            double r = Math.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy)), an = Math.Atan2(y - cy, x - cx) * 180 / Math.PI; b = r - r0; a = an * Math.PI / 180 * (r0 + 2);
            return M.Mod(an - a0, 360) <= a1 - a0;
        });
    }
    // ---- solids
    public void Block(double x0, double y0, double x1, double y1, double z0, double h, double bev, int mat, double rough, double seed)
    {
        double q = rough * 2 + 1; int sd = (int)(seed * 977) + 3; c.Draw(x0 - q, y0 - q, x1 + q, y1 + q, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double d = M.Box(x, y, x0, y0, x1, y1, bev * .7); if (rough > 0) d += rough * (M.Fbm(x * .11, y * .11, 3, sd) * 1.6 + .25);
            if (d > 0) return false; p.z = z0 + M.Round(-d, bev, h) + (rough > 0 ? rough * .7 * M.Fbm(x * .035, y * .035, 2, sd + 5) : 0); p.m = mat; p.u = x; p.v = y; p.s = seed; return true;
        });
    }
    public void Shape(P2[] pt, double z0, double h, double bev, int kind, int mat, double seed)     // kind 0 round edge, 1 straight (big bev = roof), 2 ogee
    {
        double xa = 1e9, ya = 1e9, xb = -1e9, yb = -1e9; foreach (P2 a in pt) { xa = Math.Min(xa, a.x); xb = Math.Max(xb, a.x); ya = Math.Min(ya, a.y); yb = Math.Max(yb, a.y); }
        c.Draw(xa, ya, xb, yb, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double d = -M.Poly(x, y, pt); if (d <= 0) return false; p.z = z0 + (kind == 0 ? M.Round(d, bev, h) : kind == 1 ? M.Cham(d, bev, h) : M.Ogee(d, bev, h));
            p.m = mat; p.u = x; p.v = y; p.s = seed; return true;
        });
    }
    public void Disc(double cx, double cy, double rx, double ry, double z0, double h, int mat, double seed)      // dome
    {
        c.Draw(cx - rx, cy - ry, cx + rx, cy + ry, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double a = (x - cx) / rx, b = (y - cy) / ry, d = a * a + b * b; if (d >= 1) return false; p.z = z0 + h * Math.Sqrt(1 - d); p.m = mat; p.u = a; p.v = b; p.s = seed; return true;
        });
    }
    public void Track(List<P2> p, List<double> z, Func<double, double> r, double flat, int mat, double seed)       // a tube with its own height at every point
    { int n = p.Count - 1; for (int i = 0; i < n; i++) { int q = i; Tube(new List<P2>(new P2[] { p[i], p[i + 1] }), t => r((q + t) / n), z[i], z[i + 1], flat, mat, seed); } }
    public void Dish(double cx, double cy, double rx, double ry, double z, int mat, double seed)      // a flat round picture, whatever stood there; u and v run -1..1
    { c.Draw(cx - rx, cy - ry, cx + rx, cy + ry, Canvas.OVER, delegate(double x, double y, ref Px p) { double a = (x - cx) / rx, b = (y - cy) / ry; if (a * a + b * b >= 1) return false; p.z = z; p.m = mat; p.u = a; p.v = b; p.s = seed; return true; }); }
    public void Gem(double cx, double cy, double rx, double ry, double z0, int mat, int rim, double rw)          // a stone in a setting
    {
        if (rw > 0) c.Draw(cx - rx - rw, cy - ry - rw, cx + rx + rw, cy + ry + rw, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double a = Math.Sqrt((x - cx) * (x - cx) / ((rx + rw) * (rx + rw)) + (y - cy) * (y - cy) / ((ry + rw) * (ry + rw))); if (a >= 1) return false;
            double e = (1 - a) * (rx + rw) / rw; p.z = z0 + rw * .75 * (e < 1 ? Math.Sqrt(Math.Max(0, 1 - (2 * e - 1) * (2 * e - 1))) : 0); p.m = rim; p.u = Math.Atan2(y - cy, x - cx) * rx; p.v = a; p.s = cx; return true;
        });
        c.Draw(cx - rx, cy - ry, cx + rx, cy + ry, Canvas.OVER, delegate(double x, double y, ref Px p)
        {
            double a = (x - cx) / rx, b = (y - cy) / ry, d = a * a + b * b; if (d >= 1) return false; p.z = z0 + Math.Min(rx, ry) * .8 * Math.Sqrt(1 - d); p.m = mat; p.u = a; p.v = b; p.s = cx * .137 + cy * .071; return true;
        });
    }
    // ---- strokes
    public static List<P2> Curve(int per, params double[] xy)               // a smooth curve through the points
    {
        int n = xy.Length / 2; List<P2> r = new List<P2>();
        for (int i = 0; i < n - 1; i++)
        {
            int a = Math.Max(0, i - 1), d = Math.Min(n - 1, i + 2);
            for (int k = 0; k < per; k++)
            {
                double t = (double)k / per, t2 = t * t, t3 = t2 * t;
                double q0 = -.5 * t3 + t2 - .5 * t, q1 = 1.5 * t3 - 2.5 * t2 + 1, q2 = -1.5 * t3 + 2 * t2 + .5 * t, q3 = .5 * t3 - .5 * t2;
                r.Add(new P2(q0 * xy[2 * a] + q1 * xy[2 * i] + q2 * xy[2 * i + 2] + q3 * xy[2 * d], q0 * xy[2 * a + 1] + q1 * xy[2 * i + 1] + q2 * xy[2 * i + 3] + q3 * xy[2 * d + 1]));
            }
        }
        r.Add(new P2(xy[2 * n - 2], xy[2 * n - 1])); return r;
    }
    public static List<P2> Spiral(double cx, double cy, double r0, double r1, double a0, double turns, int steps)       // degrees, turns < 0 = clockwise
    {
        List<P2> r = new List<P2>(); for (int i = 0; i <= steps; i++) { double t = (double)i / steps, a = (a0 + 360 * turns * t) * Math.PI / 180, q = r0 * Math.Pow(r1 / r0, t); r.Add(new P2(cx + q * Math.Cos(a), cy + q * Math.Sin(a))); } return r;
    }
    public static double Length(List<P2> p) { double l = 0; for (int i = 1; i < p.Count; i++) l += Math.Sqrt((p[i].x - p[i - 1].x) * (p[i].x - p[i - 1].x) + (p[i].y - p[i - 1].y) * (p[i].y - p[i - 1].y)); return l; }
    public delegate double RadF(double t);
    public void Tube(List<P2> pt, RadF rad, double z0, double z1, double flat, int mat, double seed)         // u = how far along, v = across -1..1
    {
        double tot = Length(pt), at = 0; for (int i = 1; i < pt.Count; i++)
        {
            P2 a = pt[i - 1], b = pt[i]; double l = Math.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y)); if (l < 1e-6) continue;
            double ra = rad(at / tot), rb = rad((at + l) / tot), rm = Math.Max(ra, rb), za = M.Mix(z0, z1, at / tot), zb = M.Mix(z0, z1, (at + l) / tot), a0 = at;
            c.Draw(Math.Min(a.x, b.x) - rm, Math.Min(a.y, b.y) - rm, Math.Max(a.x, b.x) + rm, Math.Max(a.y, b.y) + rm, Canvas.MAX, delegate(double x, double y, ref Px p)
            {
                double t, d = M.Seg(x, y, a.x, a.y, b.x, b.y, out t), r = M.Mix(ra, rb, t); if (d >= r) return false;
                double side = (x - a.x) * (b.y - a.y) - (y - a.y) * (b.x - a.x) > 0 ? 1 : -1;
                p.z = M.Mix(za, zb, t) + flat * Math.Sqrt(r * r - d * d); p.m = mat; p.u = a0 + l * t; p.v = side * d / r; p.s = seed; return true;
            }); at += l;
        }
    }
    public void Scroll(double x0, double y0, double ang, double len, double curl, double wide, double z0, int mat, bool ball)   // a tendril that runs out and rolls up
    {
        double a = ang * Math.PI / 180, x = x0, y = y0; List<P2> p = new List<P2>(); int n = 46; double st = len / n;
        for (int i = 0; i <= n; i++) { p.Add(new P2(x, y)); double t = (double)i / n; a += curl * st / len * (.25 + 2.4 * t * t * t * 2.1); double q = st * (1 - .62 * t); x += q * Math.Cos(a); y += q * Math.Sin(a); }
        Tube(p, delegate(double t) { return wide * (.55 + .45 * Math.Sin(Math.PI * Math.Min(1, t * 1.6 + .2))) * (1 - .45 * t); }, z0, z0 + 1, .9, mat, x0);
        if (ball) Disc(p[n].x, p[n].y, wide * 1.05, wide * 1.05, z0 + .6, wide * 1.1, mat, y0);
    }
    // ---- turned pieces: columns, spires, balusters. r(y) is the radius, m(y) the material
    public void Lathe(double cx, double y0, double y1, RadF r, Func<double, int> mt, double flutes, double depth, double z0, double seed)
    {
        double rm = 0; for (double y = y0; y <= y1; y += .5) rm = Math.Max(rm, r(y));
        c.Draw(cx - rm, y0, cx + rm, y1, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double q = r(y), d = x - cx; if (Math.Abs(d) >= q) return false; double a = Math.Asin(d / q); double zz = Math.Sqrt(q * q - d * d);
            if (flutes > 0) { double k = Math.Abs(Math.Sin(a * flutes)); zz -= depth * Math.Sqrt(k) * Math.Cos(a); }
            p.z = z0 + zz; p.m = mt(y); p.u = a * q; p.v = y; p.s = seed; return true;
        });
    }
    public void Drape(P2[] shape, double z0, double bulge, double folds, double lean, int mat, double seed, double hem, int hemMat)     // hanging cloth: folds that fan out from the top
    {
        double xa = 1e9, ya = 1e9, xb = -1e9, yb = -1e9; foreach (P2 a in shape) { xa = Math.Min(xa, a.x); xb = Math.Max(xb, a.x); ya = Math.Min(ya, a.y); yb = Math.Max(yb, a.y); } double cx = (xa + xb) / 2, hw = (xb - xa) / 2;
        c.Draw(xa, ya, xb, yb, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double d = -M.Poly(x, y, shape); if (d <= 0) return false; double t = (yb - y) / (yb - ya), q = (x - cx) / (hw * (.45 + .55 * t)) + lean * t * t; double w = Math.Sin(q * folds * Math.PI + 1.7 * M.Ns(q * 1.3, t * 1.4, 7 + (int)(seed * 9)) + seed * 3);
            p.z = z0 + M.Round(d, 5, 4) + bulge * w * (.35 + .65 * t); p.m = d < hem ? hemMat : mat; p.u = x; p.v = y; p.s = seed; return true;
        });
    }
    // ---- cutting
    public void Hole(double x0, double y0, double x1, double y1, double r, double z, int mat)         // a flat bottom, whatever stood there
    {
        c.Draw(x0, y0, x1, y1, Canvas.OVER, delegate(double x, double y, ref Px p)
        { if (M.Box(x, y, x0, y0, x1, y1, r) > 0) return false; p.z = z; p.m = mat; p.u = (x - x0) / (x1 - x0); p.v = (y - y0) / (y1 - y0); p.s = x0 * .013 + y0 * .017; return true; });
    }
    public void Floor(double x0, double y0, double x1, double y1, double z, int mat, double seed) { c.Draw(x0, y0, x1, y1, Canvas.OVER, delegate(double x, double y, ref Px p) { p.z = z; p.m = mat; p.u = x; p.v = y; p.s = seed; return true; }); }
    public void Clear(double x0, double y0, double x1, double y1, double r)                      // really nothing there: the game shows through
    { c.Draw(x0, y0, x1, y1, Canvas.OVER, delegate(double x, double y, ref Px p) { if (M.Box(x, y, x0, y0, x1, y1, r) > 0) return false; p.z = Canvas.EMPTY; p.m = 0; return true; }); }
    public static P2[] Star(double cx, double cy, double R0, double r0, int n, double rot)
    { P2[] p = new P2[2 * n]; for (int i = 0; i < 2 * n; i++) { double a = rot * Math.PI / 180 + Math.PI * i / n + Math.PI / 2, q = i % 2 == 0 ? R0 : r0; p[i] = new P2(cx + q * Math.Cos(a), cy + q * Math.Sin(a)); } return p; }
    public static P2[] Pts(params double[] a) { P2[] p = new P2[a.Length / 2]; for (int i = 0; i < p.Length; i++) p[i] = new P2(a[2 * i], a[2 * i + 1]); return p; }
    public void Moon(double cx, double cy, double r, double open, double rot, double z0, double h, int mat)       // a crescent; rot = where it opens, degrees
    {
        double a = rot * Math.PI / 180, ex = cx + Math.Cos(a) * r * open, ey = cy + Math.Sin(a) * r * open, r2 = r * .86;
        c.Draw(cx - r, cy - r, cx + r, cy + r, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double d = Math.Max(Math.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy)) - r, r2 - Math.Sqrt((x - ex) * (x - ex) + (y - ey) * (y - ey))); if (d >= 0) return false;
            p.z = z0 + M.Round(-d, r * .22, h); p.m = mat; p.u = x; p.v = y; p.s = cx; return true;
        });
    }
}
