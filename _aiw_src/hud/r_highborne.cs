// the Highborne before the fall: white marble, gold, lapis and mirrors of stars; the Queen herself in the niches at both sides
using System;
using System.Collections.Generic;

public class Highborne : Race
{
    public override string Name { get { return "highborne"; } }
    public override Look Mood { get { Look k = new Look(); k.sky = new V(.44, .50, .66); k.ground = new V(.20, .17, .24); k.low = .72; return k; } }
    static double Star4(double a, double b, double r) { double x = Math.Abs(a), y = Math.Abs(b); return 1 - (Math.Sqrt(x / r) + Math.Sqrt(y / r)); }
    static Func<double, double, double> Stars(double w, double per) { return delegate(double al, double ac) { double e = M.Mod(al, per) - per / 2, f = ac - w / 2, g = Math.Abs(M.Mod(al + per / 2, per) - per / 2); return Math.Max(Star4(e, f, w * .62) * 6, 1.6 - Math.Sqrt(g * g + f * f)); }; }
    static Seg[] Cornice(double lap) { return new Seg[] { Seg.Bead(5, 5, T.GOLD), Seg.CoveDn(7, 9, T.MARBLE), Seg.Pearl(5, 3.4, T.GOLD, 6.4, T.LAPIS), Seg.Inlay(lap, 1.5, T.LAPIS, T.GOLD, Stars(lap, 26)), Seg.Bead(4, 3.6, T.GOLD) }; }
    static void Column(Kit k, double cx, double r, double y0, double y1, double z)
    {
        double b = y0 + 18, t = y1 - 26; k.Lathe(cx, y0, y1, delegate(double y)
        {
            if (y < y0 + 8) return r * 1.34; if (y < y0 + 13) return r * (1.18 + .10 * Math.Sin((y - y0 - 8) / 5 * Math.PI)); if (y < b) return r * 1.10; if (y > y1 - 8) return r * 1.36; if (y > t + 4) return r * (1.02 + .30 * M.Smooth(t + 4, y1 - 8, y)); if (y > t) return r * 1.12; return r * (1.0 - .07 * (y - b) / (t - b));
        }, y => (y < b || y > t) ? T.GOLD : T.MARBLE, 7, r * .13, z, cx * .01);
        int n = 5; for (int i = 0; i < n; i++) { double a = (i - (n - 1) / 2.0) * .42, x = cx + r * 1.16 * Math.Sin(a); k.Shape(Kit.Pts(x - 4.6 * Math.Cos(a), t + 3, x, t + 1, x + 4.6 * Math.Cos(a), t + 3, x + 3.6 * Math.Cos(a) + a * 3, t + 14, x + a * 5, y1 - 7, x - 3.6 * Math.Cos(a) + a * 3, t + 14), z + r * 1.05 * Math.Cos(a) + 1.5, 4.5, 4, 1, T.GOLD, i); }
    }
    static void Crest(Kit k, double x, double y, double s, double z)              // moon, star and tendrils
    {
        k.Moon(x, y + 6 * s, 15 * s, .46, 90, z + 5, 5 * s, T.GOLD); k.Shape(Kit.Star(x, y + 11 * s, 10.5 * s, 3.4 * s, 4, 0), z + 6, 5 * s, 4 * s, 1, T.GOLD, 0); k.Gem(x, y + 11 * s, 3.4 * s, 3.4 * s, z + 9, T.GEMC, T.GOLD, 1.4 * s);
        for (int i = -1; i <= 1; i += 2) { k.Scroll(x + i * 13 * s, y - 3 * s, i > 0 ? 14 : 166, 62 * s, i * 5.2, 2.7 * s, z + 3, T.GOLD, true); k.Scroll(x + i * 11 * s, y - 5 * s, i > 0 ? -4 : 184, 44 * s, -i * 5.0, 2.2 * s, z + 2, T.GOLD, true); k.Scroll(x + i * 34 * s, y - 1 * s, i > 0 ? 18 : 162, 40 * s, -i * 5.4, 2.1 * s, z + 2, T.GOLD, true); }
    }
    static void Tiles(Kit k, double x0, double x1, double y, double z)            // the row of little gold leaves on the cornice
    {
        Row(x0, x1, 17, delegate(double x, int i) { bool big = i % 2 == 0; double h = big ? 12 : 8, w = big ? 5.4 : 4; k.Shape(Kit.Pts(x - w * .55, y - 2, x - w, y + h * .38, x - w * .62, y + h * .70, x, y + h, x + w * .62, y + h * .70, x + w, y + h * .38, x + w * .55, y - 2), z, 4.5, w * .9, 1, T.GOLD, i * .1); if (big) k.Disc(x, y + h * .42, 1.9, 1.9, z + 3.2, 2, T.GEMB, i); });
    }
    static void Finial(Kit k, double x, double y, double s, double z) { k.Lathe(x, y - 2, y + 9 * s, q => 4.5 * s * (1 - .55 * (q - y) / (9 * s)), q => T.GOLD, 0, 0, z, 0); k.Moon(x, y + 17 * s, 10.5 * s, .44, 90, z + 3, 4 * s, T.GOLD); k.Gem(x, y + 18.5 * s, 4.2 * s, 4.2 * s, z + 5, T.GEMB, T.GOLD, 1.5 * s); }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double a = Math.Min(X(-512), X(-10)), b = Math.Max(X(-512), X(-10)); Slab(k, a, 0, b, 286, 0, T.MARBLE, .7);
        // the niche of the Queen
        double nx = X(-140), d1 = rt ? -1 : 1; P2[] ni = Ogive(nx - 84, nx + 84, 22, 190, 286, 20, .72); Cut(k, ni, -46, T.STARGLASS); Frame(k, ni, 1, Seg.Bead(3.5, 4.5, T.GOLD), Seg.CoveUp(5, 6, T.MARBLE), Seg.Pearl(4.6, 3.6, T.GOLD, 6, T.LAPIS), Seg.Bead(3.5, 5, T.GOLD));
        k.MouldArc(nx, 150, 62, -180, 180, -46, Seg.Bead(2.4, 2.4, T.GOLD), Seg.Inlay(7, 1, T.LAPIS, T.GOLD, Stars(7, 18)), Seg.Bead(2.4, 2.4, T.GOLD));
        k.Lathe(nx, 16, 40, y => y < 24 ? 58 : y < 28 ? 52 : 46 + 3 * Math.Sin((y - 28) / 12 * Math.PI), y => (y > 35 || y < 20) ? T.GOLD : T.MARBLE, 0, 0, -66, .2);
        k.Drape(Kit.Pts(nx - d1 * 17, 180, nx + d1 * 11, 184, nx + d1 * 28, 130, nx + d1 * 46, 40, nx - d1 * 50, 38, nx - d1 * 36, 110), -34, 3.2, 5, d1 * -.2, T.SILK, 5.2, 3.2, T.GOLD);
        Pose p = new Pose(nx - d1 * 6, 39, -20, 170); p.yaw = 17; p.deep = .55; p.carve = -1; p.flip = rt; Relief.Put(k.c, Shop.Msh("queen"), p); double lx = nx + d1 * 41, ly = 240; k.Disc(lx, ly, 6.5, 6.5, 12, 6, T.GLOWC, 0); k.c.lights.Add(new Light(lx, ly, 34, 120, 1.9, M.Hex(0x9affee)));
        k.Block(nx - 62, 2, nx + 62, 17, 1, 7, 4, T.LAPIS, 0, .3); k.MouldRect(nx - 58, 5, nx + 58, 14, 6, Seg.Bead(2.6, 2.4, T.GOLD)); k.Shape(Kit.Star(nx, 9.5, 9, 3, 4, 0), 7, 4, 3, 1, T.GOLD, 0);
        for (int i = -1; i <= 1; i += 2) { double sx = nx + i * 88; k.Scroll(sx, 268, i > 0 ? 172 : 8, 40, i * 5.2, 2.6, 2, T.GOLD, true); k.Scroll(sx + i * 2, 262, 90 + i * 60, 34, -i * 5.0, 2.2, 2, T.GOLD, true); k.Gem(sx - i * 1, 274, 4.2, 4.2, 2, T.GEMV, T.GOLD, 1.8); k.Scroll(sx + i * 4, 40, 90 - i * 8, 74, i * 4.6, 2.4, 1, T.GOLD, true); k.Scroll(sx + i * 6, 36, 90 + i * 30, 44, -i * 4.8, 2.0, 1, T.GOLD, true); k.Gem(sx + i * 5, 32, 3.6, 3.6, 2, T.GEMC, T.GOLD, 1.6); }
        // the outer field: the wheel of the heavens
        double cx = X(-398), cy = 146; P2[] sq = Kit.Pts(cx - 100, 14, cx + 100, 14, cx + 100, 278, cx - 100, 278); Cut(k, sq, -24, T.STARGLASS); Frame(k, sq, 1, Seg.Bead(4, 4, T.GOLD), Seg.CoveUp(6, 6, T.MARBLE), Seg.Bead(4, 5, T.GOLD));
        k.MouldArc(cx, cy, 82, -180, 180, -14, Seg.Bead(3, 3, T.GOLD), Seg.Inlay(9, 1.2, T.LAPIS, T.GOLD, Stars(9, 21.8)), Seg.Bead(3, 3, T.GOLD)); k.MouldArc(cx, cy, 56, -180, 180, -12, Seg.Pearl(5, 4, T.GOLD, 6.6, T.LAPIS)); k.MouldArc(cx + 9, cy + 9, 30, -180, 180, -10, Seg.Bead(4, 4, T.SILVER)); k.Moon(cx, cy, 24, .42, rt ? 200 : -20, -8, 7, T.GOLD); k.Shape(Kit.Star(cx, cy, 13, 4, 8, 0), -4, 6, 5, 1, T.GOLD, 0);
        for (int i = 0; i < 7; i++) { double g = i * 51.4 + 20, q = i % 2 == 0 ? 58.5 : 43; k.Gem(cx + q * Math.Cos(g * Math.PI / 180), cy + q * Math.Sin(g * Math.PI / 180), i % 3 == 0 ? 6 : 4, i % 3 == 0 ? 6 : 4, -7, i % 3 == 0 ? T.GEMB : i % 3 == 1 ? T.GEMV : T.GEMC, T.GOLD, 2); }
        k.MouldH(a, b, 314, 2, Cornice(11)); Tiles(k, a + 6, b - 6, 312, 0); Column(k, X(-268), 16, 0, 302, 4); Column(k, X(-12), 17, 0, 308, 6); Column(k, X(-512), 16, 0, 302, 4); Finial(k, X(-268), 314, 1.0, 14); Crest(k, nx, 318, .80, 12); Crest(k, cx, 318, .80, 12);
    }
    public override void Bottom(Kit k)
    {
        // plates
        Slab(k, -14, 0, 398, 298, 0, T.MARBLE, .1); Slab(k, 390, 0, 1206, 246, 0, T.MARBLE, .3); Slab(k, 1206, 0, 1614, 296, 0, T.MARBLE, .5); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; k.MouldH(-10, 386, 325, 2, Cornice(8)); Tiles(k, 4, 374, 323, 0); k.MouldRect(m[0], m[1], m[2], m[3], 1, Seg.Bead(3.5, 4, T.GOLD), Seg.Flat(2, 1, T.LAPIS), Seg.Bead(2.5, 3, T.GOLD));
        k.Block(302, 2, 362, 292, 1, 3, 2, T.LAPIS, 0, .2); k.MouldRect(306, 6, 358, 290, 3, Seg.Bead(3, 3, T.GOLD));
        for (int i = 0; i < 8; i += 2) { k.MouldRect(Lay.BX[0], Lay.BY[i], Lay.BX[1], Lay.BY[i + 1], 4, Seg.Bead(2.8, 3, T.GOLD)); k.Hole(Lay.BX[0], Lay.BY[i], Lay.BX[1], Lay.BY[i + 1], 0, -10, T.BLACK); }
        k.MouldArc(Lay.RX, Lay.RY, Lay.RR + .5, -180, 180, 4, Seg.Bead(3.2, 3.4, T.GOLD)); k.c.Draw(310, 58, 355, 102, Canvas.OVER, delegate(double x, double y, ref Px p) { if ((x - Lay.RX) * (x - Lay.RX) + (y - Lay.RY) * (y - Lay.RY) > 400) return false; p.z = -10; p.m = T.BLACK; return true; });
        k.Moon(332.5, 31, 15, .44, 90, 4, 5, T.GOLD); k.Gem(332.5, 33, 6, 6, 5, T.GEMB, T.GOLD, 2); k.Shape(Kit.Star(332.5, 104.5, 7, 2.2, 4, 0), 4, 3, 3, 1, T.GOLD, 0);
        // the great column between map and portrait
        k.Block(364, 0, 396, 300, 1, 4, 3, T.LAPIS, 0, .4); k.Block(394, 0, 426, 248, 1, 4, 3, T.LAPIS, 0, .4); k.MouldV(365, 0, 298, 3, Seg.Bead(3, 3, T.GOLD)); k.MouldV(423, 0, 246, 3, Seg.Bead(3, 3, T.GOLD)); Column(k, 395, 20, 0, 316, 8); k.Gem(395, 11, 5, 5, 34, T.GEMC, T.GOLD, 2); Finial(k, 395, 318, 1.35, 22);
        // portrait
        P2[] po = Ogive(437, 578, 62, 162, 234, 20, .66); Frame(k, po, 2, Seg.Bead(4, 4.5, T.GOLD), Seg.Pearl(5, 4, T.GOLD, 6.5, T.LAPIS), Seg.Bead(3.5, 4, T.GOLD)); Cut(k, po, Canvas.EMPTY, 0);
        for (int i = -1; i <= 1; i += 2) { k.Scroll(507.5 + i * 52, 226, i > 0 ? -28 : 208, 46, i * 5.4, 2.5, 2, T.GOLD, true); k.Gem(507.5 + i * 62, 214, 4.5, 4.5, 2, T.GEMV, T.GOLD, 2); }
        foreach (double[] r in new double[][] { Lay.HP, Lay.MP }) { k.MouldRect(r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1, 1, Seg.Bead(3, 3.5, T.GOLD)); k.Hole(r[0] + 1, r[1] + 1, r[2] - 1, r[3] - 1, 2, -8, T.NIGHT); }
        // what the unit is
        k.MouldV(585, 0, 250, 3, Seg.Bead(4, 4, T.GOLD), Seg.CoveUp(4, 4, T.MARBLE), Seg.Pearl(5, 4, T.GOLD, 6.5, T.LAPIS), Seg.CoveDn(4, 4, T.MARBLE), Seg.Bead(4, 4, T.GOLD)); k.MouldV(1006, 0, 250, 3, Seg.Bead(4, 4, T.GOLD), Seg.CoveUp(4, 4, T.MARBLE), Seg.Pearl(5, 4, T.GOLD, 6.5, T.LAPIS), Seg.CoveDn(4, 4, T.MARBLE), Seg.Bead(4, 4, T.GOLD));
        k.Hole(606, 0, 1006, 233, 0, -26, T.NIGHT); k.MouldRect(612, 4, 1000, 227, -26, Seg.Bead(2, 2, T.GOLD)); for (int i = -1; i <= 1; i += 2) { double x = 806 + i * 192; k.Scroll(x, 200, i > 0 ? 100 : 80, 50, i * 5.2, 2.2, -25, T.GOLD, true); k.Scroll(x - i * 26, 225, i > 0 ? 170 : 10, 50, -i * 5.2, 2.2, -25, T.GOLD, true); }
        // bag
        k.Block(1026, 232, 1181, 254, 1, 4, 3, T.LAPIS, 0, .8); k.MouldRect(1030, 235, 1177, 251, 3, Seg.Bead(2.6, 2.6, T.GOLD)); k.Hole(1030, 235, 1177, 251, 2, -2, T.NIGHT);
        Slots(Lay.SX, Lay.SY, delegate(double x0, double y0, double x1, double y1, int n) { k.MouldRect(x0, y0, x1, y1, 1, Seg.Bead(3.4, 4, T.GOLD), Seg.Flat(2.4, 1.4, T.LAPIS)); k.Hole(x0, y0, x1, y1, 0, -9, T.LAPIS); double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.MouldArc(cx, cy, 20, -180, 180, -9, Seg.Bead(2, 1.6, T.GOLD)); k.Shape(Kit.Star(cx, cy, 24, 6, 4, 0), -9, 4, 6, 1, T.GOLD, 0); k.Shape(Kit.Star(cx, cy, 14, 5, 4, 45), -9, 3, 5, 1, T.GOLD, 0); });
        // the second great column, and the commands
        k.Block(1182, 0, 1206, 246, 1, 4, 3, T.LAPIS, 0, .6); k.Block(1205, 0, 1230, 296, 1, 4, 3, T.LAPIS, 0, .6); Column(k, 1206, 17, 0, 312, 8); k.Gem(1206, 10, 4.5, 4.5, 30, T.GEMC, T.GOLD, 2); Finial(k, 1206, 314, 1.25, 20); k.MouldH(1214, 1612, 320, 2, Cornice(16)); Tiles(k, 1226, 1596, 318, 0); k.MouldRect(1231, 10, 1577, 269, 1, Seg.Bead(3.5, 4, T.GOLD), Seg.Flat(2, 1, T.LAPIS), Seg.Bead(2.5, 3, T.GOLD));
        k.Hole(1231, 10, 1577, 269, 0, -12, T.GOLD); Slots(Lay.CX, Lay.CY, delegate(double x0, double y0, double x1, double y1, int n) { k.Hole(x0 - .4, y0 - .4, x1 + .4, y1 + .4, 0, -18, T.NIGHT); double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.Moon(cx, cy - 2, 20, .42, 90, -18, 2.4, T.LAPIS); k.Shape(Kit.Star(cx, cy + 6, 12, 4, 4, 0), -18, 2.4, 4, 1, T.LAPIS, 0); });
        for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Shape(Kit.Star(1317 + 87 * i, 96 + 87 * j, 6, 2.4, 4, 45), -12, 4, 3, 1, T.GOLD, 0);
        // the middle beam
        k.MouldH(410, 1196, 282, 2, Cornice(8)); Tiles(k, 424, 1186, 280, 0); Crest(k, 806, 288, 1.15, 14); k.Gem(507.5, 251, 7.5, 7.5, 8, T.GEMB, T.GOLD, 2.8); Windows(k); k.c.lights.Add(new Light(806, 298, 60, 120, .5, M.Hex(0x9affee)));
    }
    public override void Top(Kit k)
    {
        k.MouldH(-512, 2112, 1202, 0, Seg.Flat(38, 2, T.MARBLE), Seg.Bead(3.4, 4, T.GOLD), Seg.CoveDn(5, 5, T.MARBLE), Seg.Pearl(4.6, 3.4, T.GOLD, 6.2, T.LAPIS));
        for (int i = 0; i < 16; i += 2) { double a = Lay.TX[i], b = Lay.TX[i + 1]; k.MouldRect(a, Lay.T0, b, 1210, 1, Seg.Bead(3, 3.6, T.GOLD)); k.Hole(a, Lay.T0, b, 1202, 2, i < 8 ? -4 : -9, i < 8 ? T.LAPIS : T.NIGHT); if (i < 8) { k.MouldRect(a + 6, Lay.T0 + 6, b - 6, 1193, -4, Seg.Bead(1.8, 1.8, T.GOLD)); } if (i < 14 && i != 6) k.Gem((b + Lay.TX[i + 2]) / 2, 1180, 3.6, 5.4, 3, T.GEMC, T.GOLD, 1.6); }
        for (int s = 0; s < 2; s++) { bool rt = s == 1; for (int i = 0; i < 4; i++) { double x = X(rt, -66 - 128 * i); k.Hole(x - 54, 1163, x + 54, 1202, 2, -6, T.STARGLASS); k.MouldRect(x - 54, 1163, x + 54, 1212, 1, Seg.Bead(2.8, 3, T.GOLD)); k.Gem(x + (rt ? 64 : -64), 1180, 4.4, 6.4, 3, T.GEMB, T.GOLD, 2); } }
        // the dial
        k.Hole(686, 1163, 914, 1202, 2, -5, T.LAPIS); double ox = Lay.OX, oy = Lay.OY; k.MouldArc(ox, oy, 29.6, -180, 180, 8, Seg.Bead(3, 4, T.GOLD), Seg.Flat(8.4, 3, T.LAPIS), Seg.Bead(3.4, 5, T.GOLD), Seg.Pearl(4.4, 4, T.GOLD, 6, T.LAPIS), Seg.Bead(2.6, 3, T.GOLD)); Orbs(k, 4.4, T.GOLD, 11); Sphere(k);
        for (int s = -1; s <= 1; s += 2) { k.Moon(ox + s * 66, 1177, 19, .42, s > 0 ? 180 : 0, 2, 6, T.GOLD); k.Shape(Kit.Star(ox + s * 62, 1177, 9, 3, 4, 0), 3, 5, 4, 1, T.GOLD, 0); k.Scroll(ox + s * 86, 1172, s > 0 ? 40 : 140, 34, -s * 5, 2.4, 2, T.GOLD, true); k.Scroll(ox + s * 48, 1132, s > 0 ? -30 : 210, 44, s * 5.4, 2.8, 4, T.GOLD, true); k.Scroll(ox + s * 34, 1115, s > 0 ? -50 : 230, 30, s * 5.2, 2.2, 4, T.GOLD, true); }
        k.Moon(ox, 1100, 12, .44, 90, 8, 5, T.GOLD); k.Gem(ox, 1101.5, 5, 5, 11, T.GEMB, T.GOLD, 1.8); k.Lathe(ox, 1078, 1089, y => .6 + (y - 1078) * .28, y => T.GOLD, 0, 0, 8, 0);
    }
    public override void Cover(Kit k)
    {
        Slab(k, 1026, 0, 1181, 254, 0, T.MARBLE, .3); double cx = 1103.5; P2[] ni = Ogive(cx - 56, cx + 56, 12, 146, 238, 20, .72); Cut(k, ni, -30, T.STARGLASS); Frame(k, ni, 1, Seg.Bead(4, 4.5, T.GOLD), Seg.Pearl(5, 4, T.GOLD, 6.5, T.LAPIS), Seg.Bead(3.5, 4, T.GOLD));
        k.Lathe(cx, 8, 70, y => y < 16 ? 40 : y < 24 ? 32 : y < 50 ? 9 + 3 * Math.Sin(y) * .1 : 9 + (y - 50) * 1.6, y => T.GOLD, 0, 0, -26, 0); k.Disc(cx, 76, 42, 9, 0, 5, T.GLOWC, 0); k.c.lights.Add(new Light(cx, 96, 40, 150, 1.7, M.Hex(0x9affee))); k.Moon(cx, 138, 40, .42, 90, -16, 9, T.GOLD); k.Shape(Kit.Star(cx, 158, 26, 8, 8, 0), -14, 10, 9, 1, T.GOLD, 0); k.Gem(cx, 158, 7, 7, -5, T.GEMC, T.GOLD, 2.4);
        for (int s = -1; s <= 1; s += 2) { Column(k, cx + s * 68, 8.5, 0, 214, 2); k.Scroll(cx + s * 38, 224, s > 0 ? 20 : 160, 46, -s * 5.2, 2.4, 2, T.GOLD, true); } k.MouldRect(1027, 1, 1180, 253, 1, Seg.Bead(3.5, 4, T.GOLD));
    }
}
