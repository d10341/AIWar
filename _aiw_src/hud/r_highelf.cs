// Quel'Thalas: ivory and gold, wings, windows of coloured glass and the sun over everything
using System;
using System.Collections.Generic;

public class HighElf : Race
{
    public override string Name { get { return "highelf"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(1.08, 1.01, .90); k.sky = new V(.44, .48, .62); k.ground = new V(.34, .24, .16); k.darkA = M.Hex(0x2e1b20); k.darkB = M.Hex(0x120a0e); k.enamel = M.Hex(0x1c62a8); k.plaster = M.Hex(0xa48c6c); k.low = .76; return k; } }
    static readonly V SUN = M.Hex(0xffc860);
    // a window: rays of coloured glass round a sun, gold between the panes
    static void Window(Kit k, double cx, double cy, P2[] hole, double z, int n, double[] ring, double lead)
    {
        double xa = 1e9, ya = 1e9, xb = -1e9, yb = -1e9; foreach (P2 a in hole) { xa = Math.Min(xa, a.x); xb = Math.Max(xb, a.x); ya = Math.Min(ya, a.y); yb = Math.Max(yb, a.y); }
        k.c.Draw(xa, ya, xb, yb, Canvas.OVER, delegate(double x, double y, ref Px p)
        {
            if (M.Poly(x, y, hole) > 0) return false; double dx = x - cx, dy = y - cy, q = Math.Sqrt(dx * dx + dy * dy), a = Math.Atan2(dy, dx) / (2 * Math.PI) * n; int r = 0; while (r < ring.Length && q > ring[r]) r++; double off = (r & 1) * .5, t = a + off, i = Math.Floor(t), f = t - i, e = Math.Min(f, 1 - f) * 2 * Math.PI * q / n; if (r > 0) e = Math.Min(e, q - ring[r - 1]); else e = 99; if (r < ring.Length) e = Math.Min(e, ring[r] - q);
            p.u = x; p.v = y; if (e < lead) { p.z = z + 2.4 * Math.Sqrt(1 - e * e / (lead * lead)); p.m = T.GOLD; p.s = 0; return true; } int w = ((int)i % n + n) % n; p.z = z + .5 * Math.Min(1, (e - lead) / 3); p.m = T.GLASS; int[] pal = { 3, 0, 1, 0, 2, 0, 0 }; int c = pal[Math.Min(r, pal.Length - 1)]; if (r > 0 && w % 4 == 0) c = r % 2 == 1 ? 4 : 3; else if (r > 1 && w % 2 == 1) c = 1; p.s = c; return true;
        });
    }
    static void Wings(Kit k, double x, double y, double s, double z, double gap) { for (int d = -1; d <= 1; d += 2) Part.Wing(k, x + d * gap, y, d, s, z, T.GOLD, T.SUNSTONE); }
    static void Sunburst(Kit k, double x, double y, double r, double z) { Part.Sun(k, x, y, r, 16, z, T.GOLD, true); k.Gem(x, y, r * .24, r * .24, z + r * .13, T.GEMY, T.GOLD, r * .06); }
    static void Eagle(Kit k, double x, double y, double s, double z, double d)                // the golden eagle of the Sunstriders, wings raised, looking to one side
    {
        for (int i = -4; i <= 4; i++) Part.Leaf(k, x + i * s * .030, y - s * .34, 270 + i * 13, s * (.62 - .045 * Math.Abs(i)), z + 4 - .5 * Math.Abs(i), .1, 2, T.GOLD, i * .1); for (int e = -1; e <= 1; e += 2) { Part.Wing(k, x + e * s * .06, y - s * .02, e, s * .92, z, T.GOLD, T.SUNSTONE); k.Tube(Kit.Curve(6, x + e * s * .10, y - s * .34, x + e * s * .16, y - s * .46, x + e * s * .15, y - s * .56), t => s * .045, z + 8, z + 8, 1, T.GOLD, 0); for (int i = -1; i <= 1; i++) Part.Thorn(k, x + e * s * .15, y - s * .55, 270 + i * 32, s * .13, s * .022, z + 9, T.GOLD, 0); }
        k.Disc(x, y - s * .10, s * .15, s * .34, z + 2, s * .15, T.GOLD, 0); for (int r = 6; r >= 0; r--) for (int i = -2; i <= 2; i++) { double q = i + ((r & 1) == 0 ? 0 : .5); if (Math.Abs(q) * .056 > .135 - .012 * Math.Abs(r - 2)) continue; Part.Leaf(k, x + q * s * .056, y + s * (.17 - r * .070), 270 + q * 7, s * .115, z + s * (.16 - .016 * q * q) + (6 - r) * .5, .1, 1, T.GOLD, q * .1); }
        k.Tube(Kit.Curve(8, x, y + s * .08, x - d * s * .05, y + s * .22, x + d * s * .015, y + s * .36), t => s * (.115 - .035 * t), z + 9, z + 13, 1, T.GOLD, 0); for (int r = 5; r >= 0; r--) for (int e = -1; e <= 1; e++) Part.Leaf(k, x - d * s * (.030 * Math.Sin(r * .6)) + e * s * .050, y + s * (.34 - r * .046), 270 + e * 16, s * .095, z + s * .10 + 9 + (5 - r) * .4 - Math.Abs(e) * 2, .1, 1, T.GOLD, 0);
        k.Shape(Kit.Pts(x - d * s * .09, y + s * .34, x - d * s * .085, y + s * .43, x + d * s * .01, y + s * .475, x + d * s * .115, y + s * .445, x + d * s * .15, y + s * .39, x + d * s * .10, y + s * .335, x, y + s * .315), z + 12, s * .13, s * .09, 0, T.GOLD, 0); k.Tube(Kit.Curve(8, x + d * s * .115, y + s * .405, x + d * s * .19, y + s * .405, x + d * s * .245, y + s * .365, x + d * s * .245, y + s * .305), t => s * (.050 - .043 * t), z + 16, z + 15, 1, T.SUNSTONE, 0); k.Tube(Kit.Curve(5, x + d * s * .00, y + s * .425, x + d * s * .07, y + s * .435, x + d * s * .13, y + s * .415), t => s * .020, z + 14 + s * .10, z + 13 + s * .10, 1, T.GOLD, 0); k.Gem(x + d * s * .070, y + s * .400, s * .022, s * .018, z + 12 + s * .115, T.GEMR, T.GOLD, s * .008); for (int i = 0; i < 5; i++) Part.Leaf(k, x - d * s * (.01 + .022 * i), y + s * (.455 - .035 * i), d > 0 ? 128 + i * 13 : 52 - i * 13, s * (.20 - .02 * i), z + 14 - i, .1, 2, T.GOLD, 0);
    }
    // a fluted pillar of ivory, its head made of gold feathers
    static void Pillar(Kit k, double cx, double w, double y0, double y1, double z, bool crown)
    {
        k.Lathe(cx, y0, y1, y => { double t = (y - y0) / (y1 - y0); return w * (t < .05 ? 1.30 : t < .085 ? 1.18 : t < .10 ? 1.24 : t > .90 ? 1.0 + .34 * Math.Pow((t - .90) / .10, 1.6) : 1.0 - .08 * t); }, y => { double t = (y - y0) / (y1 - y0); return t < .10 && t > .085 || t > .975 || t < .05 && t > .035 ? T.GOLD : T.SUNSTONE; }, 9, 1.5, z, .3);
        for (int i = -3; i <= 3; i++) Part.Leaf(k, cx + i * w * .27, y1 - (y1 - y0) * .125, 90 - i * 9, (y1 - y0) * .125 * (1 - .05 * Math.Abs(i)), z + w * (1.02 - .055 * i * i), .1, 1, T.GOLD, i * .1); k.MouldRect(cx - w * 1.02, y1 - (y1 - y0) * .15, cx + w * 1.02, y1 - (y1 - y0) * .14, z + w * .5, Seg.Bead(3.4, w * .5, T.GOLD));
        double gy = (y0 + y1) * .5; k.Shape(Kit.Pts(cx, gy + w * 1.5, cx + w * .62, gy, cx, gy - w * 1.5, cx - w * .62, gy), z + w * .86, 6, 5, 1, T.GOLD, 0); k.Gem(cx, gy, w * .30, w * .62, z + w * .86 + 6, T.GEMB, T.GOLD, 2); if (crown) { k.Block(cx - w * 1.42, y1, cx + w * 1.42, y1 + 7, z + 4, 14, 4, T.GOLD, 0, 0); Sunburst(k, cx, y1 + 18, w * 1.25, z + 14); }
    }
    static Func<double, double, double> Rays(double w, double per) { return delegate(double al, double ac) { double e = Math.Abs(M.Mod(al, per) - per / 2), f = M.Sat(ac / w); return Math.Max((per * .30 * (1 - f) + .3 - e) * 2, (1.5 - Math.Sqrt(Math.Pow(Math.Abs(M.Mod(al + per / 2, per) - per / 2), 2) + Math.Pow(ac - w * .62, 2))) * 2); }; }
    static Seg[] Cornice() { return new Seg[] { Seg.Bead(4, 4.6, T.GOLD), Seg.CoveDn(6, 8, T.SUNSTONE), Seg.Inlay(9, 1.6, T.ENAMEL, T.GOLD, Rays(9, 13)), Seg.Bead(4, 4, T.GOLD) }; }
    static void Crest(Kit k, double x0, double x1, double y, double h, double z)        // a row of gold feathers and small suns along the edge
    { double st = h * 1.30; Race.Row(x0, x1, st, delegate(double x, int i) { if (i % 2 == 0) { for (int j = -2; j <= 2; j++) Part.Leaf(k, x + j * h * .09, y - 2, 90 - j * 24, h * (1.0 - .13 * Math.Abs(j)), z + 5 - Math.Abs(j), .1, 1, T.GOLD, j * .15); k.Gem(x, y + h * .06, h * .12, h * .12, z + 9, T.GEMB, T.GOLD, 1.2); } else { k.Disc(x, y + h * .22, h * .17, h * .17, z + 2, h * .13, T.SUNSTONE, 0); k.MouldArc(x, y + h * .22, h * .17, 0, 360, z + 1, Seg.Bead(1.6, 2, T.GOLD)); } }); }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); Slab(k, a, 0, b, 300, -20, T.BLACK, 0); Part.Wall(k, a, 0, b, 292, 92, 58, 0, 5, .25, T.SUNSTONE, rt ? 32 : 31);
        double nx = X(-140); P2[] ni = Ogive(nx - 86, nx + 86, 12, 158, 286, 24, .72); Window(k, nx, 196, ni, -44, 24, new double[] { 34, 58, 88, 126, 170, 220 }, 1.5); Frame(k, ni, 2, Seg.Bead(4, 5, T.GOLD), Seg.CoveUp(6, 5, T.SUNSTONE), Seg.Bead(4, 5, T.GOLD)); k.c.lights.Add(new Light(nx, 196, 20, 170, .7, SUN)); Stand(k, "own/ranger", nx + d * 2, 26, 8, 226, 10, .5, rt, 0, null); k.Lathe(nx, 6, 28, y => y < 14 ? 62 : y < 22 ? 54 : 58, y => y < 14 || y > 22 ? T.GOLD : T.SUNSTONE, 0, 0, -44, .3);
        double cx = X(-398); ni = Ogive(cx - 90, cx + 90, 12, 158, 286, 24, .72); Cut(k, ni, -40, T.ENAMEL); Frame(k, ni, 2, Seg.Bead(4, 5, T.GOLD), Seg.CoveUp(6, 5, T.SUNSTONE), Seg.Bead(4, 5, T.GOLD)); Part.Sun(k, cx, 156, 104, 32, -38, T.GOLD, true); k.Disc(cx, 156, 40, 40, -36, 5, T.GLASS, 3); k.c.lights.Add(new Light(cx, 156, 40, 190, .6, SUN)); Eagle(k, cx, 142, 122, -18, d);
        k.MouldH(a - 6, b + 6, 308, 4, Cornice()); Crest(k, a + 6, b - 6, 307, 25, 8); Pillar(k, X(-268), 16, 0, 300, 8, true); Pillar(k, X(-512), 16, 0, 300, 8, true); Pillar(k, X(-12), 16, 0, 300, 10, true);
    }
    public override void Bottom(Kit k)
    {
        Slab(k, -14, 0, 400, 300, -20, T.BLACK, 0); Slab(k, 390, 0, 1210, 254, -20, T.BLACK, 0); Slab(k, 1200, 0, 1614, 300, -20, T.BLACK, 0); Part.Wall(k, -8, 0, 396, 304, 88, 52, 0, 5, .25, T.SUNSTONE, 34); Part.Wall(k, 390, 0, 1206, 250, 88, 52, 0, 5, .25, T.SUNSTONE, 35); Part.Wall(k, 1206, 0, 1608, 300, 88, 52, 0, 5, .25, T.SUNSTONE, 36); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; k.MouldH(0, 380, 321, 4, Cornice()); Crest(k, 10, 372, 320, 23, 8); k.MouldRect(m[0], m[1], m[2], m[3], 4, Seg.Bead(4, 5, T.GOLD), Seg.Flat(3, 3, T.SUNSTONE)); Part.Plate(k, 303, 2, 361, 295, 2, 4, T.SUNSTONE, 5, 0, .1); Buttons(k, 7, new Seg[] { Seg.Bead(3, 3.8, T.GOLD) }, new Seg[] { Seg.Bead(4, 4.6, T.GOLD) }); Sunburst(k, 332.5, 31, 23, 6);
        Pillar(k, 394, 21, 0, 304, 9, true);
        // portrait
        P2[] po = Ogive(437, 578, 62, 156, 234, 24, .72); k.Block(428, 0, 587, 62, 2, 5, 3, T.SUNSTONE, .2, .5); Frame(k, po, 4, Seg.Bead(4, 5, T.GOLD), Seg.CoveUp(4, 3, T.SUNSTONE), Seg.Bead(3, 4, T.GOLD)); for (int s = -1; s <= 1; s += 2) { Part.Wing(k, 507.5 + s * 52, 176, s, 50, 8, T.GOLD, T.SUNSTONE); k.Scroll(507.5 + s * 14, 238, s > 0 ? 20 : 160, 46, s * 5.2, 2.8, 8, T.GOLD, true); } Bars(k, 7, T.DARK, Seg.Bead(3, 3.8, T.GOLD)); Cut(k, po, Canvas.EMPTY, 0); k.Gem(507.5, 247, 7.5, 9, 16, T.GEMB, T.GOLD, 3);
        // what the unit is
        foreach (double x in new double[] { 595.5, 1016.5 }) { k.Lathe(x, 0, 250, y => y < 12 || y > 240 ? 11.5 : 8.6, y => y < 12 || y > 240 ? T.GOLD : T.SUNSTONE, 7, 1.0, 3, .3); k.Gem(x, 126, 5, 9, 12, T.GEMB, T.GOLD, 2.6); for (int i = -1; i <= 1; i++) Part.Leaf(k, x + i * 4, 212, 90 - i * 12, 26, 12 - Math.Abs(i), .1, 1, T.GOLD, i * .1); }
        k.Hole(608, 0, 1004, 238, 0, -26, T.DARK); k.MouldRect(613, 4, 999, 229, -26, Seg.Bead(2.8, 3, T.GOLD)); for (int s = -1; s <= 1; s += 2) { double x = 806 + s * 191; for (int i = 0; i < 6; i++) Part.Leaf(k, x + s * 1, 227, (s > 0 ? 184 : 270) + i * 17.2, 40 - 4 * Math.Abs(i - 2.5), -24 + .4 * i, .1, 2, T.GOLD, 0); k.Gem(x - s * 3, 223, 6, 6, -18, T.GEMB, T.GOLD, 2.2); }
        // bag
        Part.Plate(k, 1027, 0, 1181, 256, 2, 4, T.SUNSTONE, 5, 0, .1); k.MouldRect(1030, 235, 1177, 251, 6, Seg.Bead(2.6, 3, T.GOLD)); k.Hole(1030, 235, 1177, 251, 2, -3, T.DARK); Grid(k, Lay.SX, Lay.SY, 6, 14, T.ENAMEL, new Seg[] { Seg.Bead(4, 4.8, T.GOLD) }, delegate(double x0, double y0, double x1, double y1, int n) { double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.Floor(x0, y0, x1, y1, -8, T.ENAMEL, .4); k.MouldRect(x0 + 6, y0 + 6, x1 - 6, y1 - 6, -8, Seg.Bead(1.6, 1.4, T.GOLD)); Sunburst(k, cx, cy, 24, -7); });
        Pillar(k, 1206, 20, 0, 302, 9, true);
        // orders
        k.MouldH(1222, 1602, 310, 4, Cornice()); Crest(k, 1230, 1592, 309, 23, 8); k.MouldRect(1231, 10, 1577, 269, 4, Seg.Bead(4, 5, T.GOLD), Seg.Flat(3, 3, T.SUNSTONE)); k.Hole(1231, 10, 1577, 269, 0, -8, T.GOLD); Grid(k, Lay.CX, Lay.CY, -8, 9, T.DARK, null, null); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Gem(1317 + 87 * i, 96 + 87 * j, 3, 3, -8, T.GEMB, T.GOLD, 1.8);
        // the middle: the sun between two wings
        k.MouldH(414, 1192, 277, 4, Cornice()); Crest(k, 426, 694, 276, 20, 8); Crest(k, 918, 1182, 276, 20, 8); Wings(k, 806, 268, 74, 12, 20); Sunburst(k, 806, 288, 42, 24); k.c.lights.Add(new Light(806, 290, 70, 120, .4, SUN)); Windows(k);
    }
    public override void Top(Kit k)
    {
        Slab(k, -512, 1157, 2112, 1202, 0, T.SUNSTONE, .3); k.Tube(new List<P2>(new P2[] { new P2(-512, 1158), new P2(2112, 1158) }), t => 4.4, 4, 4, .9, T.GOLD, .4); TopRow(k, 5, 14, T.ENAMEL, T.DARK, Seg.Bead(4, 4.8, T.GOLD)); for (int i = 0; i < 8; i += 2) k.MouldRect(Lay.TX[i] + 6, Lay.T0 + 6, Lay.TX[i + 1] - 6, 1193, -9, Seg.Bead(1.6, 1.6, T.GOLD)); for (int i = 1; i < 15; i += 2) if (i != 7) k.Gem((Lay.TX[i] + Lay.TX[i + 1]) / 2, 1180, 3.4, 6, 7, T.GEMB, T.GOLD, 1.6);
        for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i); k.MouldRect(x - 58, 1166, x + 58, 1194, 0, Seg.Bead(2.4, 3, T.GOLD)); k.Floor(x - 58, 1166, x + 58, 1194, -3, T.ENAMEL, .4); Wings(k, x, 1174, 26, 0, 8); Sunburst(k, x, 1180, 15, 6); }
        double ox = Lay.OX, oy = Lay.OY; for (int i = 0; i < 24; i++) { double an = 180 + 180.0 * (i + .5) / 24, ca = Math.Cos(an * Math.PI / 180), sa = Math.Sin(an * Math.PI / 180), L = i % 2 == 0 ? 26 : 17; k.Shape(new P2[] { new P2(ox + 44 * ca - 4.4 * sa, oy + 44 * sa + 4.4 * ca), new P2(ox + (44 + L) * ca, oy + (44 + L) * sa), new P2(ox + 44 * ca + 4.4 * sa, oy + 44 * sa - 4.4 * ca) }, 5, 6, 4, 1, T.GOLD, 0); } for (int s = -1; s <= 1; s += 2) Part.Wing(k, ox + s * 38, 1160, s, 62, 10, T.GOLD, T.SUNSTONE);
        k.MouldArc(ox, oy, 29.6, -180, 180, 16, Seg.Bead(3, 4, T.GOLD), Seg.Flat(9, 4, T.SUNSTONE), Seg.Bead(5.4, 7, T.GOLD)); Orbs(k, 4.4, T.GOLD, 21); Sphere(k); k.Gem(ox, 1101, 7, 9, 22, T.GEMB, T.GOLD, 3);
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5, cy = 126; Slab(k, 1026, 0, 1181, 254, -4, T.BLACK, 0); for (int s = -1; s <= 1; s += 2) { double x0 = s < 0 ? 1028 : 1104.5, x1 = s < 0 ? 1102.5 : 1179; k.Block(x0, 1, x1, 253, 0, 7, 4, T.SUNSTONE, 0, .3 + s * .1); k.MouldRect(x0 + 8, 9, x1 - 8, 245, 6, Seg.Bead(2.6, 3.4, T.GOLD)); k.Floor(x0 + 8, 9, x1 - 8, 245, 3, T.ENAMEL, .4); } Part.Sun(k, cx, cy, 74, 32, 4, T.GOLD, true); k.MouldArc(cx, cy, 25, -180, 180, 12, Seg.Bead(5, 6, T.GOLD)); k.Gem(cx, cy, 20, 20, 14, T.GEMY, T.GOLD, 4); for (int s = -1; s <= 1; s += 2) { k.Gem(cx, cy + s * 96, 7, 10, 8, T.GEMB, T.GOLD, 3); for (int i = -1; i <= 1; i += 2) k.Scroll(cx + i * 8, cy + s * 96, i > 0 ? s * 30 : 180 - s * 30, 60, -i * s * 4.6, 2.6, 7, T.GOLD, true); }
    }
}
