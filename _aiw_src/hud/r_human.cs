// the Alliance: dressed grey stone, steel and gold, blue cloth with the lily, torches, and the knights who guard the gate
using System;
using System.Collections.Generic;

public class Human : Race
{
    public override string Name { get { return "human"; } }
    public override Look Mood { get { Look k = new Look(); k.key = new V(1.12, 1.05, .92); k.sky = new V(.40, .47, .60); k.ground = new V(.24, .16, .12); k.darkA = M.Hex(0x1b2540); k.darkB = M.Hex(0x0e1424); k.low = .74; k.enamel = M.Hex(0x1f4fb4); return k; } }
    static readonly V FIRE = M.Hex(0xffa040); const int BLUE = 6;
    static void Tower(Kit k, double cx, double w, double y0, double y1, double z, bool fire)          // quoins, two gold bands, a brazier
    {
        int n = (int)Math.Round((y1 - y0) / 27); double h = (y1 - y0) / n; for (int i = 0; i < n; i++) { double e = i % 2 == 0 ? 1 : .86; k.Block(cx - w * e, y0 + i * h + .7, cx + w * e, y0 + (i + 1) * h - .7, z, 13, 6, T.STONE, .5, M.Hash(i, (int)cx, 3)); }
        foreach (double b in new double[] { y0 + (y1 - y0) * .16, y0 + (y1 - y0) * .80 }) { k.MouldH(cx - w * 1.10, cx + w * 1.10, b + 9, z + 11, Seg.Bead(4, 4, T.GOLD), Seg.Flat(5, 2.5, T.ENAMEL), Seg.Bead(4, 4, T.GOLD)); k.Gem(cx, b + 2.5, 4.4, 4.4, z + 13, T.GEMB, T.GOLD, 2); }
        k.Block(cx - w * 1.22, y1 - 2, cx + w * 1.22, y1 + 11, z, 17, 5, T.STONE, .5, .3); if (!fire) return;
        k.Lathe(cx, y1 + 9, y1 + 26, y => 6 + 9 * Math.Pow(M.Sat((y - y1 - 9) / 17), 1.6), y => T.IRON, 0, 0, z + 6, 0); k.MouldH(cx - 15, cx + 15, y1 + 27, z + 16, Seg.Bead(4, 4, T.GOLD)); Part.Flame(k, cx, y1 + 24, 24, z + 8, T.GLOWR, T.GLOWY, FIRE);
    }
    static void Banner(Kit k, double cx, double w, double yt, double yb, double z, double s)           // blue cloth with a gold hem and the lily
    {
        k.Tube(new List<P2>(new P2[] { new P2(cx - w * .62, yt + 2), new P2(cx + w * .62, yt + 2) }), t => 3.4, z + 5, z + 5, 1, T.GOLD, 0); k.Disc(cx - w * .64, yt + 2, 5, 5, z + 6, 5, T.GOLD, 0); k.Disc(cx + w * .64, yt + 2, 5, 5, z + 6, 5, T.GOLD, 0);
        k.Drape(Kit.Pts(cx - w / 2, yt + 1, cx + w / 2, yt + 1, cx + w / 2, yb + w * .22, cx + w * .27, yb + w * .05, cx, yb + w * .20, cx - w * .27, yb + w * .05, cx - w / 2, yb + w * .22), z, 2.2, 3.2, .12, T.SILK, BLUE, 3.4, T.GOLD); Part.Lily(k, cx, (yt + yb) / 2 + w * .06, s, z + 7, T.GOLD);
    }
    static P2[] Arch(double cx, double w, double y0, double top) { return Ogive(cx - w / 2, cx + w / 2, y0, top - w / 2, top, 20, 0); }
    void Side(Kit k, bool rt)
    {
        Func<double, double> X = x => rt ? 1600 - x : x; double d = rt ? -1 : 1, a = Math.Min(X(-512), X(-6)), b = Math.Max(X(-512), X(-6)); Part.Wall(k, a, 0, b, 292, 54, 27, 0, 6, .6, T.STONE, rt ? 2 : 1);
        // the gate of the knight
        double nx = X(-140); P2[] ni = Arch(nx, 150, 14, 268); Part.Arc(k, nx, 193, 78, 98, 0, 180, 11, 4, 9, T.STONE, .5); for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 6; i++) k.Block(nx + s * 88 - 11, 16 + i * 29.6, nx + s * 88 + 11, 44 + i * 29.6, 4, 9, 4, T.STONE, .5, M.Hash(i, s, 8)); Cut(k, ni, -44, T.DARK); Frame(k, ni, 3, Seg.Bead(4, 4.5, T.GOLD));
        Banner(k, nx, 104, 250, 40, -40, 0); k.Shape(Kit.Pts(nx - 11, 288, nx + 11, 288, nx + 14, 266, nx, 256, nx - 14, 266), 10, 8, 6, 1, T.GOLD, 0); k.Gem(nx, 274, 5, 5, 17, T.GEMB, T.GOLD, 2);
        Pose p = new Pose(nx + d * 6, 14, 34, 1.12); p.yaw = -6; p.deep = .42; p.flip = rt; p.pick = Relief.Coin; p.oy = 6; Relief.Put(k.c, Shop.Msh("pose/a5"), p);
        k.Block(nx - 76, 3, nx + 76, 17, 2, 14, 5, T.STONE, .4, .7);
        // the outer wall: a great banner between two pilasters
        double cx = X(-398); k.Hole(cx - 92, 12, cx + 92, 270, 0, -14, T.DARK); Part.Wall(k, cx - 92, 12, cx + 92, 270, 46, 24, -14, 4, .5, T.BRICK, 3); k.MouldRect(cx - 92, 12, cx + 92, 270, 8, Seg.Bead(4, 4, T.GOLD), Seg.CoveUp(6, 5, T.STONE)); Banner(k, cx, 112, 256, 32, 4, 44); Part.Sword(k, cx - 74, 34, 78, 224, -9, T.STEEL, T.GOLD); Part.Sword(k, cx + 74, 34, 102, 224, -9, T.STEEL, T.GOLD);
        k.MouldH(a, b, 312, 3, Seg.Bead(4, 5, T.GOLD), Seg.Flat(8, 3, T.STONE), Seg.CoveDn(7, 6, T.STONE), Seg.Bead(3.4, 4, T.GOLD)); Part.Merlons(k, a + 4, b - 4, 310, 30, 13, 20, 0, T.STONE, .4); Tower(k, X(-268), 19, 0, 300, 5, true); Tower(k, X(-512), 19, 0, 300, 5, true); Tower(k, X(-13), 20, 0, 304, 5, false); k.Lathe(X(-13), 314, 338, y => 8 * (1 - Math.Pow((y - 314) / 24, 1.4)) + .6, y => T.GOLD, 0, 0, 14, 0);
    }
    static Seg[] Cornice() { return new Seg[] { Seg.Bead(4.5, 5, T.GOLD), Seg.Flat(8, 3.5, T.STONE), Seg.CoveDn(6, 6, T.STONE), Seg.Bead(3.4, 4, T.GOLD) }; }
    public override void Bottom(Kit k)
    {
        Part.Wall(k, -8, 0, 396, 300, 50, 27, 0, 6, .6, T.STONE, 4); Part.Wall(k, 390, 0, 1206, 246, 50, 27, 0, 6, .6, T.STONE, 5); Part.Wall(k, 1206, 0, 1608, 296, 50, 27, 0, 6, .6, T.STONE, 6); Side(k, false); Side(k, true);
        // map
        double[] m = Lay.MINI; k.MouldH(4, 390, 322, 3, Cornice()); Part.Merlons(k, 12, 368, 320, 30, 13, 20, 0, T.STONE, .1); k.MouldRect(m[0], m[1], m[2], m[3], 4, Seg.Bead(3.5, 4, T.GOLD), Seg.Bead(5, 5, T.STEEL)); Part.Plate(k, 304, 4, 361, 294, 3, 4, T.STEEL, 5, 2, 0); Buttons(k, 7, new Seg[] { Seg.Bead(3, 3.4, T.GOLD) }, new Seg[] { Seg.Bead(3.4, 3.8, T.GOLD) }); Part.Lily(k, 332.5, 31, 20, 8, T.GOLD);
        Tower(k, 394, 23, 0, 306, 7, true); Banner(k, 394, 32, 226, 96, 20, 12);
        // portrait
        P2[] po = Arch(507.5, 141, 62, 233); Part.Arc(k, 507.5, 162, 75, 96, 0, 180, 9, 4, 9, T.STONE, .5); for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 6; i++) k.Block(507.5 + s * 83.5 - 8.5, i * 27, 507.5 + s * 83.5 + 8.5, i * 27 + 25.6, 4, 9, 4, T.STONE, .4, M.Hash(i, s, 9)); Frame(k, po, 5, Seg.Bead(5, 5.5, T.GOLD)); k.Block(434, 0, 581, 62, 2, 4, 2, T.STEEL, 0, 0); Bars(k, 7, T.DARK, Seg.Bead(3, 3.6, T.GOLD)); Cut(k, po, Canvas.EMPTY, 0); k.Shape(Kit.Pts(495, 262, 520, 262, 517, 235, 498, 235), 9, 9, 6, 1, T.GOLD, 0); k.Gem(507.5, 249, 5.4, 5.4, 17, T.GEMB, T.GOLD, 2.2);
        // what the unit is
        foreach (double x in new double[] { 584, 1006 }) { for (int i = 0; i < 9; i++) k.Block(x + 1, i * 27.5 + .7, x + 21, i * 27.5 + 26.8, 5, 9, 4, T.STONE, .4, M.Hash(i, (int)x, 9)); foreach (double y in new double[] { 34, 196 }) { k.MouldH(x, x + 22, y + 8, 14, Seg.Bead(4, 4, T.GOLD), Seg.Flat(6, 2, T.STEEL), Seg.Bead(4, 4, T.GOLD)); Part.Rivet(k, x + 11, y + 1, 2.6, 16, T.GOLD); } }
        k.Hole(606, 0, 1006, 236, 0, -26, T.DARK); k.MouldRect(610, 3, 1002, 230, -26, Seg.Bead(3.4, 3.4, T.GOLD)); for (int s = -1; s <= 1; s += 2) { double x = 806 + s * 192; k.Scroll(x, 196, s > 0 ? 100 : 80, 56, s * 5.2, 2.5, -24, T.GOLD, true); k.Scroll(x - s * 32, 227, s > 0 ? 190 : -10, 56, s * 5.2, 2.5, -24, T.GOLD, true); }
        // bag
        k.Block(1026, 0, 1181, 256, 3, 4, 3, T.STEEL, 0, .3); k.MouldRect(1030, 235, 1177, 251, 6, Seg.Bead(2.6, 3, T.GOLD)); k.Hole(1030, 235, 1177, 251, 2, -2, T.DARK); Grid(k, Lay.SX, Lay.SY, 6, 14, T.ENAMEL, new Seg[] { Seg.Bead(3.2, 4, T.GOLD), Seg.Flat(2.4, 1.5, T.STEEL) }, delegate(double x0, double y0, double x1, double y1, int n) { double cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; k.Floor(x0, y0, x1, y1, -8, T.ENAMEL, .3); Part.Lily(k, cx, cy, 21, -8, T.GOLD); });
        Tower(k, 1206, 21, 0, 304, 7, true); Banner(k, 1206, 30, 226, 96, 20, 11);
        // orders
        k.MouldH(1226, 1596, 318, 3, Cornice()); Part.Merlons(k, 1234, 1574, 316, 30, 13, 20, 0, T.STONE, .7); k.MouldRect(1231, 10, 1577, 269, 4, Seg.Bead(3.5, 4, T.GOLD), Seg.Bead(5, 5, T.STEEL)); k.Hole(1231, 10, 1577, 269, 0, -8, T.STEEL); Grid(k, Lay.CX, Lay.CY, -8, 8, T.DARK, null, delegate(double x0, double y0, double x1, double y1, int n) { Part.Lily(k, (x0 + x1) / 2, (y0 + y1) / 2 - 2, 22, -17, T.DARK); }); for (int j = 0; j < 2; j++) for (int i = 0; i < 3; i++) Part.Rivet(k, 1317 + 87 * i, 96 + 87 * j, 2.6, -7, T.GOLD);
        // the middle: string course, battlements, the arms of the Alliance
        k.MouldH(416, 1186, 268, 3, Cornice()); Part.Merlons(k, 426, 1178, 266, 32, 14, 18, 0, T.STONE, .3); Part.Sword(k, 806 - 40, 238, 52, 96, 12, T.STEEL, T.GOLD); Part.Sword(k, 806 + 40, 238, 128, 96, 12, T.STEEL, T.GOLD); Part.Shield(k, 806, 276, 27, 18, T.SILK, BLUE, T.GOLD); Part.Lily(k, 806, 277, 14, 26, T.GOLD); Windows(k);
    }
    public override void Top(Kit k)
    {
        Part.Wall(k, -512, 1158, 2112, 1202, 58, 22, 0, 6, .5, T.STONE, 9); k.MouldH(-512, 2112, 1160, 2, Seg.Bead(4, 4.5, T.GOLD)); Rowed(k); TopRow(k, 6, 15, T.ENAMEL, T.DARK, Seg.Bead(3.2, 4, T.GOLD), Seg.Flat(2, 1.5, T.STEEL)); for (int i = 0; i < 8; i += 2) k.MouldRect(Lay.TX[i] + 6, Lay.T0 + 6, Lay.TX[i + 1] - 6, 1193, -9, Seg.Bead(1.8, 1.8, T.GOLD));
        double ox = Lay.OX, oy = Lay.OY; k.Block(690, 1162, 912, 1206, 4, 6, 4, T.STONE, .5, .2); for (int s = -1; s <= 1; s += 2) { Part.Wing(k, ox + s * 38, 1160, s, 62, 10, T.GOLD, T.GOLD); k.Scroll(ox + s * 44, 1138, s > 0 ? -46 : 226, 42, s * 5.4, 3, 8, T.GOLD, true); }
        k.MouldArc(ox, oy, 29.6, -180, 180, 12, Seg.Bead(3, 4, T.GOLD), Seg.Flat(9, 3.4, T.STEEL), Seg.Bead(4.4, 6, T.GOLD), Seg.Flat(3.4, 2, T.ENAMEL), Seg.Bead(3, 4, T.GOLD)); Orbs(k, 4.4, T.GOLD, 16); Sphere(k); k.Shape(Kit.Pts(ox - 11, 1108, ox + 11, 1108, ox + 8, 1094, ox, 1082, ox - 8, 1094), 14, 8, 6, 1, T.GOLD, 0); k.Gem(ox, 1099, 4.6, 4.6, 21, T.GEMB, T.GOLD, 1.8);
    }
    static void Rowed(Kit k) { for (int s = 0; s < 2; s++) for (int i = 0; i < 4; i++) { double x = X(s == 1, -66 - 128 * i); k.MouldRect(x - 54, 1165, x + 54, 1212, 5, Seg.Bead(3, 3.4, T.GOLD)); k.Hole(x - 54, 1165, x + 54, 1202, 0, -8, T.DARK); Part.Lily(k, x, 1182, 13, -8, T.GOLD); } }
    public override void Cover(Kit k)
    {
        double cx = 1103.5; Part.Wall(k, 1026, 0, 1181, 254, 44, 25, 0, 6, .5, T.STONE, 7); P2[] ni = Arch(cx, 118, 10, 232); Part.Arc(k, cx, 173, 60, 74, 0, 180, 9, 4, 8, T.STONE, .4); Cut(k, ni, -30, T.DARK); Frame(k, ni, 4, Seg.Bead(4, 4.6, T.GOLD)); Banner(k, cx, 86, 206, 30, -26, 0); Part.Sword(k, cx - 38, 44, 62, 150, -18, T.STEEL, T.GOLD); Part.Sword(k, cx + 38, 44, 118, 150, -18, T.STEEL, T.GOLD); Part.Shield(k, cx, 116, 44, -8, T.SILK, BLUE, T.GOLD); Part.Lily(k, cx, 119, 24, 6, T.GOLD); k.MouldRect(1029, 3, 1178, 251, 5, Seg.Bead(3.5, 4, T.GOLD));
    }
}
