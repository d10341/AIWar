// where everything of the console lies (measured on the four consoles of the game and on a screenshot), and what all races share
using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;

public static class Lay
{
    public static readonly double[] MINI = { 17, 13, 298, 292 }, PORT = { 436, 62, 579, 229 }, HP = { 431, 33, 583, 59 }, MP = { 431, 4, 583, 28 }, INFO = { 606, 0, 1005, 233 }, TITLE = { 1030, 234, 1177, 253 };
    public static readonly double[] BX = { 311, 353 }, BY = { 249, 286, 205, 242, 161, 198, 117, 154 }; public const double RX = 332.5, RY = 80, RR = 19.5;
    public static readonly double[] SX = { 1030, 1097, 1110, 1177 }, SY = { 160, 228, 83, 151, 6, 74 }, CX = { 1233, 1314, 1320, 1401, 1407, 1488, 1494, 1575 }, CY = { 186, 267, 99, 180, 12, 93 };
    public static readonly double[] TX = { 7, 169, 176, 339, 346, 509, 516, 679, 921, 1074, 1095, 1248, 1269, 1422, 1443, 1596 };       // the slots of the top bar: four buttons, four numbers
    public const double T0 = 1161, T1 = 1198;                              // their bottom and top
    public const double OX = 800.6, OY = 1154.6; public static readonly double[] ORB = { 827.4, 1179.6, 772.6, 1179.7, 837.6, 1154.6, 826.5, 1129.5, 800.5, 1119.6, 773.6, 1129.6, 762.7, 1154.6, 800.9, 1189.9 };
}

