// the Naga: a drowned palace - shells, pearls, coral, bronze gone green, serpents round the columns, light falling through the water
using System;
using System.Collections.Generic;

public class Naga : Race
{
    public override string Name { get { return "naga"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(.94, 1.03, 1.02); k.sky = new V(.30, .54, .60); k.ground = new V(.08, .24, .26); k.darkA = M.Hex(0x11303a); k.darkB = M.Hex(0x061218); k.enamel = M.Hex(0x0c5964); k.plaster = M.Hex(0x4f7f7c); k.low = .74; return k; } }
    static readonly V SEA = M.Hex(0x58ffe8);
    static Func<double, double, double> Dia(double w, double per) { return delegate(double al, double ac) { double e = Math.Abs(M.Mod(al, per) - per / 2), f = Math.Abs(ac - w / 2); return M.Sat((1.0 - (e / (per * .27) + f / (w * .40))) * 5); }; }           // lozenges in a band
    static void Scales(Kit k, double x0, double y0, double x1, double y1, double s, double z, int mat, double seed)          // skin of a serpent: rows that lie over each other
    {
        k.c.Draw(x0, y0, x1, y1, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double h = s * .52, best = -1e9; int r0 = (int)Math.Floor(y / h); for (int r = r0 - 1; r <= r0 + 2; r++) { double off = (r & 1) == 0 ? 0 : s / 2, i = Math.Round((x - off) / s), dx = x - i * s - off, dy = y - r * h, d = Math.Sqrt(dx * dx + dy * dy * .82) / (s * .60); if (d > 1 || dy > s * .25) continue; double zz = z - dy * .16 + s * .16 * Math.Sqrt(1 - d * d) - s * .03 * Math.Exp(-dx * dx / (s * s * .004)); if (zz > best) { best = zz; p.z = zz; p.m = mat; p.u = x; p.v = y; p.s = seed + .9 * M.Hash((int)i, r, 5); } } return best > -1e8;
        });
    }
    static void Coral(Kit k, double x, double y, double ang, double len, double r, double z, int depth, double seed)
    {
        double a = ang * Math.PI / 180, b = (ang + k.R(-20, 20)) * Math.PI / 180, x1 = x + len * Math.Cos(b), y1 = y + len * Math.Sin(b); k.Tube(Kit.Curve(6, x, y, x + len * .5 * Math.Cos(a), y + len * .5 * Math.Sin(a), x1, y1), t => r * (1 - .26 * t), z, z + 1, 1, T.CORAL, seed); k.Disc(x1, y1, r * .84, r * .84, z + 1, r * .74, T.CORAL, seed); if (depth <= 0) return; int n = k.R(0, 1) < .45 ? 3 : 2;
        for (int i = 0; i < n; i++) Coral(k, x1, y1, ang + (i - (n - 1) / 2.0) * (n == 3 ? 38 : 46) + k.R(-9, 9), len * k.R(.62, .82), r * .76, z + .6, depth - 1, seed);
    }
    static void Reef(Kit k, double x, double y, double s, double z, int n, double lean) { for (int i = 0; i < n; i++) { double q = n > 1 ? (double)i / (n - 1) - .5 : 0; Coral(k, x + q * s * .7, y, 90 - q * 70 + lean, s * (.36 - .12 * Math.Abs(q)), s * .062, z + k.R(0, 5), 2, .1 + .33 * ((i + (int)Math.Abs(x)) % 3)); } }
    static void Waves(Kit k, double x0, double x1, double y, double h, double z, int mat, double dir)              // waves that break, one behind the other
    {
        double P = h * 1.62; int n = Math.Max(1, (int)Math.Round((x1 - x0) / P)); P = (x1 - x0) / n; for (int i = 0; i < n; i++)
        {
            double bx = dir > 0 ? x0 + i * P : x1 - i * P; Func<double, double> X = t => bx + dir * t * P; k.Tube(Kit.Curve(7, X(-.12), y, X(.28), y + .08 * h, X(.62), y + .34 * h, X(.80), y + .72 * h, X(.62), y + 1.02 * h, X(.38), y + .86 * h, X(.42), y + .60 * h, X(.56), y + .66 * h), t => h * (.17 - .125 * t), z, z + 3, .85, mat, .2); k.Tube(Kit.Curve(7, X(.10), y - .02 * h, X(.50), y + .12 * h, X(.86), y + .46 * h, X(.94), y + .84 * h), t => h * (.10 - .075 * t), z - 2, z - 2, .85, mat, .6); k.Gem(X(.50), y + .76 * h, h * .085, h * .085, z + 4, T.PEARL, T.NONE, 0);
        }
    }
    static void Coil(Kit k, double cx, double w, double y0, double y1, int turns, double r, double z, double dir, double seed)       // the turns of a serpent in front of a column
    {
double h = (y1 - y0) / turns, R = w + r * .42; for (int i = 0; i < turns; i++)
        {
            List<P2> q = new List<P2>(), e = new List<P2>(); List<double> qz = new List<double>(), ez = new List<double>(); double g = 1 - .30 * i / turns; for (int j = 0; j <= 20; j++) { double f = -1.95 + 3.9 * j / 20, px = cx + dir * R * Math.Sin(f), py = y0 + (i + .40 + f * .159) * h, pz = z - w * 1.05 + R * 1.12 * Math.Cos(f); q.Add(new P2(px, py)); qz.Add(pz); e.Add(new P2(px, py - r * g * .10)); ez.Add(pz + r * g * .66); }
            k.Track(q, qz, t => r * g, 1.0, T.SCALE, seed + i * .07); k.Track(e, ez, t => r * g * .36, .7, T.CORAL, .4);
        }
    }
    static void Snake(Kit k, double x, double y, double dir, double s, double z)              // the head of a sea serpent, dir +1 looks right
    {
        Func<double, double> X = q => x + dir * q * s; k.Shape(Kit.Pts(X(-.50), y + .10 * s, X(-.30), y + .34 * s, X(.05), y + .38 * s, X(.40), y + .24 * s, X(.72), y + .10 * s, X(.74), y - .02 * s, X(.30), y - .06 * s, X(-.10), y - .14 * s, X(-.46), y - .20 * s), z + 2, s * .26, s * .20, 0, T.SCALE, .3); k.Shape(Kit.Pts(X(-.40), y - .16 * s, X(-.05), y - .18 * s, X(.30), y - .22 * s, X(.62), y - .24 * s, X(.40), y - .36 * s, X(-.05), y - .38 * s, X(-.42), y - .30 * s), z, s * .20, s * .14, 0, T.SCALE, .7); k.Gem(X(.10), y + .17 * s, s * .085, s * .085, z + s * .24, T.GEMY, T.BRONZE, s * .035);
        for (int i = 0; i < 3; i++) Part.Thorn(k, X(.62 - .20 * i), y + .00 * s, 270, s * (.20 - .04 * i), s * .045, z + s * .10, T.BONE, 0); for (int i = 0; i < 5; i++) Part.Thorn(k, X(-.42 + .10 * i), y + (.16 + .06 * i) * s, dir > 0 ? 150 - i * 12 : 30 + i * 12, s * (.44 - .04 * i), s * .055, z + 1, T.CORAL, dir * 20);
    }
    static void Shell(Kit k, double x, double y, double r, double z, bool pearl) { Part.Scallop(k, x, y, r, z, T.SHELL, 9, 6, 174); k.Shape(Kit.Pts(x - r * .42, y - r * .16, x + r * .42, y - r * .16, x + r * .20, y + r * .20, x - r * .20, y + r * .20), z + 1, r * .16, r * .10, 0, T.SHELL, .4); if (pearl) k.Gem(x, y + r * .12, r * .21, r * .21, z + r * .20, T.PEARL, T.BRONZE, r * .06); }
    static void Trident(Kit k, double x, double y0, double y1, double s, double z, int mat)
    {
        double b = y1 - s; k.Tube(new List<P2>(new P2[] { new P2(x, y0), new P2(x, b) }), t => s * .055, z, z, 1, mat, 0); k.MouldArc(x, b + s * .30, s * .30, 180, 360, z, Seg.Bead(s * .12, s * .10, mat)); for (int i = -1; i <= 1; i++) { double px = x + i * s * .36, h = i == 0 ? 1.0 : .82; k.Tube(new List<P2>(new P2[] { new P2(px, b + (i == 0 ? 0 : .28) * s), new P2(px, b + h * s * .72) }), t => s * .058, z, z, 1, mat, 0); k.Shape(Kit.Pts(px, b + h * s, px + s * .12, b + (h - .34) * s, px + s * .045, b + (h - .28) * s, px - s * .045, b + (h - .28) * s, px - s * .12, b + (h - .34) * s), z + 1, s * .10, s * .08, 1, mat, 0); } k.Gem(x, b + s * .02, s * .13, s * .13, z + s * .08, T.GEMC, mat, s * .05);
    }
    static void Column(Kit k, double cx, double w, double y0, double y1, double z, double dir, double seed, bool shell)
    {
        k.Lathe(cx, y0, y1, y => { double t = (y - y0) / (y1 - y0); return w * (t < .06 ? 1.30 : t < .10 ? 1.16 : t > .955 ? 1.34 : t > .915 ? 1.18 : 1.0 - .10 * t); }, y => { double t = (y - y0) / (y1 - y0); return t < .10 || t > .915 ? T.BRONZE : T.PLASTER; }, 9, 1.0, z, seed); Coil(k, cx, w, y0 + (y1 - y0) * .13, y0 + (y1 - y0) * .80, (int)Math.Round((y1 - y0) / 66), w * .40, z + w * 1.0, dir, seed); Snake(k, cx - dir * w * .10, y0 + (y1 - y0) * .84, dir, w * 1.45, z + w * 1.15); if (shell) Shell(k, cx, y1 - 2, w * 1.55, z + 8, true);
    }
    static void Sea(Kit k, double cx, double cy, double r) { k.c.lights.Add(new Light(cx, cy, 60, r, .55, SEA)); }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); Slab(k, a, 0, b, 296, -10, T.BRONZE, .2); Scales(k, a, 4, b, 290, 24, 0, T.SCALE, .1);
        double nx = X(-140); P2[] ni = Ogive(nx - 90, nx + 90, 12, 176, 290, 22, .0); Cut(k, ni, -46, T.WATER); Frame(k, ni, 2, Seg.Bead(4, 5, T.BRONZE), Seg.Pearl(7, 6, T.PEARL, 9.5, T.BRONZE), Seg.Bead(4, 5, T.BRONZE)); Part.Scallop(k, nx, 74, 138, -44, T.SHELL, 13, 12, 168); Sea(k, nx, 200, 190); Stand(k, "pose/f1", nx + d * 3, 10, 18, 262, 6, .5, rt, 0, null); for (int s = -1; s <= 1; s += 2) Reef(k, nx + s * 70, 8, 60, 6, 3, -s * 8);
        double cx = X(-398); ni = Ogive(cx - 92, cx + 92, 12, 176, 290, 22, .0); Cut(k, ni, -46, T.WATER); Frame(k, ni, 2, Seg.Bead(4, 5, T.BRONZE), Seg.Pearl(7, 6, T.PEARL, 9.5, T.BRONZE), Seg.Bead(4, 5, T.BRONZE)); Sea(k, cx, 200, 190); Stand(k, "own/tidalg", cx, 12, 4, 238, -10, .5, rt, 0, null); for (int s = -1; s <= 1; s += 2) Reef(k, cx + s * 72, 8, 74, 4, 3, -s * 6);
        k.MouldH(a - 6, b + 6, 304, 4, Seg.Bead(5, 5, T.BRONZE), Seg.Inlay(8, 2, T.ENAMEL, T.BRONZE, Dia(8, 15)), Seg.Bead(4, 4, T.BRONZE)); Waves(k, a - 4, b + 4, 303, 27, 10, T.SHELL, d); Column(k, X(-268), 17, 0, 300, 10, d, .2, true); Column(k, X(-512), 17, 0, 300, 10, d, .5, true); Column(k, X(-12), 16, 0, 302, 12, -d, .8, true);
    }
    public override void Bottom(Kit k)
    {
        Scales(k, -8, 0, 398, 304, 24, 0, T.SCALE, .3); Scales(k, 390, 0, 1210, 252, 24, 0, T.SCALE, .5); Scales(k, 1200, 0, 1608, 300, 24, 0, T.SCALE, .7); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; k.MouldH(0, 380, 312, 4, Seg.Bead(4, 4, T.BRONZE), Seg.Inlay(6, 2, T.ENAMEL, T.BRONZE, Dia(8, 15)), Seg.Bead(4, 4, T.BRONZE)); Waves(k, 6, 374, 311, 25, 10, T.SHELL, 1); k.MouldRect(m[0], m[1], m[2], m[3], 5, Seg.Bead(3.6, 4.4, T.BRONZE), Seg.Pearl(5.6, 4.6, T.PEARL, 8, T.BRONZE)); Part.Plate(k, 303, 2, 361, 297, 4, 5, T.BRONZE, 5, 0, .3); Buttons(k, 11, new Seg[] { Seg.Bead(3, 3.6, T.SHELL) }, new Seg[] { Seg.Pearl(6, 5, T.PEARL, 8, T.BRONZE) }); Shell(k, 332.5, 24, 19, 12, true);
        Column(k, 394, 21, 0, 306, 10, 1, .1, true);
        // portrait
        P2[] po = Ogive(437, 578, 62, 160, 234, 22, .0); k.Block(428, 0, 587, 62, 3, 6, 4, T.BRONZE, .4, .5); Part.Scallop(k, 507.5, 168, 92, 3, T.SHELL, 15, 14, 166); Frame(k, po, 6, Seg.Bead(4, 5, T.BRONZE), Seg.Pearl(6, 5.4, T.PEARL, 8.6, T.BRONZE), Seg.Bead(3, 4, T.BRONZE)); Bars(k, 9, T.DARK, Seg.Bead(3, 3.8, T.SHELL)); Cut(k, po, Canvas.EMPTY, 0); k.Gem(507.5, 243, 9, 9, 16, T.PEARL, T.BRONZE, 3); for (int s = -1; s <= 1; s += 2) Reef(k, 507.5 + s * 73, 62, 44, 12, 2, s * 10); Cut(k, Ogive(441, 574, 62, 160, 230, 22, .0), Canvas.EMPTY, 0);
        // what the unit is
        foreach (double x in new double[] { 595.5, 1016.5 }) { double q = x < 806 ? 1 : -1; k.Lathe(x, 0, 250, y => y < 14 || y > 238 ? 11.5 : 9, y => y < 14 || y > 238 ? T.BRONZE : T.PLASTER, 7, .8, 4, .3); Coil(k, x, 9, 24, 206, 6, 4.2, 12, q, x * .01); Snake(k, x, 218, q, 15, 15); } k.Hole(608, 0, 1004, 238, 0, -26, T.DARK); k.MouldRect(613, 4, 999, 229, -26, Seg.Bead(2.6, 2.8, T.BRONZE)); for (int s = -1; s <= 1; s += 2) { double x = 806 + s * 192; Part.Scallop(k, x, 224, 27, -24, T.SHELL, 7, s > 0 ? 184 : 270, s > 0 ? 270 : 356); k.Gem(x - s * 3, 221, 5, 5, -18, T.PEARL, T.BRONZE, 2); }
        // bag
        Part.Plate(k, 1027, 0, 1181, 256, 3, 5, T.BRONZE, 5, 0, .8); k.MouldRect(1030, 235, 1177, 251, 9, Seg.Bead(2.6, 3, T.SHELL)); k.Hole(1030, 235, 1177, 251, 2, -2, T.DARK); Grid(k, Lay.SX, Lay.SY, 8, 14, T.ENAMEL, new Seg[] { Seg.Bead(3.8, 4.4, T.SHELL) }, delegate(double x0, double y0, double x1, double y1, int n) { double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.Floor(x0, y0, x1, y1, -6, T.WATER, 0); Shell(k, cx, cy - 12, 25, -5, true); });
        Column(k, 1206, 20, 0, 304, 10, -1, .6, true);
        // orders
        k.MouldH(1222, 1602, 306, 4, Seg.Bead(4, 4, T.BRONZE), Seg.Inlay(6, 2, T.ENAMEL, T.BRONZE, Dia(8, 15)), Seg.Bead(4, 4, T.BRONZE)); Waves(k, 1228, 1596, 305, 25, 10, T.SHELL, -1); k.MouldRect(1231, 10, 1577, 269, 5, Seg.Bead(3.6, 4.4, T.BRONZE), Seg.Pearl(5.6, 4.6, T.PEARL, 8, T.BRONZE)); k.Hole(1231, 10, 1577, 269, 0, -8, T.BRONZE); Grid(k, Lay.CX, Lay.CY, -8, 9, T.DARK, null, null); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Gem(1317 + 87 * i, 96 + 87 * j, 3.4, 3.4, -8, T.PEARL, T.BRONZE, 1.6);
        // the middle: a trident before a great shell, serpents at its sides
        k.MouldH(414, 1192, 262, 5, Seg.Bead(4, 4.4, T.BRONZE), Seg.Inlay(6, 2, T.ENAMEL, T.BRONZE, Dia(8, 15)), Seg.Bead(4, 4.4, T.BRONZE)); Waves(k, 424, 730, 261, 21, 11, T.SHELL, 1); Waves(k, 882, 1184, 261, 21, 11, T.SHELL, -1); Part.Scallop(k, 806, 258, 66, 6, T.SHELL, 13, 4, 176); for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(10, 806 + s * 14, 254, 806 + s * 44, 250, 806 + s * 66, 262, 806 + s * 58, 284, 806 + s * 70, 298), t => 9 * (1 - .25 * t), 14, 18, 1, T.SCALE, .4); Snake(k, 806 + s * 78, 302, s, 25, 18); } Trident(k, 806, 236, 338, 58, 24, T.GOLD); Sea(k, 806, 280, 90); Windows(k);
    }
    public override void Top(Kit k)
    {
        Scales(k, -512, 1158, 2112, 1202, 20, 0, T.SCALE, .4); k.Tube(new List<P2>(new P2[] { new P2(-512, 1159), new P2(2112, 1159) }), t => 4.6, 6, 6, .9, T.BRONZE, .4); TopRow(k, 8, 15, T.ENAMEL, T.DARK, Seg.Bead(3.6, 4.2, T.BRONZE), Seg.Pearl(4.6, 4, T.PEARL, 7.4, T.BRONZE)); for (int i = 1; i < 15; i += 2) if (i != 7) k.Gem((Lay.TX[i] + Lay.TX[i + 1]) / 2, 1180, 4, 4, 12, T.PEARL, T.BRONZE, 1.6);
        for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i); Shell(k, x, 1172, 20, 8, true); double x2 = X(s == 1, -2 - 128 * i); if (i > 0) { Snake(k, x2 - 14, 1181, -1, 17, 8); Snake(k, x2 + 14, 1181, 1, 17, 8); } }
        double ox = Lay.OX, oy = Lay.OY; Part.Scallop(k, ox, oy - 6, 66, 4, T.SHELL, 17, 182, 358); for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(10, ox + s * 38, 1170, ox + s * 62, 1184, ox + s * 82, 1174, ox + s * 92, 1180), t => 6.4 * (1 - .2 * t), 12, 12, 1, T.SCALE, .4); Snake(k, ox + s * 101, 1181, s, 19, 13); Reef(k, ox + s * 48, 1138, 30, 10, 2, 0); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 16, Seg.Bead(3, 4, T.BRONZE), Seg.Flat(9, 4, T.ENAMEL), Seg.Pearl(6.4, 6, T.PEARL, 9.2, T.BRONZE)); Orbs(k, 4.4, T.BRONZE, 21); Sphere(k); k.Gem(ox, 1101, 8, 8, 22, T.PEARL, T.BRONZE, 3);
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5; Part.Plate(k, 1026, 0, 1181, 254, 0, 5, T.BRONZE, 6, 0, .2); P2[] ni = Ogive(cx - 62, cx + 62, 14, 150, 238, 22, .0); Cut(k, ni, -34, T.WATER); Frame(k, ni, 5, Seg.Bead(3.6, 4.4, T.BRONZE), Seg.Pearl(5.6, 5, T.PEARL, 8.4, T.BRONZE)); Sea(k, cx, 170, 130); Part.Scallop(k, cx, 84, 72, -32, T.SHELL, 13, 8, 172); for (int s = -1; s <= 1; s += 2) { Reef(k, cx + s * 40, 14, 52, -14, 3, -s * 8); k.Tube(Kit.Curve(10, cx + s * 4, 46, cx + s * 40, 60, cx + s * 44, 96, cx + s * 20, 116, cx + s * 30, 138), t => 8 * (1 - .2 * t), -12, -8, 1, T.SCALE, .4); Snake(k, cx + s * 38, 146, s, 24, -8); } Trident(k, cx, 26, 222, 74, -4, T.GOLD);
    }
}
