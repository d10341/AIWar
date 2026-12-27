// Azjol-Nerub: grey obelisks held by the legs of spiders, silk in every corner, eggs, golden scarabs and a cold sea-green light
using System;
using System.Collections.Generic;

public class Nerubian : Race
{
    public override string Name { get { return "nerubian"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(.96, 1.00, 1.04); k.sky = new V(.32, .42, .60); k.ground = new V(.08, .20, .22); k.darkA = M.Hex(0x1b2433); k.darkB = M.Hex(0x090c14); k.enamel = M.Hex(0x15506e); k.plaster = M.Hex(0x525c68); k.low = .72; return k; } }
    static readonly V SEA = M.Hex(0x4dffd8);
    // a rail like the back of a centipede: plates that lie over each other, thorns on top
    static void Back(Kit k, double x0, double x1, double y, double r, double z, double thorn, double dir)
    {
        int n = Math.Max(1, (int)Math.Round((x1 - x0) / 23)); double st = (x1 - x0) / n; for (int j = 0; j < n; j++) { int i = dir > 0 ? j : n - 1 - j; double a = x0 + i * st, b = a + st, tip = dir > 0 ? b + 5 : a - 5, back = dir > 0 ? a - 4 : b + 4, m = (a + b) / 2; double lift = z + 3.0 * (j % 2 == 0 ? 0 : 0) ; k.Shape(Kit.Pts(back, y - r * .84, (back + tip) / 2, y - r, tip, y - r * .70, tip + dir * 3, y, tip, y + r * .70, (back + tip) / 2, y + r, back, y + r * .84), lift, r * .86, r * .84, 1, T.CHITIN, i * .37); k.Tube(new List<P2>(new P2[] { new P2(tip - dir * 1, y - r * .72), new P2(tip + dir * 2, y), new P2(tip - dir * 1, y + r * .72) }), t => 1.5, lift + r * .42, lift + r * .42, .9, T.GOLD, 0); if (thorn > 0) { double h = thorn * (j % 3 == 1 ? 1.35 : .85); Part.Thorn(k, m, y + r * .55, 90 - dir * 14, h, r * .26, lift + r * .5, T.CHITIN, dir * 30); } }
    }
    static void Clasp(Kit k, double cx, double w, double y, double s, double z, double r)          // a pair of legs from behind that close over a pillar
    { for (int d = -1; d <= 1; d += 2) Part.Leg(k, new double[] { cx + d * w * .7, y - s * .5, cx + d * (w + s * .62), y + s * .20, cx + d * (w + s * .34), y + s * .72, cx + d * w * .10, y + s * .30 }, r, z, T.CHITIN, 10); }
    static void Obelisk(Kit k, double cx, double w, double y0, double y1, double z, int sd, double legs, bool cap)
    {
        k.Shape(Kit.Pts(cx - w, y0, cx + w, y0, cx + w * .80, y1 - 14, cx + w * .40, y1, cx - w * .40, y1, cx - w * .80, y1 - 14), z, 15, 6, 1, T.NERUB, sd * .1); k.Shape(Kit.Pts(cx - w * .56, y0 + 22, cx + w * .56, y0 + 22, cx + w * .44, y1 - 30, cx - w * .44, y1 - 30), z + 10, 5, 3, 0, T.PLASTER, sd * .3); for (int i = 0; i < 5; i++) { double y = y0 + 38 + i * (y1 - y0 - 84) / 4.0; if (i != 2) Part.Glyph(k, cx, y, w * .92, z + 15, T.GLOWC, sd * 7 + i * 3); } k.c.lights.Add(new Light(cx, (y0 + y1) / 2, z + 30, 80, .5, SEA));
        k.Block(cx - w * 1.18, y0, cx + w * 1.18, y0 + 15, z + 4, 16, 5, T.NERUB, .8, sd * .2); k.Gem(cx, (y0 + y1) / 2 - 3, w * .30, w * .42, z + 17, T.GEMC, T.GOLD, w * .14); if (legs > 0) { Clasp(k, cx, w, y0 + (y1 - y0) * .26, legs, z + 12, 5.6); Clasp(k, cx, w * .9, y0 + (y1 - y0) * .60, legs, z + 12, 5.6); }
        if (cap) { for (int d = -1; d <= 1; d += 2) { Part.Thorn(k, cx + d * w * .5, y1 - 12, 90 - d * 40, 44, 6.4, z + 12, T.CHITIN, d * 64); Part.Thorn(k, cx + d * w * .2, y1 - 6, 90 - d * 14, 30, 5, z + 14, T.CHITIN, d * 20); } k.Gem(cx, y1 - 6, 7, 8, z + 18, T.GEMC, T.GOLD, 2.6); }
    }
    public static void Scarab(Kit k, double cx, double cy, double s, double z, bool legs)            // gold with blue wing cases
    {
        if (legs) for (int d = -1; d <= 1; d += 2) for (int i = 0; i < 3; i++) { double a = (28 - i * 40) * Math.PI / 180, ax = cx + d * s * .40, ay = cy + s * (.24 - .30 * i); Part.Leg(k, new double[] { ax, ay, ax + d * s * .34 * Math.Cos(a), ay + s * .34 * Math.Sin(a) + s * .06, ax + d * s * .60 * Math.Cos(a * 1.4), ay + s * .62 * Math.Sin(a * 1.4), ax + d * s * .72 * Math.Cos(a * 1.5), ay + s * .92 * Math.Sin(a * 1.5) }, s * .055, z + 1, T.GOLD, s * .05); }
        k.Disc(cx, cy - s * .10, s * .47, s * .60, z, s * .16, T.GOLD, 0);
        for (int d = -1; d <= 1; d += 2) { List<P2> o = new List<P2>(); for (int i = 0; i <= 14; i++) { double t = Math.PI * i / 14 - Math.PI / 2; o.Add(new P2(cx + d * s * (.028 + .375 * Math.Cos(t)), cy - s * .16 + s * .49 * Math.Sin(t))); } k.Shape(o.ToArray(), z + s * .10, s * .14, s * .15, 0, T.ENAMEL, .3); for (int j = 1; j < 3; j++) k.Tube(Kit.Curve(8, cx + d * s * (.05 + .10 * j), cy + s * .26, cx + d * s * (.10 + .10 * j), cy - s * .14, cx + d * s * (.03 + .06 * j), cy - s * .54), t => s * .014, z + s * .22, z + s * .21, .8, T.GOLD, 0); }
        k.Shape(Kit.Pts(cx - s * .36, cy + s * .26, cx + s * .36, cy + s * .26, cx + s * .30, cy + s * .50, cx - s * .30, cy + s * .50), z + s * .12, s * .14, s * .11, 0, T.GOLD, 0); k.Disc(cx, cy + s * .60, s * .20, s * .17, z + s * .08, s * .16, T.GOLD, 0); for (int d = -1; d <= 1; d += 2) { Part.Thorn(k, cx + d * s * .10, cy + s * .70, 90 - d * 32, s * .34, s * .055, z + s * .14, T.GOLD, -d * 80); k.Disc(cx + d * s * .13, cy + s * .62, s * .045, s * .045, z + s * .22, s * .05, T.GEMC, 0); } k.Gem(cx, cy + s * .37, s * .10, s * .10, z + s * .25, T.GEMC, T.GOLD, s * .035);
    }
    static void Eggs(Kit k, double x, double y, double s, double z, int n, int sd) { Random r = new Random(sd); for (int i = 0; i < n; i++) { double a = r.NextDouble() * Math.PI, q = Math.Sqrt(r.NextDouble()) * s, h = s * (.30 + .16 * r.NextDouble()); k.Disc(x + q * Math.Cos(a) * 1.2, y + q * Math.Sin(a) * .6 + h * .5, h * .82, h, z + (s - q) * .4, h * .9, T.EGG, r.NextDouble()); } k.c.lights.Add(new Light(x, y + s * .4, z + s, s * 2.6, .45, SEA)); }
    static void Corner(Kit k, double x, double y, double a0, double a1, double r, double z, double th) { Part.Web(k, x, y, a0, a1, 5, r, 5, z, th); }
    static void Hall(Kit k, double nx, double w, double z)                                    // a niche of two great legs
    {
        P2[] ni = Ogive(nx - w, nx + w, 10, 160, 290, 22, .62); Cut(k, ni, -46, T.OBSIDIAN); Frame(k, ni, z, Seg.Bead(4, 5, T.GOLD), Seg.CoveUp(6, 5, T.NERUB)); for (int d = -1; d <= 1; d += 2) { k.Tube(Kit.Curve(14, nx + d * (w + 5), 4, nx + d * (w + 13), 90, nx + d * (w + 4), 180, nx + d * (w * .55), 252, nx + d * 3, 298), t => 9.5 * (1 - .62 * t), z + 4, z + 8, 1, T.CHITIN, .3); for (int i = 0; i < 7; i++) { double t = .08 + i * .13, y = M.Mix(4, 270, t), x = nx + d * (w + 13 - (t > .55 ? (t - .55) * w * 1.25 : 0)); Part.Thorn(k, x, y, d > 0 ? 38 : 142, 15, 3, z + 8, T.CHITIN, d * 40); } }
    }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); Slab(k, a, 0, b, 304, -20, T.BLACK, 0); Part.Wall(k, a, 0, b, 296, 84, 50, 0, 5, 1.0, T.NERUB, rt ? 22 : 21);
        double nx = X(-140); Hall(k, nx, 82, 2); k.c.lights.Add(new Light(nx, 150, 10, 190, .85, SEA)); Part.Web(k, nx, 158, 0, 360, 13, 130, 7, -40, 1.1); k.c.lights.Add(new Light(nx, 205, 95, 130, .9, new V(.9, 1, 1.05))); Stand(k, "pose/g2", nx + d * 2, 14, 24, 256, 0, .5, rt, 0, null); for (int s = -1; s <= 1; s += 2) Eggs(k, nx + s * 64, 8, 34, 10, 6, 5 + s);
        double cx = X(-398); Hall(k, cx, 84, 2); k.c.lights.Add(new Light(cx, 130, 10, 190, .7, SEA)); k.c.lights.Add(new Light(cx - d * 40, 210, 95, 140, .9, new V(.9, 1, 1.05))); Stand(k, "pose/g4", cx, 27, 4, 196, -20, .5, rt, 0, null); k.Block(cx - 76, 8, cx + 76, 28, -40, 60, 6, T.NERUB, .8, .4); for (int i = 0; i < 5; i++) Part.Glyph(k, cx - 52 + i * 26, 17, 13, 21, T.GLOWC, i * 5 + 2); Scarab(k, cx, 262, 23, 6, false); Corner(k, cx - 78, 214, -88, 60, 74, 0, 1.0); Corner(k, cx + 78, 214, 120, 268, 74, 0, 1.0);
        Back(k, a - 6, b + 6, 304, 11, 6, 19, d); Obelisk(k, X(-268), 19, 0, 306, 8, 3, 40, true); Obelisk(k, X(-512), 19, 0, 306, 8, 4, 40, true); Obelisk(k, X(-12), 18, 0, 306, 10, 5, 0, true); foreach (double x in new double[] { X(-268) }) { Corner(k, x - 12, 296, 176, 268, 62, 24, 1.0); Corner(k, x + 12, 296, 272, 364, 62, 24, 1.0); }
    }
    public override void Bottom(Kit k)
    {
        Slab(k, -14, 0, 400, 300, -20, T.BLACK, 0); Slab(k, 390, 0, 1210, 254, -20, T.BLACK, 0); Slab(k, 1200, 0, 1614, 300, -20, T.BLACK, 0); Part.Wall(k, -8, 0, 396, 304, 76, 46, 0, 5, 1, T.NERUB, 24); Part.Wall(k, 390, 0, 1206, 250, 76, 46, 0, 5, 1, T.NERUB, 25); Part.Wall(k, 1206, 0, 1608, 300, 76, 46, 0, 5, 1, T.NERUB, 26); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; Back(k, 2, 380, 313, 10, 6, 18, 1); k.MouldRect(m[0], m[1], m[2], m[3], 4, Seg.Bead(3.2, 4, T.GOLD), Seg.Bead(6.4, 6, T.CHITIN)); Part.Plate(k, 303, 2, 361, 297, 2, 5, T.PLASTER, 5, 0, .4); Buttons(k, 9, new Seg[] { Seg.Bead(3, 3.6, T.GOLD) }, new Seg[] { Seg.Bead(4, 4.4, T.GOLD) }); Scarab(k, 332.5, 28, 21, 7, true);
        Obelisk(k, 394, 25, 0, 308, 10, 6, 17, true);
        // portrait
        P2[] po = Ogive(437, 578, 62, 158, 234, 22, .42); k.Block(428, 0, 587, 62, 2, 5, 3, T.NERUB, .7, .5); Frame(k, po, 4, Seg.Bead(3.4, 4.4, T.GOLD), Seg.Bead(5.4, 6, T.CHITIN)); for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(14, 507.5 + s * 80, 58, 507.5 + s * 82, 130, 507.5 + s * 77, 182, 507.5 + s * 46, 226, 507.5 + s * 4, 250), t => 8.4 * (1 - .55 * t), 9, 14, 1, T.CHITIN, .4); for (int i = 0; i < 6; i++) { double y = 76 + i * 25, x = 507.5 + s * (i < 4 ? 82 : i == 4 ? 76 : 62); Part.Thorn(k, x + s * 2, y, s > 0 ? 40 : 140, 17, 3.2, 12, T.CHITIN, s * 40); } Corner(k, 507.5 + s * 84, 250, s > 0 ? 176 : 270, s > 0 ? 270 : 364, 46, 16, .9); }
        Bars(k, 7, T.DARK, Seg.Bead(3, 3.6, T.GOLD)); Cut(k, po, Canvas.EMPTY, 0); k.Gem(507.5, 247, 8, 9, 18, T.GEMC, T.GOLD, 3);
        // what the unit is
        foreach (double x in new double[] { 595.5, 1016.5 }) { k.Block(x - 10, 0, x + 10, 252, 3, 9, 5, T.NERUB, .9, x * .01); for (int i = 0; i < 10; i++) { double y = 14 + i * 24; k.Shape(Kit.Pts(x - 8, y + 9, x + 8, y + 9, x + 9, y - 4, x, y - 12, x - 9, y - 4), 10 + .2 * i, 6, 5, 1, T.CHITIN, i * .2); } k.Gem(x, 243, 6, 7, 18, T.GEMC, T.GOLD, 2.4); }
        k.Hole(608, 0, 1004, 238, 0, -26, T.DARK); k.MouldRect(613, 4, 999, 229, -26, Seg.Bead(2.4, 2.8, T.GOLD)); Corner(k, 615, 227, 268, 362, 56, -24, .7); Corner(k, 997, 227, 178, 272, 56, -24, .7);
        // bag
        Part.Plate(k, 1027, 0, 1181, 256, 2, 5, T.PLASTER, 5, 0, .5); k.MouldRect(1030, 235, 1177, 251, 7, Seg.Bead(2.6, 3, T.GOLD)); k.Hole(1030, 235, 1177, 251, 2, -3, T.DARK); Grid(k, Lay.SX, Lay.SY, 7, 14, T.DARK, new Seg[] { Seg.Bead(3.8, 4.4, T.GOLD) }, delegate(double x0, double y0, double x1, double y1, int n) { double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; Part.Web(k, cx, cy, 0, 360, 9, 31, 4, -6, .75); Scarab(k, cx, cy, 21, -4, true); });
        Obelisk(k, 1206, 23, 0, 306, 10, 7, 15, true);
        // orders
        Back(k, 1222, 1602, 308, 10, 6, 18, -1); k.MouldRect(1231, 10, 1577, 269, 4, Seg.Bead(3.2, 4, T.GOLD), Seg.Bead(6.4, 6, T.CHITIN)); k.Hole(1231, 10, 1577, 269, 0, -8, T.PLASTER); Grid(k, Lay.CX, Lay.CY, -8, 9, T.DARK, null, null); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Gem(1317 + 87 * i, 96 + 87 * j, 3, 3.4, -8, T.GEMC, T.GOLD, 1.5); Corner(k, 1224, 298, 276, 364, 54, 28, 1.0); Corner(k, 1592, 296, 178, 272, 58, 14, 1.0);
        // the middle: the golden scarab
        Back(k, 416, 744, 261, 9, 6, 15, -1); Back(k, 868, 1186, 261, 9, 6, 15, 1); k.Block(738, 252, 874, 272, 2, 12, 5, T.CHITIN, .5, .3); Scarab(k, 806, 286, 53, 14, true); k.c.lights.Add(new Light(806, 288, 70, 100, .45, SEA)); Windows(k);
    }
    public override void Top(Kit k)
    {
        Slab(k, -512, 1158, 2112, 1202, -6, T.BLACK, 0); Part.Wall(k, -512, 1159, 2112, 1202, 90, 44, 0, 5, .8, T.NERUB, 29); k.Tube(new List<P2>(new P2[] { new P2(-512, 1159), new P2(2112, 1159) }), t => 4.6, 6, 6, .9, T.CHITIN, .4); TopRow(k, 7, 15, T.ENAMEL, T.DARK, Seg.Bead(3, 3.6, T.GOLD), Seg.Bead(2.6, 3, T.CHITIN)); for (int i = 1; i < 15; i += 2) if (i != 7) k.Gem((Lay.TX[i] + Lay.TX[i + 1]) / 2, 1180, 3.6, 5.4, 9, T.GEMC, T.GOLD, 1.6);
        for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i); Back(k, x - 40, x + 40, 1181, 9, 6, 0, s == 0 ? 1 : -1); Scarab(k, X(s == 1, -130 - 128 * i), 1180, 19, 8, true); }
        double ox = Lay.OX, oy = Lay.OY; for (int s = -1; s <= 1; s += 2) { Part.Leg(k, new double[] { ox + s * 34, 1172, ox + s * 62, 1192, ox + s * 92, 1178, ox + s * 112, 1160 }, 7, 12, T.CHITIN, 8); Part.Leg(k, new double[] { ox + s * 38, 1158, ox + s * 72, 1168, ox + s * 92, 1146, ox + s * 98, 1122 }, 7, 13, T.CHITIN, 8); Part.Leg(k, new double[] { ox + s * 36, 1142, ox + s * 64, 1144, ox + s * 76, 1122, ox + s * 74, 1098 }, 6.6, 14, T.CHITIN, 8); Part.Leg(k, new double[] { ox + s * 28, 1128, ox + s * 46, 1120, ox + s * 50, 1100, ox + s * 42, 1082 }, 6, 15, T.CHITIN, 8); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 16, Seg.Bead(3, 4, T.GOLD), Seg.Flat(9, 4, T.PLASTER), Seg.Bead(6.4, 8, T.CHITIN)); Orbs(k, 4.4, T.GOLD, 21); Sphere(k); k.Disc(ox, 1101, 16, 13, 14, 12, T.CHITIN, .3); for (int s = -1; s <= 1; s += 2) { Part.Thorn(k, ox + s * 7, 1093, s > 0 ? 286 : 254, 18, 3.6, 20, T.CHITIN, -s * 50); k.Disc(ox + s * 5, 1104, 2.8, 2.8, 25, 2, T.GEMC, 0); k.Disc(ox + s * 10, 1106, 2.0, 2.0, 23, 2, T.GEMC, 0); k.Disc(ox + s * 3.4, 1098, 1.7, 1.7, 26, 2, T.GEMC, 0); }
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5, cy = 126; Slab(k, 1026, 0, 1181, 254, -4, T.BLACK, 0); Part.Wall(k, 1026, 0, 1181, 254, 64, 46, 0, 5, .9, T.NERUB, 27); P2[] ni = Ogive(cx - 62, cx + 62, 14, 140, 238, 22, .5); Cut(k, ni, -34, T.OBSIDIAN); Frame(k, ni, 4, Seg.Bead(3.4, 4.4, T.GOLD), Seg.Bead(6, 6, T.CHITIN)); k.c.lights.Add(new Light(cx, cy, 6, 130, .8, SEA)); Part.Web(k, cx, cy, 0, 360, 13, 70, 7, -26, 1.1); Scarab(k, cx, cy, 58, -20, true); for (int s = -1; s <= 1; s += 2) Eggs(k, cx + s * 40, 14, 26, -20, 5, 9 + s);
    }
}