public abstract class Race
{
    public abstract string Name { get; } public virtual Look Mood { get { return new Look(); } }
    public abstract void Bottom(Kit k); public abstract void Top(Kit k); public abstract void Cover(Kit k);
    public static double X(bool right, double x) { return right ? 1600 - x : x; }
    // ---- shared pieces
    public static void Slots(double[] xs, double[] ys, Action<double, double, double, double, int> f) { int n = 0; for (int j = 0; j < ys.Length; j += 2) for (int i = 0; i < xs.Length; i += 2) f(xs[i], ys[j], xs[i + 1], ys[j + 1], n++); }
    public static void Windows(Kit k) { double[] m = Lay.MINI; k.Clear(m[0], m[1], m[2], m[3], 0); }
    public static P2[] Ogive(double x0, double x1, double y0, double spring, double top, int n, double pinch)          // an opening with a pointed arch; pinch 0 round .. 1 bent like an onion
    {
        List<P2> p = new List<P2>(); double cx = (x0 + x1) / 2, hw = (x1 - x0) / 2, h = top - spring, bx = cx - hw * M.Mix(.56, .06, pinch), by = top - h * M.Mix(.0, .40, pinch); p.Add(new P2(x0, y0));
        for (int i = 0; i <= n; i++) { double t = (double)i / n, q = 1 - t; p.Add(new P2(q * q * q * x0 + 3 * q * q * t * x0 + 3 * q * t * t * bx + t * t * t * cx, q * q * q * spring + 3 * q * q * t * (spring + h * .62) + 3 * q * t * t * by + t * t * t * top)); }
        for (int i = n; i >= 1; i--) p.Add(new P2(2 * cx - p[i].x, p[i].y)); p.Add(new P2(x1, y0)); return p.ToArray();
    }
    public static void Row(double x0, double x1, double step, Action<double, int> f) { int n = Math.Max(1, (int)Math.Round((x1 - x0) / step)); for (int i = 0; i < n; i++) f(x0 + (x1 - x0) * (i + .5) / n, i); }
    public static void Frame(Kit k, P2[] hole, double z0, params Seg[] sg)                         // a moulding all around a shape, first piece at the hole
    {
        double t = Kit.Sum(sg), xa = 1e9, ya = 1e9, xb = -1e9, yb = -1e9; foreach (P2 a in hole) { xa = Math.Min(xa, a.x); xb = Math.Max(xb, a.x); ya = Math.Min(ya, a.y); yb = Math.Max(yb, a.y); } List<double> len = new List<double>(); double q = 0; for (int i = 0; i < hole.Length; i++) { len.Add(q); P2 a = hole[i], b = hole[(i + 1) % hole.Length]; q += Math.Sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y)); }
        k.Mould(xa - t, ya - t, xb + t, yb + t, z0, sg, delegate(double x, double y, out double al, out double ac)
        {
            ac = M.Poly(x, y, hole); al = 0; if (ac < 0 || ac > t) return false; double best = 1e18; for (int i = 0; i < hole.Length; i++) { P2 a = hole[i], b = hole[(i + 1) % hole.Length]; double tt, d = M.Seg(x, y, a.x, a.y, b.x, b.y, out tt); if (d < best) { best = d; al = len[i] + tt * Math.Sqrt((a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y)); } } return true;
        });
    }
    public static void Cut(Kit k, P2[] hole, double z, int mat)                                          // the shape becomes a hole down to z
    {
        double xa = 1e9, ya = 1e9, xb = -1e9, yb = -1e9; foreach (P2 a in hole) { xa = Math.Min(xa, a.x); xb = Math.Max(xb, a.x); ya = Math.Min(ya, a.y); yb = Math.Max(yb, a.y); }
        k.c.Draw(xa, ya, xb, yb, Canvas.OVER, delegate(double x, double y, ref Px p) { if (M.Poly(x, y, hole) > 0) return false; p.z = z; p.m = mat; p.u = x; p.v = y; p.s = .5; return true; });
    }
    public static void Slab(Kit k, double x0, double y0, double x1, double y1, double z, int mat, double seed) { k.c.Draw(x0, y0, x1, y1, Canvas.MAX, delegate(double x, double y, ref Px p) { p.z = z; p.m = mat; p.u = x; p.v = y; p.s = seed; return true; }); }
    public static void Stand(Kit k, string msh, double cx, double y, double z, double high, double yaw, double deep, bool flip, int carve, Func<V, int> pick)      // a figure of a given height, its lowest point at y
    { Mesh m = Shop.Msh(msh); Pose p = new Pose(cx, y, z, high / (m.hi[2] - m.lo[2])); p.yaw = yaw; p.deep = deep; p.flip = flip; p.oz = m.lo[2]; p.carve = carve; p.pick = pick; Relief.Put(k.c, m, p); }
    // ---- the same places in every console
    protected static void Bars(Kit k, double z, int floor, params Seg[] sg) { foreach (double[] r in new double[][] { Lay.HP, Lay.MP }) { k.MouldRect(r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1, z, sg); k.Hole(r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1, 1.5, z - 9, floor); } }
    protected static void Buttons(Kit k, double z, Seg[] sg, Seg[] round)            // the four square and the round one beside the map
    {
        for (int i = 0; i < 8; i += 2) { k.MouldRect(Lay.BX[0], Lay.BY[i], Lay.BX[1], Lay.BY[i + 1], z, sg); k.Hole(Lay.BX[0], Lay.BY[i], Lay.BX[1], Lay.BY[i + 1], 0, z - 12, T.BLACK); }
        k.MouldArc(Lay.RX, Lay.RY, Lay.RR + .5, -180, 180, z, round); k.c.Draw(310, 58, 355, 102, Canvas.OVER, delegate(double x, double y, ref Px p) { if ((x - Lay.RX) * (x - Lay.RX) + (y - Lay.RY) * (y - Lay.RY) > 400) return false; p.z = z - 12; p.m = T.BLACK; return true; });
    }
    protected static void Grid(Kit k, double[] xs, double[] ys, double z, double deep, int floor, Seg[] sg, Action<double, double, double, double, int> deco)
    { Slots(xs, ys, delegate(double x0, double y0, double x1, double y1, int n) { if (sg != null) k.MouldRect(x0, y0, x1, y1, z, sg); }); Slots(xs, ys, delegate(double x0, double y0, double x1, double y1, int n) { k.Hole(x0 - .4, y0 - .4, x1 + .4, y1 + .4, 0, z - deep, floor); if (deco != null) deco(x0, y0, x1, y1, n); }); }
    protected static void TopRow(Kit k, double z, double deep, int left, int right, params Seg[] sg)
    { for (int i = 0; i < 16; i += 2) k.MouldRect(Lay.TX[i], Lay.T0, Lay.TX[i + 1], 1212, z, sg); for (int i = 0; i < 16; i += 2) k.Hole(Lay.TX[i], Lay.T0, Lay.TX[i + 1], 1202, 1.5, z - deep, i < 8 ? left : right); }
    public static void Orbs(Kit k, double r, int rim, double z) { for (int i = 0; i < 16; i += 2) { double ox = Lay.ORB[i], oy = Lay.ORB[i + 1]; k.Gem(ox, oy, r, r, z, T.BLACK, rim, 2.6); k.c.Draw(ox - r, oy - r, ox + r, oy + r, Canvas.OVER, delegate(double x, double y, ref Px p) { if ((x - ox) * (x - ox) + (y - oy) * (y - oy) > r * r) return false; p.z = z - 4; p.m = T.BLACK; return true; }); } }
    public static void Sphere(Kit k) { k.c.Draw(770, 1123, 832, 1186, Canvas.OVER, delegate(double x, double y, ref Px p) { if ((x - 800.9) * (x - 800.9) + (y - 1154.6) * (y - 1154.6) > 28.5 * 28.5) return false; p.z = -30; p.m = T.BLACK; return true; }); }
}

