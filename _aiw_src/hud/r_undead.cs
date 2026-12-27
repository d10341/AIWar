// the Scourge: black ziggurat stone, bone and iron, amethysts, the cold green light of the plague - and the king on guard with his blade
using System;
using System.Collections.Generic;

public class Undead : Race
{
    public override string Name { get { return "undead"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(.96, 1.00, 1.04); k.sky = new V(.34, .42, .56); k.ground = new V(.14, .20, .16); k.darkA = M.Hex(0x1f222a); k.darkB = M.Hex(0x0b0c11); k.enamel = M.Hex(0x4a1f7a); k.plaster = M.Hex(0x4a4a58); k.low = .72; return k; } }
    static readonly V SICK = M.Hex(0x4dff7a), VIO = M.Hex(0xb060ff);
    // a rail of long bones and knuckles with thorns
    static void Rail(Kit k, double x0, double x1, double y, double r, double z, double seed, double thorn)
    {
        int n = Math.Max(1, (int)Math.Round((x1 - x0) / 74)); double st = (x1 - x0) / n; for (int i = 0; i < n; i++) { double a = x0 + i * st, b = a + st, u = M.Hash(i, 3, (int)(seed * 97)); Part.Bone(k, a + 6, y + 1.5 * (u - .5), b - 6, y + 1.5 * (.5 - u), r, z, seed + i * .37); }
        for (int i = 0; i <= n; i++) { double x = x0 + i * st; k.Disc(x, y, r * 1.12, r * 1.42, z + 3, r * 1.0, T.BONE, i * .3); if (thorn > 0) { Part.Thorn(k, x - 5, y + r * .7, 104, thorn * (.8 + .4 * M.Hash(i, 8, 3)), r * .42, z + 5, T.BONE, 12); Part.Thorn(k, x + 5, y + r * .7, 76, thorn * (.7 + .5 * M.Hash(i, 9, 3)), r * .42, z + 6, T.BONE, -12); Part.Thorn(k, x, y + r * .9, 90, thorn * 1.18, r * .46, z + 7, T.BONE, 0); } }
        if (thorn > 0) for (int i = 0; i < n; i++) for (int j = 1; j < 3; j++) { double x = x0 + (i + j / 3.0) * st; Part.Thorn(k, x, y + r * .4, 90 + k.R(-26, 26), thorn * k.R(.45, .7), r * .30, z + 2, T.BONE, k.R(-20, 20)); }
    }
    // the leaning pillar of a ziggurat with a carved face and stones that glow
    static void Pylon(Kit k, double cx, double w0, double w1, double y0, double y1, double z, bool horns)
    {
        k.Shape(Kit.Pts(cx - w0, y0, cx + w0, y0, cx + w1, y1, cx - w1, y1), z, 13, 5, 0, T.NERUB, cx * .01); k.Shape(Kit.Pts(cx - w0 * .62, y0 + 12, cx + w0 * .62, y0 + 12, cx + w1 * .62, y1 - 14, cx - w1 * .62, y1 - 14), z + 11, 3, 3, 1, T.IRON, 0);
        for (int i = 0; i < 4; i++) { double t = (i + .5) / 4, y = y0 + 12 + (y1 - y0 - 26) * t, w = M.Mix(w0, w1, t); if (i % 2 == 0) { k.Gem(cx, y, w * .24, w * .24, z + 14, T.GEMV, T.BONE, w * .14); for (int s = -1; s <= 1; s += 2) k.Scroll(cx + s * 2, y + w * .5, s > 0 ? 40 : 140, w * 1.6, s * 5, 1.7, z + 13.6, T.BONE, true); } else Part.Glyph(k, cx, y, w * 1.1, z + 13.4, T.GLOWG, i * 7 + (int)cx); }
        for (int j = 0; j < 2; j++) { double y = j == 0 ? y0 + 6 : y1 - 8, w = j == 0 ? w0 : w1; k.Block(cx - w * 1.16, y - 7, cx + w * 1.16, y + 7, z + 3, 15, 5, T.NERUB, .6, j * .4); for (int i = -1; i <= 1; i++) Part.Rivet(k, cx + i * w * .8, y, 2.6, z + 17, T.BONE); }
        if (horns) for (int s = -1; s <= 1; s += 2) { Part.Thorn(k, cx + s * w1 * .85, y1 - 3, s > 0 ? 24 : 156, 40, 7, z + 14, T.BONE, s * 92); Part.Thorn(k, cx + s * w1 * .25, y1 + 2, 90 - s * 14, 26, 5, z + 14, T.BONE, s * 10); }
    }
    static void Skull(Kit k, double x, double y, double s, double z, int eye)             // looking at the player
    {
        k.Disc(x, y + .20 * s, .60 * s, .62 * s, z, .56 * s, T.BONE, .2); k.Shape(Kit.Pts(x - .56 * s, y + .22 * s, x - .59 * s, y - .06 * s, x - .50 * s, y - .30 * s, x - .33 * s, y - .44 * s, x - .27 * s, y - .86 * s, x - .16 * s, y - .94 * s, x + .16 * s, y - .94 * s, x + .27 * s, y - .86 * s, x + .33 * s, y - .44 * s, x + .50 * s, y - .30 * s, x + .59 * s, y - .06 * s, x + .56 * s, y + .22 * s), z, .42 * s, .34 * s, 0, T.BONE, .3);
        for (int i = -1; i <= 1; i += 2) { k.Tube(Kit.Curve(6, x + i * .04 * s, y + .06 * s, x + i * .20 * s, y + .19 * s, x + i * .42 * s, y + .22 * s), t => (.115 - .06 * t) * s, z + .42 * s, z + .38 * s, 1, T.BONE, .4); k.Tube(Kit.Curve(6, x + i * .26 * s, y - .32 * s, x + i * .42 * s, y - .26 * s, x + i * .55 * s, y - .12 * s), t => (.05 + .035 * t) * s, z + .36 * s, z + .30 * s, 1, T.BONE, .4); }
        for (int i = -1; i <= 1; i += 2) { double ex = x + i * .275 * s, ey = y - .035 * s; k.c.Draw(ex - .26 * s, ey - .24 * s, ex + .26 * s, ey + .24 * s, Canvas.OVER, delegate(double a, double b, ref Px p) { double u = (a - ex) / (.180 * s), v = (b - ey - i * (a - ex) * .34) / (.170 * s), q = Math.Pow(Math.Abs(u), 2.4) + Math.Pow(Math.Abs(v), 2.4); if (q > 1) return false; p.z = z + (.02 + .28 * q) * s; p.m = q < .10 ? eye : q < .86 ? T.BLACK : T.BONE; p.u = 0; p.v = .8 - q * 6; return true; }); }
        k.c.Draw(x - .13 * s, y - .46 * s, x + .13 * s, y - .20 * s, Canvas.OVER, delegate(double a, double b, ref Px p) { double h = (b - (y - .46 * s)) / (.26 * s), w = .11 * s * Math.Pow(1 - h, .7); if (Math.Abs(a - x) > w || Math.Abs(a - x) < .020 * s) return false; p.z = z + .16 * s; p.m = T.BLACK; return true; });
        for (int j = 0; j < 2; j++) for (int i = -3; i <= 3; i++) { double w = j == 0 ? .078 : .068, tx = x + i * w * s, ty = y - (j == 0 ? .60 : .74) * s; k.Shape(Kit.Pts(tx - .034 * s, ty + .07 * s, tx + .034 * s, ty + .07 * s, tx + .028 * s, ty - .07 * s, tx - .028 * s, ty - .07 * s), z + (.38 - .012 * i * i) * s, .085 * s, .03 * s, 0, T.BONE, i * .13); }
        k.c.Draw(x - .30 * s, y - .69 * s, x + .30 * s, y - .65 * s, Canvas.OVER, delegate(double a, double b, ref Px p) { if (Math.Abs(b - (y - .67 * s)) > .014 * s || Math.Abs(a - x) > .25 * s) return false; p.z = z + .30 * s; p.m = T.BLACK; return true; });
        k.c.Draw(x - .5 * s, y + .2 * s, x + .5 * s, y + .8 * s, Canvas.OVER, delegate(double a, double b, ref Px p) { double t; double e = Math.Min(M.Seg(a, b, x + .10 * s, y + .74 * s, x + .16 * s, y + .52 * s, out t), Math.Min(M.Seg(a, b, x + .16 * s, y + .52 * s, x + .07 * s, y + .42 * s, out t), M.Seg(a, b, x + .16 * s, y + .52 * s, x + .27 * s, y + .43 * s, out t))); if (e > .011 * s) return false; p.z -= .03 * s; p.m = T.BLACK; return true; });
    }
    static void Gothic(Kit k, double cx, double w, double y0, double top, double z, double back)             // an iron pointed window with bone ribs
    {
        P2[] ni = Ogive(cx - w / 2, cx + w / 2, y0, y0 + (top - y0) * .56, top, 20, .36); Cut(k, ni, back, T.OBSIDIAN); Frame(k, ni, z, Seg.Bead(4, 5, T.IRON), Seg.CoveUp(5, 5, T.NERUB), Seg.Bead(4.4, 5.6, T.BONE));
    }
    static V Frost(V c) { double b = Math.Max(c.z, 1e-6); return c * (.9 * M.Smooth(.62, .82, 1 - c.x / b) * M.Smooth(.10, .45, b)); }       // his eyes and the runes on Frostmourne
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); Part.Wall(k, a, 0, b, 292, 70, 40, 0, 5, .9, T.NERUB, rt ? 12 : 11);
        Slab(k, a, 0, b, 304, -20, T.BLACK, 0); double nx = X(-140); Gothic(k, nx, 172, 12, 288, 3, -46); k.MouldArc(nx, 150, 58, -180, 180, -45, Seg.Bead(3, 2.4, T.GLOWG), Seg.Flat(9, 1.2, T.IRON), Seg.Bead(3, 2.4, T.GLOWG)); for (int i = 0; i < 12; i++) Part.Glyph(k, nx + 65.5 * Math.Cos(i * Math.PI / 6 + .26), 150 + 65.5 * Math.Sin(i * Math.PI / 6 + .26), 9, -42, T.GLOWG, i + 3); k.c.lights.Add(new Light(nx, 150, 6, 130, .8, SICK));
        k.Lathe(nx, 6, 30, y => y < 16 ? 70 : 60, y => T.NERUB, 0, 0, -58, .3); for (int i = 0; i < 9; i++) Skull(k, nx - 60 + i * 15 + k.R(-3, 3), 15 + k.R(-3, 5) + (i % 2) * 7, k.R(8.5, 11), 6 + i % 3 * 3, T.BLACK);
        Pose p = new Pose(nx - d * 6, 30, 44, 2.18); p.deep = .5; p.flip = rt; p.oz = 4; p.glow = Frost; p.soft = 1; Relief.Put(k.c, Shop.Msh("pose/lichking"), p);
        double cx = X(-398); Gothic(k, cx, 178, 12, 288, 3, -30); Pose o = new Pose(cx, 26, 0, .98); o.yaw = -14; o.deep = .5; o.flip = rt; o.oz = 11; Relief.Put(k.c, Shop.Msh("own/obsidian"), o); k.c.lights.Add(new Light(cx, 200, 40, 150, .7, VIO));
        for (int s = -1; s <= 1; s += 2) { Part.Chain(k, cx + s * 84, 262, cx + s * 30, 20, -30, 15, -14, T.IRON); }
        Rail(k, a - 4, b + 4, 303, 10, 4, rt ? .7 : .2, 23); Pylon(k, X(-268), 22, 17, 0, 300, 5, true); Pylon(k, X(-512), 22, 17, 0, 300, 5, true); Pylon(k, X(-12), 21, 17, 0, 300, 6, false); Skull(k, X(-12), 310, 21, 18, T.GLOWG); Skull(k, nx, 293, 15, 12, T.GLOWG); Skull(k, cx, 293, 15, 12, T.GLOWG);
    }
    public override void Bottom(Kit k)
    {
        Slab(k, -14, 0, 400, 300, -20, T.BLACK, 0); Slab(k, 390, 0, 1210, 250, -20, T.BLACK, 0); Slab(k, 1200, 0, 1614, 296, -20, T.BLACK, 0); Part.Wall(k, -8, 0, 396, 300, 66, 40, 0, 5, .9, T.NERUB, 14); Part.Wall(k, 390, 0, 1206, 248, 66, 40, 0, 5, .9, T.NERUB, 15); Part.Wall(k, 1206, 0, 1608, 294, 66, 40, 0, 5, .9, T.NERUB, 16); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; Rail(k, 4, 378, 311, 10, 4, .4, 22); k.MouldRect(m[0], m[1], m[2], m[3], 3, Seg.Bead(4, 4.6, T.BONE), Seg.Flat(3, 2, T.IRON)); Part.Plate(k, 304, 2, 361, 296, 1, 4, T.IRON, 5, 0, .3); Buttons(k, 5, new Seg[] { Seg.Bead(3.2, 3.8, T.BONE) }, new Seg[] { Seg.Bead(4, 4.4, T.BONE) }); Skull(k, 332.5, 34, 17, 6, T.GLOWV);
        Pylon(k, 394, 26, 20, 0, 310, 6, true);
        // portrait
        P2[] po = Ogive(437, 578, 62, 158, 234, 20, .40); k.Block(428, 0, 587, 244, 0, 5, 3, T.IRON, .5, .3); Frame(k, po, 4, Seg.Bead(4.4, 5, T.IRON), Seg.Bead(4, 5, T.BONE)); for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 5; i++) { double y = 78 + i * 27, x = 507.5 + s * (i < 4 ? 74 : 66); Part.Thorn(k, x + s * 7, y, s > 0 ? 152 : 28, 23, 4.6, 8, T.BONE, s * 30); k.Disc(x + s * 8, y, 6, 6, 8, 6, T.BONE, i); }
        k.Block(430, 0, 585, 61, 1, 4, 2, T.IRON, .4, .1); Bars(k, 5, T.DARK, Seg.Bead(3.2, 3.8, T.BONE)); Cut(k, po, Canvas.EMPTY, 0); Skull(k, 507.5, 246, 17, 13, T.GLOWV);
        // what the unit is
        foreach (double x in new double[] { 595.5, 1016.5 }) { k.Block(x - 10, 0, x + 10, 248, 2, 7, 4, T.NERUB, .6, x * .01); for (int i = 0; i < 9; i++) { double y = 12 + i * 25; k.Block(x - 7, y - 8, x + 7, y + 8, 8, 7, 5, T.BONE, .5, i * .23); Part.Thorn(k, x - 5, y + 2, 168, 13, 3, 12, T.BONE, -24); Part.Thorn(k, x + 5, y + 2, 12, 13, 3, 12, T.BONE, 24); } Skull(k, x, 244, 21, 14, T.GLOWG); }
        k.Hole(608, 0, 1004, 236, 0, -26, T.DARK); k.MouldRect(613, 4, 999, 228, -26, Seg.Bead(3.4, 3.4, T.IRON)); for (int s = -1; s <= 1; s += 2) { Part.Thorn(k, 806 + s * 192, 224, s > 0 ? 200 : -20, 66, 6, -22, T.BONE, s * -30); Part.Thorn(k, 806 + s * 192, 224, s > 0 ? 250 : 290, 62, 6, -21, T.BONE, s * 30); Skull(k, 806 + s * 188, 219, 12, -18, T.BLACK); }
        // bag
        Part.Plate(k, 1027, 0, 1181, 256, 1, 4, T.IRON, 5, 0, .4); k.MouldRect(1030, 235, 1177, 251, 4, Seg.Bead(2.8, 3.2, T.BONE)); k.Hole(1030, 235, 1177, 251, 2, -4, T.DARK); Grid(k, Lay.SX, Lay.SY, 4, 12, T.PLASTER, new Seg[] { Seg.Bead(4.2, 4.6, T.BONE) }, delegate(double x0, double y0, double x1, double y1, int n) { Skull(k, (x0 + x1) / 2, (y0 + y1) / 2 + 2, 22, -9, T.BLACK); });
        Pylon(k, 1206, 24, 19, 0, 306, 6, true);
        // orders
        Rail(k, 1226, 1600, 306, 10, 4, .9, 22); k.MouldRect(1231, 10, 1577, 269, 3, Seg.Bead(4, 4.6, T.BONE), Seg.Flat(3, 2, T.IRON)); k.Hole(1231, 10, 1577, 269, 0, -8, T.IRON); Grid(k, Lay.CX, Lay.CY, -8, 9, T.DARK, null, null); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Disc(1317 + 87 * i, 96 + 87 * j, 5, 5, -9, 5, T.BONE, i + j * .3);
        // the middle: bones, and the banner skull of the Scourge between two horns
        Rail(k, 420, 1186, 259, 9.5, 4, .3, 19); for (int s = -1; s <= 1; s += 2) { Part.Thorn(k, 806 + s * 20, 264, s > 0 ? 8 : 172, 74, 9, 12, T.BONE, s * 84); Part.Thorn(k, 806 + s * 16, 258, s > 0 ? -8 : 188, 56, 7, 10, T.BONE, s * 50); } Skull(k, 806, 266, 31, 16, T.GLOWG); k.c.lights.Add(new Light(806, 262, 50, 90, .5, SICK)); Windows(k);
    }
    public override void Top(Kit k)
    {
        Slab(k, -512, 1158, 2112, 1202, -6, T.BLACK, 0); Part.Wall(k, -512, 1159, 2112, 1202, 80, 44, 0, 5, .7, T.NERUB, 19); k.Tube(new List<P2>(new P2[] { new P2(-512, 1158), new P2(2112, 1158) }), t => 5, 5, 5, .9, T.BONE, .4); TopRow(k, 6, 14, T.PLASTER, T.DARK, Seg.Bead(4, 4.6, T.IRON), Seg.Flat(1.5, 2, T.IRON)); for (int i = 1; i < 15; i += 2) if (i != 7) k.Gem((Lay.TX[i] + Lay.TX[i + 1]) / 2, 1180, 3.8, 5.6, 7, T.GEMV, T.BONE, 2);
        for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i); Part.Bone(k, x - 48, 1179, x + 48, 1179, 8, 7, i * .3 + s); Skull(k, x + (s == 1 ? 64 : -64), 1182, 14, 12, T.GLOWV); }
        double ox = Lay.OX, oy = Lay.OY; for (int s = -1; s <= 1; s += 2) { k.Block(ox + s * 84 - 24, 1161, ox + s * 84 + 24, 1204, 3, 7, 4, T.IRON, .5, .2); k.Gem(ox + s * 92, 1182, 7, 7, 11, T.GEMG, T.BONE, 3); for (int i = 0; i < 4; i++) Part.Thorn(k, ox + s * (40 - i * 5), 1176 - i * 19, (s > 0 ? 14 : 166) - s * i * 22, 46 - i * 5, 6.4 - i * .6, 14 - i, T.BONE, s * -44); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 15, Seg.Bead(3, 4, T.IRON), Seg.Flat(10, 4, T.NERUB), Seg.Bead(5.4, 7, T.BONE)); for (int i = 0; i < 16; i++) { double an = (i + .5) * Math.PI / 8; k.Disc(ox + 45.6 * Math.Cos(an), oy + 45.6 * Math.Sin(an), 5.4, 5.4, 18, 5, T.BONE, i * .2); } Orbs(k, 4.4, T.BONE, 20); Sphere(k); Skull(k, ox, 1101, 15, 22, T.GLOWG);
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5; Slab(k, 1026, 0, 1181, 254, -4, T.BLACK, 0); Part.Wall(k, 1026, 0, 1181, 254, 60, 38, 0, 5, .8, T.NERUB, 17); Gothic(k, cx, 124, 12, 240, 3, -30); k.MouldArc(cx, 122, 42, -180, 180, -29, Seg.Bead(3, 2.4, T.GLOWG), Seg.Flat(8, 1.2, T.IRON), Seg.Bead(3, 2.4, T.GLOWG)); for (int i = 0; i < 10; i++) Part.Glyph(k, cx + 49 * Math.Cos(i * Math.PI / 5 + .3), 122 + 49 * Math.Sin(i * Math.PI / 5 + .3), 8, -26, T.GLOWG, i + 11); k.c.lights.Add(new Light(cx, 122, 6, 100, .8, SICK));
        for (int s = -1; s <= 1; s += 2) { Part.Thorn(k, cx + s * 20, 130, s > 0 ? 14 : 166, 82, 10, -10, T.BONE, s * 96); Part.Thorn(k, cx + s * 16, 118, s > 0 ? -14 : 194, 56, 7.5, -12, T.BONE, s * 60); Part.Chain(k, cx + s * 58, 238, cx + s * 58, 14, 0, 15, 4, T.IRON); } Skull(k, cx, 126, 40, -8, T.GLOWG); Part.Bone(k, cx - 44, 44, cx + 44, 74, 7, -20, .3); Part.Bone(k, cx - 44, 74, cx + 44, 44, 7, -16, .6);
    }
}
