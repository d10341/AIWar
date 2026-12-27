// the Void: rock that floats apart round violet fire, crystals, arms that feel their way, eyes that never close
using System;
using System.Collections.Generic;

public class VoidRace : Race
{
    public override string Name { get { return "void"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(.86, .84, 1.06); k.sky = new V(.36, .32, .62); k.ground = new V(.24, .10, .34); k.darkA = M.Hex(0x1c1430); k.darkB = M.Hex(0x090612); k.enamel = M.Hex(0x4a1a8a); k.plaster = M.Hex(0x3a3150); k.low = .78; k.bloom = .42; k.glint = new V(.62, .42, 1.10); return k; } }
    static readonly V VIO = M.Hex(0xa050ff);
    // broken slabs of rock, light in the gaps
    static void Rocks(Kit k, double x0, double y0, double x1, double y1, double sz, double z, int sd)
    {
        k.c.Draw(x0, y0, x1, y1, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double wx = x + 6 * M.Fbm(x * .03, y * .03, 2, sd), wy = y + 6 * M.Fbm(x * .03, y * .03, 2, sd + 5), a, b, id; M.Cell(wx / sz, wy / sz * 1.12, sd, out a, out b, out id); double e = (b - a) * sz * .5, tilt = (M.Hash((int)(id * 9999), 1, 2) - .5) * .16; if (e < 1.3) { double hot = M.Fbm(x * .013, y * .016, 2, sd + 71); p.z = z - 9; p.m = hot > .02 ? T.GLOWV : T.BLACK; p.u = 0; p.v = -.75 + 1.9 * M.Sat(hot * 1.4); p.s = 0; return true; }
            p.z = z + M.Cham(e - 1.3, 5, 8) + (wx - x0) % sz * tilt * .5 + id * 4; p.m = T.VOIDROCK; p.u = x; p.v = y; p.s = id; return true;
        });
    }
    // the upper edge: crystals out of the rock
    static void Ridge(Kit k, double x0, double x1, double y, double z, double hh, int sd)
    {
        Random r = new Random(sd); P2[] o; List<P2> t = new List<P2>(); int n = (int)((x1 - x0) / 9); t.Add(new P2(x0, y - 22)); for (int i = 0; i <= n; i++) { double x = x0 + (x1 - x0) * i / n; t.Add(new P2(x, y + 5 * M.Fbm(x * .06, 3, 3, sd) + 4 * r.NextDouble())); } t.Add(new P2(x1, y - 22)); o = t.ToArray(); k.Shape(o, z, 13, 9, 0, T.VOIDROCK, .3);
        double step = 21; for (double x = x0 + 8; x < x1 - 6; x += step * (.6 + .8 * r.NextDouble())) { double h = hh * (.45 + .75 * r.NextDouble()), a = 90 + (r.NextDouble() - .5) * 46; Part.Crystal(k, x, y - 6, a, h, h * (.30 + .10 * r.NextDouble()), z + 6 + 5 * r.NextDouble(), T.CRYSTAL, .9); if (r.NextDouble() < .5) Part.Crystal(k, x + 5, y - 6, a - 24 - 14 * r.NextDouble(), h * .62, h * .24, z + 9, T.CRYSTAL, .9); }
    }
    static void Pillar(Kit k, double cx, double w, double y0, double y1, double z, int sd, bool eye)              // a monolith held by an arm of flesh
    {
        k.Shape(Kit.Pts(cx - w * 1.05, y0, cx + w * 1.05, y0, cx + w * .92, y0 + (y1 - y0) * .5, cx + w * 1.0, y1 - 6, cx + w * .3, y1 + 12, cx - w * .5, y1 + 5, cx - w * 1.0, y1 - 10, cx - w * .88, y0 + (y1 - y0) * .5), z, 15, 7, 1, T.VOIDROCK, sd * .1); List<double> q = new List<double>(); int n = 7; for (int i = 0; i <= n; i++) { double t = (double)i / n; q.Add(cx + w * 1.02 * Math.Sin(t * 9.4 + sd)); q.Add(M.Mix(y0 - 4, y1 - 18, t)); }
        Part.Tentacle(k, q.ToArray(), w * .46, w * .15, z + 13, T.FLESH, T.CUP, sd % 2 == 0 ? 1 : -1); Part.Cluster(k, cx, y1 - 2, 48, z + 10, T.CRYSTAL, 5, 26, sd % 2 == 0 ? 4 : -4); if (eye) { double ey = y0 + (y1 - y0) * .56; Part.Eye(k, cx, ey, w * .50, z + 20, T.VEYE, T.GLOWV, T.FLESH, 0, true); k.c.lights.Add(new Light(cx, ey, z + 50, 80, .6, VIO)); }
        for (int i = 0; i < 3; i++) Part.Glyph(k, cx + w * .1 * (i - 1), y0 + 34 + i * 26, 13, z + 15, T.GLOWV, sd + i * 5);
    }
    static void Rift(Kit k, double cx, double cy, double rx, double ry, double z) { k.Dish(cx, cy, rx, ry, z, T.RIFT, 0); k.c.lights.Add(new Light(cx, cy, z + 36, Math.Max(rx, ry) * 1.7, .9, VIO)); }
    static V Cosmos(V c) { double b = Math.Max(c.z, 1e-6); return c * (.16 * M.Smooth(.35, .75, 1 - c.y / b) * M.Smooth(.12, .60, b) + .42 * M.Smooth(.25, .45, 1 - c.x / b) * M.Smooth(.66, .95, b)); }          // the violet fire he is made of; his eyes and the stars
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); int sd = rt ? 31 : 21; Rocks(k, a, 0, b, 296, 58, 0, sd);
        double nx = X(-140); Rift(k, nx, 150, 98, 140, -40); for (int i = 0; i < 13; i++) { double an = i * Math.PI * 2 / 13 + .2, q = 1.02; Part.Crystal(k, nx + 98 * q * Math.Cos(an), 150 + 140 * q * Math.Sin(an), an * 180 / Math.PI + 180 + k.R(-20, 20), k.R(20, 38), k.R(9, 14), 2, T.CRYSTAL, .7); }
        k.MouldArc(nx, 150, 0, 0, 0, 0, Seg.Bead(1, 1, T.GOLD)); Pose p = new Pose(nx, 8, 40, 1.13); p.deep = .5; p.flip = rt; p.y0 = 3; p.glow = Cosmos; p.soft = .8; Relief.Put(k.c, Shop.Msh("pose/dimensius"), p); Relief.Veil(k.c, Shop.Msh("pose/dimensius_mist"), p, .20, e => e * new V(.62, .42, 1.15)); Relief.Veil(k.c, Shop.Msh("pose/dimensius_star"), p, .55, e => e * new V(.95, .75, 1.15));
        for (int s = -1; s <= 1; s += 2) Part.Tentacle(k, new double[] { nx + s * 112, -6, nx + s * 92, 34, nx + s * 104, 74, nx + s * 78, 96, nx + s * 58, 78 }, 12, 2.5, 26, T.FLESH, T.CUP, s);
        double cx = X(-398), cy = 148; Part.Eye(k, cx, cy, 54, 4, T.VEYE, T.GLOWV, T.FLESH, d * .3, true); k.c.lights.Add(new Light(cx, cy, 90, 170, .55, VIO)); for (int i = 0; i < 8; i++) { double an = i * Math.PI / 4 + .39, ca = Math.Cos(an), sa = Math.Sin(an), q = i % 2 == 0 ? 1 : -1; Part.Tentacle(k, new double[] { cx + 80 * ca, cy + 80 * sa, cx + 98 * ca - q * 14 * sa, cy + 100 * sa + q * 14 * ca, cx + 104 * ca - q * 34 * sa, cy + 118 * sa + q * 30 * ca, cx + 92 * ca - q * 44 * sa, cy + 112 * sa + q * 46 * ca }, 11, 2.2, 6, T.FLESH, T.CUP, q); }
        Ridge(k, a - 4, b + 4, 300, 6, 34, sd); Pillar(k, X(-268), 17, 0, 290, 8, 2 + (rt ? 1 : 0), true); Pillar(k, X(-512), 17, 0, 290, 8, 4, false); Pillar(k, X(-13), 16, 0, 292, 10, 5 + (rt ? 1 : 0), false);
    }
    public override void Bottom(Kit k)
    {
        Rocks(k, -8, 0, 398, 304, 46, 0, 41); Rocks(k, 390, 0, 1210, 250, 46, 0, 42); Rocks(k, 1200, 0, 1608, 300, 46, 0, 43); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; Ridge(k, 0, 384, 310, 6, 32, 51); k.MouldRect(m[0], m[1], m[2], m[3], 6, Seg.Bead(2.2, 2, T.GLOWV), Seg.Bead(2.6, 3.4, T.ROSE), Seg.Bead(5, 5, T.OBSIDIAN)); k.Block(303, 2, 361, 297, 4, 6, 4, T.OBSIDIAN, .5, .4); Buttons(k, 10, new Seg[] { Seg.Bead(3, 3.6, T.ROSE) }, new Seg[] { Seg.Bead(4, 4.4, T.ROSE) }); k.MouldArc(Lay.RX, Lay.RY, 24, -180, 180, 9, Seg.Bead(1.6, 1.4, T.GLOWV)); Part.Eye(k, 332.5, 31, 10, 10, T.VEYE, T.GLOWV, T.FLESH, 0, true);
        Pillar(k, 394, 24, 0, 306, 8, 8, true);
        // portrait: a mouth of crystal
        P2[] po = Ogive(437, 578, 62, 160, 234, 20, .30); k.Block(430, 0, 585, 62, 3, 5, 3, T.OBSIDIAN, .4, .2); Frame(k, po, 4, Seg.Bead(3.4, 4.4, T.ROSE), Seg.Bead(6.6, 7, T.OBSIDIAN)); for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 6; i++) { double t = i / 5.0, y = 84 + 142 * t, x = 507.5 + s * (80 - 40 * Math.Pow(t, 3.2)); Part.Crystal(k, x + s * 8, y, s > 0 ? 24 + 50 * t : 156 - 50 * t, 27 + 7 * t, 11, 9, T.CRYSTAL, .8); Part.Crystal(k, x + s * 7, y + 9, s > 0 ? 58 + 30 * t : 122 - 30 * t, 18, 8, 11, T.CRYSTAL, .8); }
        Bars(k, 8, T.DARK, Seg.Bead(2.8, 3.6, T.ROSE)); Cut(k, po, Canvas.EMPTY, 0); Part.Eye(k, 507.5, 248, 9.5, 14, T.VEYE, T.GLOWV, T.FLESH, 0, true);
        // what the unit is
        foreach (double x in new double[] { 595.5, 1016.5 }) { k.Block(x - 10, 0, x + 10, 250, 4, 9, 5, T.VOIDROCK, 1.2, x * .01); double q = x < 806 ? 1 : -1; Part.Tentacle(k, new double[] { x - 6 * q, -4, x + 7 * q, 44, x - 7 * q, 96, x + 7 * q, 146, x - 5 * q, 196, x + 5 * q, 236 }, 7.5, 3, 14, T.FLESH, T.CUP, q); }
        k.Hole(608, 0, 1004, 236, 0, -26, T.DARK); k.MouldRect(613, 4, 999, 228, -26, Seg.Bead(2.6, 2.6, T.ROSE)); for (int s = -1; s <= 1; s += 2) { double x = 806 + s * 188; Part.Cluster(k, x, 230, -1, -22, T.CRYSTAL, 0, 0, 0); for (int i = 0; i < 4; i++) Part.Crystal(k, x + s * 6, 232, (s > 0 ? 196 : -16) + s * i * 20, 40 - i * 4, 11, -20 + i, T.CRYSTAL, .8); }
        // bag
        k.Block(1026, 0, 1181, 256, 3, 6, 4, T.OBSIDIAN, .5, .9); k.MouldRect(1030, 235, 1177, 251, 8, Seg.Bead(2.8, 3, T.OBSIDIAN)); k.Hole(1030, 235, 1177, 251, 2, -2, T.DARK); Grid(k, Lay.SX, Lay.SY, 8, 14, T.ENAMEL, new Seg[] { Seg.Bead(2.4, 3, T.ROSE), Seg.Bead(2.6, 3, T.OBSIDIAN) }, delegate(double x0, double y0, double x1, double y1, int n) { double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.Floor(x0, y0, x1, y1, -6, T.DARK, 0); k.Dish(cx, cy, 24, 24, -6, T.RIFT, n); Part.Glyph(k, cx, cy, 26, -4, T.OBSIDIAN, n * 3 + 2); });
        Pillar(k, 1206, 22, 0, 302, 8, 9, true);
        // orders
        Ridge(k, 1220, 1602, 305, 6, 32, 52); k.MouldRect(1231, 10, 1577, 269, 6, Seg.Bead(2.2, 2, T.GLOWV), Seg.Bead(2.6, 3.4, T.ROSE), Seg.Bead(5, 5, T.OBSIDIAN)); k.Hole(1231, 10, 1577, 269, 0, -8, T.OBSIDIAN); Grid(k, Lay.CX, Lay.CY, -8, 9, T.DARK, null, null); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Gem(1317 + 87 * i, 96 + 87 * j, 3, 3, -8, T.GEMV, T.OBSIDIAN, 1.6);
        // the great eye in the middle, held by arms
        Ridge(k, 414, 1192, 258, 5, 26, 53); for (int s = -1; s <= 1; s += 2) { Part.Tentacle(k, new double[] { 806 + s * 26, 262, 806 + s * 62, 250, 806 + s * 98, 264, 806 + s * 116, 292, 806 + s * 98, 306 }, 11, 2.4, 14, T.FLESH, T.CUP, -s); Part.Tentacle(k, new double[] { 806 + s * 22, 272, 806 + s * 48, 288, 806 + s * 58, 312, 806 + s * 42, 324 }, 9, 2, 16, T.FLESH, T.CUP, s); } Part.Eye(k, 806, 276, 25, 16, T.VEYE, T.GLOWV, T.FLESH, 0, true); k.c.lights.Add(new Light(806, 276, 70, 130, .6, VIO)); Windows(k);
    }
    public override void Top(Kit k)
    {
        Rocks(k, -512, 1158, 2112, 1202, 40, 0, 61); k.Block(-512, 1156, 2112, 1162, 4, 5, 3, T.OBSIDIAN, .8, .3); TopRow(k, 7, 15, T.ENAMEL, T.DARK, Seg.Bead(2.4, 3, T.ROSE), Seg.Bead(3.4, 4, T.OBSIDIAN)); for (int i = 0; i < 8; i += 2) { k.Floor(Lay.TX[i], Lay.T0, Lay.TX[i + 1], 1202, -9, T.DARK, .2); k.MouldRect(Lay.TX[i] + 6, Lay.T0 + 6, Lay.TX[i + 1] - 6, 1193, -9, Seg.Bead(1.6, 1.6, T.GLOWV)); } for (int i = 1; i < 15; i += 2) if (i != 7) Part.Crystal(k, (Lay.TX[i] + Lay.TX[i + 1]) / 2, 1166, 90, 28, 9, 8, T.CRYSTAL, .8);
        for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i), q = i % 2 == 0 ? 1 : -1; Part.Tentacle(k, new double[] { x - 62, 1170, x - 34, 1186, x - 4, 1174, x + 26, 1186, x + 52, 1176 }, 7, 2.2, 10, T.FLESH, T.CUP, q); Part.Eye(k, X(s == 1, -2 - 128 * i - 128), 1181, 9, 11, T.VEYE, T.GLOWV, T.FLESH, 0, true); }
        double ox = Lay.OX, oy = Lay.OY; for (int s = -1; s <= 1; s += 2) { Part.Tentacle(k, new double[] { ox + s * 36, 1176, ox + s * 66, 1186, ox + s * 94, 1172, ox + s * 112, 1184 }, 9, 2.4, 12, T.FLESH, T.CUP, s); Part.Tentacle(k, new double[] { ox + s * 42, 1152, ox + s * 68, 1148, ox + s * 84, 1130, ox + s * 74, 1114, ox + s * 62, 1120 }, 8.5, 2.2, 13, T.FLESH, T.CUP, -s); Part.Tentacle(k, new double[] { ox + s * 32, 1124, ox + s * 44, 1106, ox + s * 36, 1090, ox + s * 24, 1096 }, 7, 2, 14, T.FLESH, T.CUP, s); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 16, Seg.Bead(3, 3.6, T.ROSE), Seg.Flat(9.4, 4, T.OBSIDIAN), Seg.Bead(6.4, 8, T.FLESH)); Orbs(k, 4.4, T.FLESH, 21); Sphere(k); Part.Cluster(k, ox, 1106, -1, 0, T.CRYSTAL, 0, 0, 0); Part.Crystal(k, ox, 1110, 270, 34, 12, 14, T.CRYSTAL, .8); Part.Crystal(k, ox - 5, 1110, 250, 23, 9, 13, T.CRYSTAL, .8); Part.Crystal(k, ox + 5, 1110, 290, 23, 9, 13, T.CRYSTAL, .8);
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5, cy = 126; Rocks(k, 1026, 0, 1181, 254, 40, 0, 71); k.MouldRect(1030, 4, 1177, 250, 4, Seg.Bead(4, 5, T.OBSIDIAN)); Rift(k, cx, cy, 62, 92, -26); for (int i = 0; i < 12; i++) { double an = i * Math.PI / 6 + .1; Part.Crystal(k, cx + 64 * Math.Cos(an), cy + 95 * Math.Sin(an), an * 180 / Math.PI + 180 + k.R(-20, 20), k.R(15, 27), k.R(8, 11), 4, T.CRYSTAL, .7); } Part.Eye(k, cx, cy, 25, -8, T.VEYE, T.GLOWV, T.FLESH, 0, true);
        for (int s = -1; s <= 1; s += 2) { Part.Tentacle(k, new double[] { cx + s * 72, -6, cx + s * 50, 28, cx + s * 64, 66, cx + s * 40, 88, cx + s * 26, 72 }, 11, 2.2, 14, T.FLESH, T.CUP, s); Part.Tentacle(k, new double[] { cx + s * 72, 258, cx + s * 52, 226, cx + s * 62, 190, cx + s * 42, 172, cx + s * 30, 184 }, 9, 2, 14, T.FLESH, T.CUP, -s); }
    }
}
