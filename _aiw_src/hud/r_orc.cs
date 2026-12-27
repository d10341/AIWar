// the Horde: timber and forged iron, hides and red cloth, tusks as tall as a man
using System;
using System.Collections.Generic;

public class Orc : Race
{
    public override string Name { get { return "orc"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(1.16, 1.02, .82); k.sky = new V(.42, .42, .50); k.ground = new V(.26, .16, .10); k.darkA = M.Hex(0x2c231e); k.darkB = M.Hex(0x120d0b); k.low = .74; k.enamel = M.Hex(0xb4201a); return k; } }
    static readonly V FIRE = M.Hex(0xff9440); const int RED = 7;
    static void Log(Kit k, double x0, double x1, double y, double r, double z, double seed) { Part.Beam(k, x0, y, x1, y, r, z, T.WOOD, seed); foreach (double x in new double[] { x0, x1 }) { k.Disc(x, y, r * .62, r * .92, z + 2, r * .5, T.WOOD, seed + .3); } }
    static void Post(Kit k, double cx, double w, double y0, double y1, double z, double seed) { Part.Plank(k, cx - w, y0, cx + w, y1, z, 11, seed, true, T.WOOD); }
    static void Strap(Kit k, double x0, double y0, double x1, double y1, double z) { Part.Plate(k, x0, y0, x1, y1, z, 6, T.IRON, 5, 2.5, .5); }
    static void Tusk(Kit k, double x, double y0, double y1, double r, double z, double lean, int d)            // a great tusk with iron rings
    {
        List<P2> p = Kit.Curve(14, x, y0, x + d * lean * .55, y0 + (y1 - y0) * .34, x + d * lean * .60, y0 + (y1 - y0) * .68, x - d * lean * .35, y1); k.Tube(p, t => r * (1 - .10 * t - .84 * Math.Pow(t, 2.6)), z, z + 4, .95, T.BONE, .37 + x * .001); double[] at = { .06, .33, .60 };
        foreach (double t in at) { P2 q = p[(int)(t * (p.Count - 1))]; double rr = r * (1 - .10 * t - .84 * Math.Pow(t, 2.6)) + 2.6; k.Tube(new List<P2>(new P2[] { new P2(q.x - rr, q.y - 1), new P2(q.x, q.y - 4), new P2(q.x + rr, q.y - 1) }), u => 7.5, z + r * .80, z + r * .80, .55, T.IRON, 0); for (int i = -1; i <= 1; i++) Part.Rivet(k, q.x + i * rr * .62, q.y - 3 + Math.Abs(i) * 1.6, 2.2, z + r * .80 + 4, T.IRON); }
    }
    static void Lash(Kit k, double x, double y, double w, double h, double z) { for (int i = 0; i < 4; i++) k.Tube(new List<P2>(new P2[] { new P2(x - w, y + (i - 1.5) * h / 4 - 1.5), new P2(x + w, y + (i - 1.5) * h / 4 + 1.5) }), t => h * .15, z, z, .9, T.LEATHER, i); }
    static void Hide(Kit k, double x0, double y0, double x1, double y1, double z, int n)              // a hide stretched into a frame with thongs
    {
        List<P2> o = new List<P2>(); Random r = new Random(n); double[][] e = { new double[] { x0, y0, x1, y0 }, new double[] { x1, y0, x1, y1 }, new double[] { x1, y1, x0, y1 }, new double[] { x0, y1, x0, y0 } }; double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
        foreach (double[] q in e) { int m = (int)Math.Round((Math.Abs(q[2] - q[0]) + Math.Abs(q[3] - q[1])) / 38); for (int i = 0; i < m; i++) { double t = (double)i / m, t2 = (i + .5) / m; double ax = M.Mix(q[0], q[2], t), ay = M.Mix(q[1], q[3], t), bx = M.Mix(q[0], q[2], t2), by = M.Mix(q[1], q[3], t2); double g = 9, h = 17 + 5 * r.NextDouble(); double lx = Math.Sign(cx - ax) * (Math.Abs(ax - x0) < 1 || Math.Abs(ax - x1) < 1 ? 1 : 0), ly = Math.Sign(cy - ay) * (Math.Abs(ay - y0) < 1 || Math.Abs(ay - y1) < 1 ? 1 : 0); o.Add(new P2(ax + lx * g, ay + ly * g)); double mx = Math.Abs(bx - x0) < 1 || Math.Abs(bx - x1) < 1 ? Math.Sign(cx - bx) : 0, my = Math.Abs(by - y0) < 1 || Math.Abs(by - y1) < 1 ? Math.Sign(cy - by) : 0; o.Add(new P2(bx + mx * h, by + my * h)); k.Tube(new List<P2>(new P2[] { new P2(ax + lx * (g + 5), ay + ly * (g + 5)), new P2(ax - lx * 3, ay - ly * 3) }), t3 => 1.7, z + 5, z + 5, 1, T.BONE, 0); } }
        P2[] s = o.ToArray(); k.Shape(s, z, 4, 7, 0, T.LEATHER, n); 
    }
    static void Mark(Kit k, double x, double y, double s, double z, int mat)                // the sign of the Horde
    {
        k.MouldArc(x, y, s * .78, -58, 238, z, Seg.Bead(s * .22, s * .13, mat)); k.Shape(Kit.Pts(x - .20 * s, y - .98 * s, x + .20 * s, y - .98 * s, x + .30 * s, y - .30 * s, x + .16 * s, y + .10 * s, x + .30 * s, y + .30 * s, x + .16 * s, y + .62 * s, x - .16 * s, y + .62 * s, x - .30 * s, y + .30 * s, x - .16 * s, y + .10 * s, x - .30 * s, y - .30 * s), z, s * .12, s * .12, 1, mat, 0);
        for (int i = -1; i <= 1; i += 2) { k.Shape(Kit.Pts(x + i * .26 * s, y + .10 * s, x + i * .62 * s, y + .28 * s, x + i * .60 * s, y - .06 * s, x + i * .40 * s, y - .40 * s), z, s * .12, s * .12, 1, mat, 0); for (int j = 0; j < 4; j++) { double a = (22 + 44 * j) * Math.PI / 180; Part.Thorn(k, x + i * .98 * s * Math.Cos(a), y + .98 * s * Math.Sin(a), i > 0 ? a * 180 / Math.PI : 180 - a * 180 / Math.PI, s * .24, s * .10, z, mat, 0); } }
    }
    static void Cloth(Kit k, double cx, double w, double yt, double yb, double z, double s)
    {
        List<P2> p = new List<P2>(); p.Add(new P2(cx - w / 2, yt)); p.Add(new P2(cx + w / 2, yt)); Random r = new Random((int)(cx * 3) & 1023); int n = 7; for (int i = 0; i <= n; i++) { double t = 1 - 2.0 * i / n; p.Add(new P2(cx + w * (.5 - .03 * r.NextDouble()) * t, yb + (i % 2) * w * (.10 + .10 * r.NextDouble()))); }
        k.Drape(p.ToArray(), z, 2.4, 3, .1, T.CLOTH, RED, 0, T.CLOTH); if (s > 0) Mark(k, cx, (yt + yb) / 2 + 3, s, z + 6, T.BLACK);
    }
    static void Spikes(Kit k, double x0, double x1, double y, double step, double h, double z) { Race.Row(x0, x1, step, delegate(double x, int i) { double q = h * (i % 3 == 1 ? 1.25 : i % 3 == 0 ? .8 : 1); Part.Thorn(k, x, y, 90 + k.R(-9, 9), q, step * .30, z, T.WOOD, k.R(-8, 8)); Lash(k, x, y + 3, step * .30, 6, z + step * .30); }); }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); int n = 8; Slab(k, a, 0, b, 300, -30, T.BLACK, 0); for (int i = 0; i < n; i++) Part.Plank(k, a + (b - a) * i / n + 1, 0, a + (b - a) * (i + 1) / n - 1, 296, -20, 7, i * .137 + (rt ? .5 : 0), true, T.WOOD);
        double nx = X(-140); Hide(k, nx - 104, 16, nx + 104, 286, -10, rt ? 5 : 4); Cloth(k, nx, 128, 262, 74, -2, 46); Part.Beam(k, nx - 78, 264, nx + 78, 264, 5, 2, T.WOOD, .2); for (int s = -1; s <= 1; s += 2) { Part.Thorn(k, nx + s * 78, 264, s > 0 ? 20 : 160, 30, 6, 4, T.BONE, s * 60); Lash(k, nx + s * 60, 264, 6, 14, 6); }
        Stand(k, "pose/b1", nx + 3 * d, 13, 44, 214, 6, .5, rt, 0, null);
        double cx = X(-398); Hide(k, cx - 104, 16, cx + 104, 286, -10, rt ? 7 : 6); Part.Axe(k, cx - 84, 30, 52, 252, 0, T.STEEL, true); Part.Axe(k, cx + 84, 30, 128, 252, 3, T.STEEL, true); k.Disc(cx, 112, 46, 46, 4, 15, T.WOOD, .4); k.MouldArc(cx, 112, 42, -180, 180, 10, Seg.Bead(10, 8, T.IRON)); for (int i = 0; i < 10; i++) Part.Rivet(k, cx + 47 * Math.Cos(i * Math.PI / 5), 112 + 47 * Math.Sin(i * Math.PI / 5), 3, 17, T.IRON); Mark(k, cx, 110, 26, 18, T.ENAMEL);
        Log(k, a, b, 304, 13, 4, rt ? .81 : .31); Spikes(k, a + 12, b - 12, 306, 24, 26, 0); foreach (double x in new double[] { X(-40), X(-236), X(-300), X(-480) }) Strap(k, x - 15, 288, x + 15, 319, 9); Post(k, X(-268), 14, 0, 300, 4, .63); Post(k, X(-512), 14, 0, 300, 4, .2); Post(k, X(-14), 15, 0, 300, 6, .42); foreach (double y in new double[] { 30, 250 }) { Strap(k, X(-268) - 18, y - 11, X(-268) + 18, y + 11, 12); Strap(k, X(-14) - 19, y - 11, X(-14) + 19, y + 11, 14); } Lash(k, X(-268), 140, 17, 40, 17); Lash(k, X(-14), 140, 18, 40, 19);
        Log(k, a, b, 5, 8, 6, .9);
    }
    public override void Bottom(Kit k)
    {
        Slab(k, -14, 0, 400, 306, -30, T.BLACK, 0); Slab(k, 390, 0, 1210, 262, -30, T.BLACK, 0); Slab(k, 1200, 0, 1614, 302, -30, T.BLACK, 0);
        for (int i = 0; i < 10; i++) Part.Plank(k, -8 + i * 40.4, 0, 31 + i * 40.4, 300, -16, 7, i * .171, true, T.WOOD); for (int i = 0; i < 20; i++) Part.Plank(k, 390 + i * 40.8, 0, 430 + i * 40.8, 246, -16, 7, i * .131, true, T.WOOD); for (int i = 0; i < 10; i++) Part.Plank(k, 1206 + i * 40.2, 0, 1245 + i * 40.2, 296, -16, 7, i * .191, true, T.WOOD); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; Log(k, 2, 392, 313, 13, 4, .11); Spikes(k, 10, 372, 316, 25, 24, 0); Strap(k, 40, 297, 70, 329, 10); Strap(k, 240, 297, 270, 329, 10); k.MouldRect(m[0], m[1], m[2], m[3], 2, Seg.Bead(4, 4, T.IRON), Seg.Flat(3, 2, T.WOOD)); Part.Plate(k, 303, 2, 361, 296, 0, 6, T.IRON, 6, 2.6, .4); Buttons(k, 6, new Seg[] { Seg.Bead(3.2, 3.6, T.WOOD) }, new Seg[] { Seg.Bead(3.8, 4.2, T.BONE) }); Mark(k, 332.5, 30, 14, 6, T.ENAMEL);
        Post(k, 392, 26, 0, 300, 0, .77); Tusk(k, 392, -14, 348, 20, 8, 12, 1); 
        // portrait: two tusks for an arch, fur on their backs
        k.Block(428, 0, 587, 250, -6, 5, 3, T.IRON, .5, .3); P2[] po = Ogive(437, 578, 62, 168, 233, 20, .18); for (int i = 0; i < 120; i++) { double t = i / 119.0, an = Math.PI * (1 - t), x = 507.5 + 78 * Math.Cos(an), y = 166 + 74 * Math.Sin(an); Part.Thorn(k, x, y, an * 180 / Math.PI + k.R(-24, 24), k.R(12, 21), 2.1, k.R(2, 6), T.FUR, k.R(-26, 26)); }
        for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(14, 507.5 + s * 79, 56, 507.5 + s * 80, 120, 507.5 + s * 72, 186, 507.5 + s * 40, 228, 507.5 - s * 2, 246), t => 10.5 * (1 - .82 * Math.Pow(t, 1.9)), 6, 8, .95, T.BONE, .5 + s * .2); Strap(k, 507.5 + s * 80 - 13, 50, 507.5 + s * 80 + 13, 76, 10); } Frame(k, po, 2, Seg.Bead(4, 4, T.IRON)); Bars(k, 4, T.DARK, Seg.Bead(3.4, 4, T.WOOD)); Cut(k, po, Canvas.EMPTY, 0); Lash(k, 507.5, 246, 9, 18, 14);
        // what the unit is
        foreach (double x in new double[] { 595, 1016 }) { Post(k, x, 11, 0, 250, 4, x * .0011); foreach (double y in new double[] { 26, 208 }) Strap(k, x - 13, y - 10, x + 13, y + 10, 12); Lash(k, x, 118, 12.5, 30, 14); } k.Hole(606, 0, 1006, 236, 0, -26, T.DARK); Hide(k, 604, -12, 1008, 238, -26, 9); k.Hole(622, 0, 990, 222, 4, -24, T.DARK);
        // bag
        k.Block(1026, 0, 1181, 256, 0, 5, 3, T.WOOD, .4, .6); k.MouldRect(1030, 235, 1177, 251, 4, Seg.Bead(3, 3, T.IRON)); k.Hole(1030, 235, 1177, 251, 2, -5, T.DARK); Grid(k, Lay.SX, Lay.SY, 4, 12, T.LEATHER, new Seg[] { Seg.Bead(4.4, 5, T.IRON) }, delegate(double x0, double y0, double x1, double y1, int n) { Mark(k, (x0 + x1) / 2, (y0 + y1) / 2 - 1, 20, -8, T.IRON); });
        Post(k, 1206, 24, 0, 296, 0, .37); Tusk(k, 1206, -14, 346, 19, 8, 12, -1);
        // orders
        Log(k, 1218, 1600, 309, 13, 4, .51); Spikes(k, 1240, 1590, 311, 25, 24, 0); Strap(k, 1300, 293, 1330, 325, 10); Strap(k, 1500, 293, 1530, 325, 10); Part.Plate(k, 1222, 2, 1586, 280, -4, 6, T.IRON, 5, 2.4, .4); k.Hole(1231, 10, 1577, 269, 0, -6, T.WOOD); for (int i = 0; i < 5; i++) Part.Beam(k, 1230 + i * 87, 8, 1230 + i * 87, 272, 4.4, -6, T.WOOD, i * .21); for (int j = 0; j < 4; j++) Part.Beam(k, 1228, 9 + j * 87, 1580, 9 + j * 87, 4.4, -6, T.WOOD, j * .33 + .1); Grid(k, Lay.CX, Lay.CY, -6, 10, T.DARK, null, null); for (int j = 0; j < 4; j++) for (int i = 0; i < 5; i++) Lash(k, 1230 + i * 87, 9 + j * 87, 4.6, 9, -1);
        // the iron beam in the middle with the skull of the first boar
        Part.Plate(k, 412, 246, 1190, 272, 4, 9, T.IRON, 7, 3, .7); foreach (double x in new double[] { 452, 596, 1016, 1160 }) { Strap(k, x - 18, 242, x + 18, 276, 11); } for (int i = 0; i < 13; i++) if (Math.Abs(i - 6) > 1) Part.Rivet(k, 640 + i * 27.7, 259, 2.6, 13, T.IRON);
        for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(14, 806 + s * 14, 262, 806 + s * 46, 250, 806 + s * 78, 262, 806 + s * 86, 302), t => 9.5 * (1 - .85 * Math.Pow(t, 1.7)), 14, 18, .95, T.BONE, .1 + s * .3); Lash(k, 806 + s * 30, 254, 5, 18, 23); } k.Disc(806, 262, 25, 25, 10, 14, T.IRON, 0); k.MouldArc(806, 262, 20, -180, 180, 16, Seg.Bead(6, 6, T.IRON)); Mark(k, 806, 261, 15, 25, T.ENAMEL); Windows(k);
    }
    public override void Top(Kit k)
    {
        Log(k, -512, 2112, 1180, 22, 0, .3); for (int i = 0; i < 9; i++) Part.Plank(k, -512 + i * 291.6, 1158, -512 + (i + 1) * 291.6, 1206, 8, 6, i * .23, false, T.WOOD); TopRow(k, 12, 16, T.LEATHER, T.DARK, Seg.Bead(4, 4.6, T.IRON)); for (int i = 1; i < 15; i += 2) if (i != 7) { double x = (Lay.TX[i] + Lay.TX[i + 1]) / 2; Part.Rivet(k, x, 1168, 2.4, 16, T.IRON); Part.Rivet(k, x, 1190, 2.4, 16, T.IRON); }
        for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i); Strap(k, x - 78, 1154, x - 50, 1208, 14); k.Tube(Kit.Curve(8, x - 36, 1168, x + 4, 1162, x + 38, 1170, x + 46, 1192), t => 8 * (1 - .85 * Math.Pow(t, 1.8)), 14, 16, .95, T.BONE, i * .2); Lash(k, x - 20, 1165, 5, 18, 20); }
        double ox = Lay.OX, oy = Lay.OY; for (int s = -1; s <= 1; s += 2) { Strap(k, ox + s * 92 - 18, 1156, ox + s * 92 + 18, 1210, 12); for (int i = 0; i < 3; i++) k.Tube(Kit.Curve(12, ox + s * 34, 1178 - i * 22, ox + s * (66 - i * 6), 1166 - i * 24, ox + s * (84 - i * 14), 1150 - i * 20, ox + s * (88 - i * 20), 1132 - i * 14), t => (9.5 - i) * (1 - .86 * Math.Pow(t, 1.6)), 14 - i, 18, .95, T.BONE, i * .3 + s * .1); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 16, Seg.Bead(3, 4, T.IRON), Seg.Flat(11, 5, T.IRON), Seg.Bead(5.4, 7, T.IRON)); for (int i = 0; i < 16; i++) Part.Rivet(k, ox + 47 * Math.Cos((i + .5) * Math.PI / 8), oy + 47 * Math.Sin((i + .5) * Math.PI / 8), 1.9, 22, T.IRON); Orbs(k, 4.4, T.BONE, 21); Sphere(k); Mark(k, ox, 1097, 10, 22, T.ENAMEL);
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5; for (int i = 0; i < 4; i++) Part.Plank(k, 1027 + i * 38.4, 0, 1064 + i * 38.4, 254, 0, 7, i * .3, true, T.WOOD); Hide(k, 1034, 8, 1173, 244, 6, 3); Part.Axe(k, cx - 50, 30, 60, 178, 12, T.IRON, false); Part.Axe(k, cx + 50, 30, 120, 178, 14, T.IRON, false); k.Disc(cx, 112, 42, 42, 14, 14, T.WOOD, .7); k.MouldArc(cx, 112, 38, -180, 180, 20, Seg.Bead(10, 8, T.IRON)); for (int i = 0; i < 10; i++) Part.Rivet(k, cx + 43 * Math.Cos(i * Math.PI / 5), 112 + 43 * Math.Sin(i * Math.PI / 5), 2.8, 27, T.IRON); Mark(k, cx, 110, 24, 28, T.ENAMEL); foreach (double y in new double[] { 12, 242 }) for (int s = -1; s <= 1; s += 2) Strap(k, cx + s * 62 - 14, y - 11, cx + s * 62 + 14, y + 11, 12);
    }
}