public static class Shop
{
    public static Mesh Msh(string n) { return Mesh.Load(Dir + "/" + n + ".msh"); } public static string Dir = ".";
    static readonly Race[] ALL = { new Human(), new Orc(), new Undead(), new NightElf(), new VoidRace(), new Highborne(), new Naga(), new Nerubian(), new HighElf() };
    public static void Main(string[] a)                              // hud.exe <folder of the .msh> <out folder> <supersampling> race... (hud_art.py runs it)
    {
        Dir = a[0]; int ss = int.Parse(a[2]); System.Diagnostics.Stopwatch t = System.Diagnostics.Stopwatch.StartNew();
        if (Array.IndexOf(a, "common") >= 3)                         // the lid of a bag slot a unit does not have: the game draws the same one for every race
        {
            Canvas c = new Canvas(0, 0, 64, 64, ss); Kit k = new Kit(c); k.Block(-6, -6, 70, 70, -20, 8, 2, T.DARK, .3, 0); Part.Plate(k, 3, 3, 61, 61, -14, 8, T.IRON, 0, 0, .8);
            for (int i = 0; i < 4; i++) k.Tube(Kit.Curve(8, 32, 32, i % 2 == 0 ? 50 : 14, i < 2 ? 50 : 14), q => 3.4 - .8 * q, -4, -4, 1, T.IRON, i * .3); k.Disc(32, 32, 10, 10, -6, 6, T.IRON, .2); Part.Rivet(k, 32, 32, 4.4, 1, T.IRON);
            for (int i = 0; i < 4; i++) Part.Rivet(k, i % 2 == 0 ? 54 : 10, i < 2 ? 54 : 10, 3.4, -6, T.IRON); Look l = new Look(); l.low = 1; Lamp.Shade(c, l).Save(a[1] + "/common_plate.png");
        }
        foreach (Race r in ALL)
        {
            if (a.Length > 3 && Array.IndexOf(a, r.Name) < 3) continue; Look k = r.Mood;
            Canvas c = new Canvas(-512, 0, 2624, 352, ss); r.Bottom(new Kit(c)); long t0 = t.ElapsedMilliseconds; Lamp.Shade(c, k).Save(a[1] + "/" + r.Name + "_bottom.png");
            c = new Canvas(-512, 1072, 2624, 128, ss); r.Top(new Kit(c)); double low = k.low; k.low = 1; Lamp.Shade(c, k).Save(a[1] + "/" + r.Name + "_top.png"); k.low = low;
            c = new Canvas(944, 0, 256, 352, ss); r.Cover(new Kit(c)); Lamp.Shade(c, k).Save(a[1] + "/" + r.Name + "_cover.png"); Console.WriteLine("{0}: carved {1} ms, all {2} ms", r.Name, t0, t.ElapsedMilliseconds); c = null; GC.Collect();
        }
    }
}
