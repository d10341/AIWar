// the Kaldorei: living wood and ivy, moonstone and silver, the full moon behind the priestess, an owl on the branch
using System;
using System.Collections.Generic;

public class NightElf : Race
{
    public override string Name { get { return "nightelf"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(1.00, 1.03, 1.08); k.sky = new V(.40, .48, .66); k.ground = new V(.16, .18, .22); k.darkA = M.Hex(0x232338); k.darkB = M.Hex(0x0d0e18); k.enamel = M.Hex(0x2a3f7e); k.plaster = M.Hex(0x6c7288); k.low = .72; return k; } }
    static readonly V MOON = M.Hex(0xbfd8ff);
    static List<P2> Sway(double x0, double y0, double x1, double y1, double amp, double waves, double ph, int n)
    { List<P2> p = new List<P2>(); double dx = x1 - x0, dy = y1 - y0, l = Math.Sqrt(dx * dx + dy * dy); for (int i = 0; i <= n; i++) { double t = (double)i / n, a = amp * Math.Sin(t * waves * 2 * Math.PI + ph); p.Add(new P2(x0 + dx * t - dy / l * a, y0 + dy * t + dx / l * a)); } return p; }
    static void Trunk(Kit k, double cx, double w, double y0, double y1, double z, double seed)            // strands that wind round each other, roots, and a crown that spreads
    {
        k.Block(cx - w * .82, y0, cx + w * .82, y1, z - 6, 5, 4, T.BARK, 1, seed); for (int i = 0; i < 5; i++) { double ph = i * 1.257 + seed * 5, r = w * (.40 + .10 * M.Hash(i, 3, (int)(seed * 91))); k.Tube(Sway(cx, y0 - 4, cx + 2 * Math.Sin(seed * 9), y1 + 6, w * .60, .62, ph, 30), t => r * (1.0 + .55 * Math.Pow(1 - t, 5) + .40 * Math.Pow(t, 6)), z + 3 * Math.Cos(ph), z + 3 * Math.Cos(ph + 3.9), .8, T.BARK, seed + i * .17); }
        for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(8, cx + s * w * .3, y0 + 40, cx + s * w * .9, y0 + 18, cx + s * w * 1.55, y0 + 5, cx + s * w * 2.1, y0 + 1), t => w * .34 * (1 - .72 * t), z + 4, z, .9, T.BARK, seed + .4); k.Tube(Kit.Curve(8, cx + s * w * .3, y1 - 34, cx + s * w * .8, y1 - 14, cx + s * w * 1.5, y1 - 3, cx + s * w * 2.2, y1 + 2), t => w * .32 * (1 - .6 * t), z + 4, z + 2, .9, T.BARK, seed + .6); }
    }
    static void Vine(Kit k, List<P2> p, double z, double step, double len, double seed) { k.Tube(p, t => 1.9 * (1 - .4 * t), z, z, 1, T.BARK, seed); Part.Ivy(k, p, step, 5, len, z, 270, 95, .12); }
    static void Bough(Kit k, double x0, double x1, double y, double r, double z, double seed, double len, double dense)       // the branch along the top, heavy with ivy
    {
        List<P2> p = Sway(x0, y, x1, y, 3.4, (x1 - x0) / 170, seed * 9, (int)((x1 - x0) / 12) + 4); k.Tube(p, t => r * (.9 + .16 * Math.Sin(t * (x1 - x0) / 13 + seed)), z, z, .85, T.BARK, seed); k.Tube(Sway(x0, y - 2, x1, y - 2, 6, (x1 - x0) / 120, seed * 4 + 2, (int)((x1 - x0) / 10) + 4), t => r * .42, z + 5, z + 5, .9, T.BARK, seed + .3);
        Part.Ivy(k, Sway(x0, y + 1, x1, y + 1, 3, 3, seed, 30), 9.5 / dense, 8, len, z + 9, 285, 70, .14); Part.Ivy(k, Sway(x0, y + 8, x1, y + 8, 2, 3, seed, 30), 17 / dense, 5, len * .86, z + 7, 80, 60, .20);
    }
    static void Crescent(Kit k, double x, double y, double r, double z, int mat, double rot) { k.Moon(x, y, r, .42, rot, z, r * .34, mat); }
    static void Wisp(Kit k, double x, double y, double r, double z) { k.Disc(x, y, r, r, z, r, T.GLOWC, 0); k.c.lights.Add(new Light(x, y, z + r, r * 11, .8, M.Hex(0x8ff0ff))); }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); Slab(k, a, 0, b, 292, -40, T.DARK, .2);
        // the priestess under the full moon
        double nx = X(-140), my = 186; k.Disc(nx, my, 76, 76, -40, 9, T.MOON, 0); k.MouldArc(nx, my, 76, -180, 180, -38, Seg.Bead(4, 3.4, T.SILVER)); k.c.lights.Add(new Light(nx, my, 26, 180, .55, MOON));
        k.c.Draw(nx - 76, my - 76, nx + 76, my + 76, Canvas.OVER, delegate(double x, double y, ref Px p) { double q = (x - nx) * (x - nx) + (y - my) * (y - my); if (q > 75 * 75) return false; double c1, c2, id; M.Cell(x * .055, y * .055, 31, out c1, out c2, out id); p.z -= 2.4 * M.Smooth(.34, .10, c1) * (id > .45 ? 1 : 0) - .7 * M.Fbm(x * .05, y * .05, 3, 8); return true; });
        for (int i = 0; i < 9; i++) { double x = nx - 92 + i * 23, h = k.R(30, 62); for (int j = -2; j <= 2; j++) Part.Leaf(k, x, 4, 90 + j * 21 + k.R(-6, 6), h * (1 - .10 * Math.Abs(j)), -24 + k.R(0, 6), k.R(.02, .55), 2); }
        Pose p0 = new Pose(nx + d * 2, 14, 10, 1.72); p0.yaw = 6; p0.deep = .5; p0.flip = rt; p0.oy = 0; Relief.Put(k.c, Shop.Msh("pose/d3"), p0);
        for (int s = -1; s <= 1; s += 2) k.Tube(Kit.Curve(12, nx + s * 106, 0, nx + s * 100, 110, nx + s * 96, 200, nx + s * 58, 268, nx + s * 6, 292), t => 9 * (1 - .45 * t), 0, 2, .9, T.BARK, .3 + s * .2); for (int s = -1; s <= 1; s += 2) Vine(k, Kit.Curve(8, nx + s * 100, 60, nx + s * 105, 140, nx + s * 92, 214, nx + s * 52, 276), 8, 13, 19, .4);
        // the sentinel of old, green with age
        double cx = X(-398); k.Block(cx - 100, 8, cx + 100, 284, -34, 10, 6, T.PLASTER, .8, .3); k.Hole(cx - 86, 22, cx + 86, 268, 10, -40, T.DARK); k.MouldRect(cx - 86, 22, cx + 86, 268, -27, Seg.Bead(4, 4, T.SILVER)); k.Disc(cx + d * 28, 206, 38, 38, -40, 5, T.MOON, 0); k.c.lights.Add(new Light(cx + d * 28, 206, 20, 120, .5, MOON)); Pose p1 = new Pose(cx - d * 6, 22, 2, .83); p1.yaw = -24; p1.deep = .5; p1.flip = rt; p1.ox = -30; p1.carve = T.PLASTER; Relief.Put(k.c, Shop.Msh("stock/sentinel"), p1);
        for (int i = 0; i < 8; i++) { double x = cx - 88 + i * 25; for (int j = -1; j <= 1; j++) Part.Leaf(k, x, 6, 90 + j * 27 + k.R(-6, 6), k.R(26, 44), -4 + k.R(0, 5), k.R(.02, .55), 2); }
        Trunk(k, X(-268), 15, 0, 296, 6, rt ? .7 : .4); Trunk(k, X(-512), 15, 0, 296, 6, .2); Trunk(k, X(-13), 16, 0, 300, 8, rt ? .5 : .9); Bough(k, a - 6, b + 6, 304, 10, 6, rt ? .6 : .3, 27, 1); foreach (double x in new double[] { X(-268), X(-512), X(-13) }) { Part.Ivy(k, Sway(x - 14, 296, x + 14, 296, 2, 1, 0, 6), 4.5, 15, 29, 20, 270, 50, .14); Vine(k, Sway(x - 6, 262, x + 5, 96, 15, 1.2, x, 18), 21, 17, 17, .4); }
        Crescent(k, X(-268), 70, 13, 26, T.SILVER, 90); k.Gem(X(-268), 72, 5, 5, 28, T.GEMC, T.SILVER, 1.8);
    }
    public override void Bottom(Kit k)
    {
        Slab(k, -14, 0, 400, 300, -14, T.BARK, .2); Slab(k, 390, 0, 1210, 254, -14, T.BARK, .4); Slab(k, 1200, 0, 1614, 296, -14, T.BARK, .6); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; k.MouldRect(m[0], m[1], m[2], m[3], 0, Seg.Bead(3.6, 4, T.SILVER), Seg.Bead(8, 7, T.BARK)); Part.Plank(k, 303, 2, 361, 298, -4, 8, .3, true, T.BARK); Buttons(k, 5, new Seg[] { Seg.Bead(3, 3.6, T.SILVER) }, new Seg[] { Seg.Bead(3.8, 4.2, T.SILVER) }); Crescent(k, 332.5, 30, 15, 6, T.SILVER, 90); k.Gem(332.5, 32.5, 5.4, 5.4, 7, T.GEMC, T.SILVER, 2);
        Trunk(k, 393, 21, 0, 308, 4, .15); Bough(k, 0, 396, 313, 9, 6, .5, 26, 1); Part.Ivy(k, Sway(370, 312, 420, 304, 2, 1, 0, 6), 3.6, 16, 31, 20, 268, 50, .16); Vine(k, Sway(382, 280, 404, 60, 18, 1.4, 1, 22), 22, 15, 18, .4); Wisp(k, 395, 200, 6, 26);
        // portrait
        P2[] po = Ogive(437, 578, 62, 160, 234, 20, .10); for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(14, 507.5 + s * 80, 50, 507.5 + s * 79, 130, 507.5 + s * 72, 186, 507.5 + s * 38, 230, 507.5 - s * 10, 243), t => 8.5 * (1 - .30 * t), 4, 6, .9, T.BARK, .5 + s * .2); k.Tube(Sway(507.5 + s * 79, 56, 507.5 + s * 78, 170, 5, 1.6, s, 16), t => 4, 9, 9, .9, T.BARK, .1); k.Scroll(507.5 + s * 14, 243, s > 0 ? 40 : 140, 40, s * -5.2, 3.2, 7, T.BARK, true); }
        Frame(k, po, 1, Seg.Bead(4, 4.6, T.SILVER)); k.Block(432, 0, 583, 61, 0, 4, 3, T.BARK, .4, .7); Bars(k, 4, T.DARK, Seg.Bead(3, 3.6, T.SILVER)); Cut(k, po, Canvas.EMPTY, 0); Part.Ivy(k, Kit.Curve(8, 432, 176, 446, 214, 472, 240), 7, 6, 20, 12, 250, 60, .1); Part.Ivy(k, Kit.Curve(8, 583, 176, 569, 214, 543, 240), 7, 6, 20, 12, 290, 60, .1); Cut(k, Ogive(441, 574, 66, 160, 229, 20, .10), Canvas.EMPTY, 0); Crescent(k, 507.5, 250, 13, 14, T.SILVER, 90); k.Gem(507.5, 252, 5, 5, 16, T.GEMC, T.SILVER, 1.8);
        // what the unit is
        Trunk(k, 595, 9, 0, 250, 6, .33); Trunk(k, 1016, 9, 0, 250, 6, .77); k.Hole(609, 0, 1003, 238, 0, -26, T.DARK); k.MouldRect(613, 4, 999, 229, -26, Seg.Bead(2.6, 2.6, T.SILVER)); for (int s = -1; s <= 1; s += 2) { double x = 806 + s * 192; k.Tube(Kit.Curve(10, x, 150, x - s * 5, 196, x - s * 26, 224, x - s * 76, 227), t => 3.4 * (1 - .5 * t), -22, -22, .9, T.BARK, .3); k.Scroll(x - s * 8, 204, s > 0 ? 200 : -20, 38, s * 5, 2.4, -22, T.BARK, true); Part.Ivy(k, Kit.Curve(8, x - s * 2, 170, x - s * 8, 206, x - s * 30, 224, x - s * 66, 228), 13, 4, 17, -18, 270, 80, .12); }
        // bag
        Part.Plank(k, 1027, 0, 1181, 256, -2, 7, .8, true, T.BARK); k.MouldRect(1030, 235, 1177, 251, 4, Seg.Bead(2.6, 3, T.SILVER)); k.Hole(1030, 235, 1177, 251, 2, -5, T.DARK); Grid(k, Lay.SX, Lay.SY, 4, 12, T.PLASTER, new Seg[] { Seg.Bead(3.8, 4.4, T.SILVER) }, delegate(double x0, double y0, double x1, double y1, int n) { double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.Floor(x0, y0, x1, y1, -8, T.ENAMEL, .4); k.Disc(cx, cy, 24, 24, -8, 3, T.ENAMEL, .1); Crescent(k, cx, cy - 1, 20, -6, T.SILVER, 60); Part.Leaf(k, cx - 11, cy - 13, 48, 27, -3, .3, 1, T.SILVER, 1); });
        Trunk(k, 1206, 19, 0, 304, 4, .55);
        // orders
        k.MouldRect(1231, 10, 1577, 269, 0, Seg.Bead(3.6, 4, T.SILVER), Seg.Bead(8, 7, T.BARK)); k.Hole(1231, 10, 1577, 269, 0, -8, T.PLASTER); Grid(k, Lay.CX, Lay.CY, -8, 9, T.DARK, null, null); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) k.Gem(1317 + 87 * i, 96 + 87 * j, 3, 3, -8, T.GEMC, T.SILVER, 1.6); Bough(k, 1204, 1604, 308, 9, 6, .8, 26, 1); Part.Ivy(k, Sway(1182, 302, 1230, 308, 2, 1, 0, 6), 3.6, 16, 31, 20, 272, 50, .16); Vine(k, Sway(1212, 280, 1200, 60, 17, 1.4, 2, 22), 22, 15, 18, .4); Wisp(k, 1206, 200, 6, 26);
        // the branch in the middle and the owl on it
        Bough(k, 414, 1192, 260, 8.5, 5, .1, 23, 1); k.MouldArc(806, 288, 34, -180, 180, -6, Seg.Bead(4, 4, T.SILVER)); k.Disc(806, 288, 35, 35, -8, 8, T.MOON, 0); Pose ow = new Pose(806, 250, 34, 1.36); ow.yaw = 2; ow.deep = .5; ow.oy = 0; ow.oz = -34; ow.x0 = 774; ow.x1 = 838; Relief.Put(k.c, Shop.Msh("own/owlsc"), ow); Windows(k);
    }
    public override void Top(Kit k)
    {
        Slab(k, -512, 1158, 2112, 1202, 0, T.BARK, .3); k.Tube(Sway(-512, 1159, 2112, 1159, 1.6, 14, 0, 220), t => 5.4, 5, 5, .9, T.BARK, .6); TopRow(k, 5, 14, T.ENAMEL, T.DARK, Seg.Bead(3.4, 4, T.SILVER)); for (int i = 0; i < 8; i += 2) k.MouldRect(Lay.TX[i] + 6, Lay.T0 + 6, Lay.TX[i + 1] - 6, 1193, -9, Seg.Bead(1.6, 1.6, T.SILVER)); for (int i = 1; i < 15; i += 2) if (i != 7) k.Gem((Lay.TX[i] + Lay.TX[i + 1]) / 2, 1180, 3.2, 5, 7, T.GEMC, T.SILVER, 1.6);
        for (int s = 0; s < 2; s++) { double a = s == 0 ? -512 : 1606, b = s == 0 ? -6 : 2112; k.Tube(Sway(a, 1181, b, 1181, 9, 4, 1, 60), t => 5, 5, 5, .9, T.BARK, .2); k.Tube(Sway(a, 1181, b, 1181, -9, 4, 1, 60), t => 4, 7, 7, .9, T.BARK, .5); Part.Ivy(k, Sway(a, 1181, b, 1181, 5, 5, 0, 40), 12, 11, 21, 10, 280, 90, .12); for (int i = 0; i < 4; i++) Crescent(k, X(s == 1, -66 - 128 * i), 1181, 12, 22, T.SILVER, 90); }
        double ox = Lay.OX, oy = Lay.OY; for (int s = -1; s <= 1; s += 2) { k.Tube(Kit.Curve(10, ox + s * 114, 1186, ox + s * 84, 1172, ox + s * 58, 1176, ox + s * 40, 1160), t => 7 * (.8 + .3 * t), 6, 8, .9, T.BARK, .4); k.Tube(Kit.Curve(10, ox + s * 40, 1140, ox + s * 58, 1124, ox + s * 62, 1106, ox + s * 50, 1096), t => 5 * (1 - .7 * t), 8, 8, .9, T.BARK, .1); Part.Ivy(k, Kit.Curve(8, ox + s * 100, 1184, ox + s * 72, 1172, ox + s * 52, 1156, ox + s * 44, 1132, ox + s * 28, 1112), 4.6, 9, 22, 12, s > 0 ? 312 : 228, 50, .16); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 20, Seg.Bead(3, 4, T.SILVER), Seg.Flat(9, 4, T.PLASTER), Seg.Bead(5.4, 7, T.SILVER)); Orbs(k, 4.4, T.SILVER, 25); Sphere(k); Crescent(k, ox, 1101, 12, 24, T.SILVER, 90); k.Gem(ox, 1103, 4.6, 4.6, 26, T.GEMC, T.SILVER, 1.6);
    }
    public override void Cover(Kit k)
    {
        double cx = 1103.5; Part.Plank(k, 1027, 0, 1103, 254, 0, 7, .2, true, T.BARK); Part.Plank(k, 1104, 0, 1180, 254, 0, 7, .6, true, T.BARK); k.Disc(cx, 128, 58, 58, -6, 14, T.ENAMEL, .2); k.MouldArc(cx, 128, 56, -180, 180, 8, Seg.Bead(5, 5.4, T.SILVER)); Crescent(k, cx, 124, 46, 9, T.SILVER, 90); Pose ow = new Pose(cx, 104, 30, 1.15); ow.deep = .5; ow.oz = -34; ow.x0 = cx - 27; ow.x1 = cx + 27; ow.y0 = 137; Relief.Put(k.c, Shop.Msh("own/owlsc"), ow);
        for (int s = -1; s <= 1; s += 2) { k.Tube(Sway(cx + s * 70, -4, cx + s * 70, 258, 4, 1.6, s, 24), t => 7.5, 6, 6, .9, T.BARK, .3 + s * .1); Vine(k, Sway(cx + s * 68, 238, cx + s * 66, 14, 6, 2, s, 24), 12, 14, 17, .4); } Part.Ivy(k, Sway(1030, 246, 1178, 246, 3, 1.5, 0, 12), 6, 8, 23, 14, 275, 60, .15); Part.Ivy(k, Sway(1036, 10, 1172, 10, 3, 1.5, 0, 12), 9, 6, 19, 12, 85, 60, .12); k.Gem(cx, 38, 8, 8, 8, T.GEMC, T.SILVER, 3); k.Gem(cx, 216, 8, 8, 8, T.GEMC, T.SILVER, 3);
    }
}
