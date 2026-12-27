// the forge's shelf: leaves, feathers, crystals, bones, beams, masonry, webs and the rest that several races use
using System;
using System.Collections.Generic;

public static class Part
{
    const double D = Math.PI / 180;
    static readonly double[] IVY = { 0, 0, -.10, .16, -.06, .44, .16, .33, .30, .56, .46, .30, .62, .24, 1.02, 0 }, IVEIN = { 1.0, 0, -.04, .42, .29, .53, -.04, -.42, .29, -.53 };
    public static void Leaf(Kit k, double x, double y, double ang, double len, double z, double seed, int kind)        // kind 0 ivy, 1 almond, 2 long. LEAF colours by the seed's fraction
    { Leaf(k, x, y, ang, len, z, seed, kind, T.LEAF, 1); }
    public static void Leaf(Kit k, double x, double y, double ang, double len, double z, double seed, int kind, int mat, double bend)
    {
        double ca = Math.Cos(ang * D), sa = Math.Sin(ang * D), wid = kind == 0 ? .58 : kind == 1 ? .30 : .16, R = len * 1.04; P2[] sh = null; if (kind == 0) { sh = new P2[14]; for (int i = 0; i < 8; i++) sh[i] = new P2(IVY[2 * i], IVY[2 * i + 1]); for (int i = 1; i < 7; i++) sh[14 - i] = new P2(IVY[2 * i], -IVY[2 * i + 1]); }
        k.c.Draw(x - R, y - R, x + R, y + R, Canvas.MAX, delegate(double px, double py, ref Px p)
        {
            double a = ((px - x) * ca + (py - y) * sa) / len, b = (-(px - x) * sa + (py - y) * ca) / len, d, vein; if (a < -.12 || a > 1.03 || Math.Abs(b) > wid) return false;
            if (kind == 0) { d = -M.Poly(a, b, sh); if (d <= 0) return false; double t; vein = Math.Abs(b); for (int i = 2; i < 10; i += 2) vein = Math.Min(vein, M.Seg(a, b, .02, 0, IVEIN[i], IVEIN[i + 1], out t)); p.v = vein * 9; }
            else { if (a <= 0 || a >= 1) return false; double w = wid * Math.Pow(Math.Sin(Math.PI * Math.Pow(a, kind == 1 ? .74 : .82)), .85); if (Math.Abs(b) >= w) return false; d = w - Math.Abs(b); double q = M.Mod(a * (kind == 1 ? 8 : 14) - Math.Abs(b) * 5, 1); vein = Math.Min(Math.Abs(b), .02 + Math.Min(q, 1 - q) * .12); p.v = Math.Abs(b) / wid * 2; }
            p.z = z + len * (M.Round(d, .10, .055) + .030 * M.Smooth(.0, .07, vein) + bend * (.10 * a - .22 * a * a - .10 * b * b)); p.m = mat; p.u = a; p.s = seed; return true;
        });
    }
    public static void Ivy(Kit k, List<P2> path, double step, double band, double len, double z, double dir, double spread, double yellow)         // leaves along a path; dir = where they mostly point
    {
        double tot = Kit.Length(path), at = 0; int j = 1; double run = 0; for (double q = 0; q < tot; q += step * k.R(.6, 1.4))
        {
            while (j < path.Count - 1) { double l = Math.Sqrt((path[j].x - path[j - 1].x) * (path[j].x - path[j - 1].x) + (path[j].y - path[j - 1].y) * (path[j].y - path[j - 1].y)); if (run + l >= q) break; run += l; j++; }
            double ll = Math.Max(1e-6, Math.Sqrt((path[j].x - path[j - 1].x) * (path[j].x - path[j - 1].x) + (path[j].y - path[j - 1].y) * (path[j].y - path[j - 1].y))), t = M.Sat((q - run) / ll); double x = M.Mix(path[j - 1].x, path[j].x, t) + k.R(-band, band) * .5, y = M.Mix(path[j - 1].y, path[j].y, t) + k.R(-band, band);
            double c = k.R(0, 1); c = c < yellow ? k.R(.86, .99) : k.R(.02, .84); Leaf(k, x, y, dir + k.R(-spread, spread), len * k.R(.62, 1.15), z + k.R(0, 9), c, 0); at++;
        }
    }
    public static void Wing(Kit k, double x, double y, double dir, double s, double z, int mat, int mat2)          // dir +1 to the right. three rows of feathers, spread upwards
    {
        for (int r = 0; r < 3; r++)
        {
            int n = 9 - 2 * r; for (int i = 0; i < n; i++)
            {
                double t = (double)i / (n - 1), a = M.Mix(-34, 76, t), L = s * (1 - .27 * r) * (.52 + .52 * Math.Pow(t, .8)), bx = x + dir * s * (.05 + .30 * t), by = y + s * (.02 + .16 * t * t - .02 * r);
                Leaf(k, bx, by, dir > 0 ? a : 180 - a, L, z + r * s * .05 + i * .35, i * .11, 2, r == 2 ? mat2 : mat, .6);
            }
        }
        k.Tube(Kit.Curve(8, x, y - s * .02, x + dir * s * .16, y + s * .12, x + dir * s * .34, y + s * .20, x + dir * s * .42, y + s * .34), t => s * (.075 - .035 * t), z + s * .12, z + s * .12, .8, mat, 0);
    }
    public static void Crystal(Kit k, double x, double y, double ang, double len, double w, double z, int mat, double glow)      // a shard with three faces; glow 0..1 at its root
    {
        double ca = Math.Cos(ang * D), sa = Math.Sin(ang * D), R = len + w; double li = k.R(-.12, .12); k.c.Draw(x - R, y - R, x + R, y + R, Canvas.MAX, delegate(double px, double py, ref Px p)
        {
            double a = ((px - x) * ca + (py - y) * sa) / len, b = (-(px - x) * sa + (py - y) * ca) / (w * .5); if (a < 0 || a > 1) return false; double lim = a > .74 ? (1 - a) / .26 : .82 + .18 * a / .74; if (Math.Abs(b) >= lim) return false;
            double q = b / lim, e1 = -.30 + li, e2 = .42 + li, f; double hh; if (q < e1) { hh = (q + 1) / (e1 + 1); f = .82; } else if (q < e2) { hh = 1; f = .50; } else { hh = (1 - q) / (1 - e2); f = .16; } double ed = Math.Min(Math.Abs(q - e1), Math.Abs(q - e2)); f += .42 * M.Smooth(.10, 0, ed); if (a > .74) f += .10; f += .10 * Math.Sin(a * 23 + q * 5 + x);
            p.z = z + w * .42 * hh * lim + len * .02; p.m = mat; p.v = f; p.u = glow * (1 - M.Smooth(0, .85, a)); p.s = x * .1; return true;
        });
    }
    public static void Cluster(Kit k, double x, double y, double s, double z, int mat, int n, double spread, double lean)           // crystals that grow upwards out of one place
    {
        for (int i = 0; i < n; i++) { double t = n > 1 ? (double)i / (n - 1) * 2 - 1 : 0, l = s * (1 - .52 * Math.Abs(t)) * k.R(.82, 1.12); Crystal(k, x + t * s * .20, y - s * .05, 90 + lean - t * spread + k.R(-5, 5), l, l * k.R(.24, .34), z + 6 * (1 - Math.Abs(t)) + k.R(-1.5, 1.5), mat, .9); }
    }
    public static void Beam(Kit k, double x0, double y0, double x1, double y1, double r, double z, int mat, double seed)
    { k.Tube(new List<P2>(new P2[] { new P2(x0, y0), new P2(x1, y1) }), t => r, z, z, .62, mat, seed); }
    public static void Plank(Kit k, double x0, double y0, double x1, double y1, double z, double h, double seed, bool upright, int mat)          // a sawn board: grain along the long side, chipped edges
    {
        int sd = (int)(seed * 977) + 11; k.c.Draw(x0 - 2, y0 - 2, x1 + 2, y1 + 2, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double d = M.Box(x, y, x0, y0, x1, y1, 2) + 1.1 * M.Fbm(x * .16, y * .16, 3, sd) + .4; if (d > 0) return false; double hx = (x0 + x1) / 2, hy = (y0 + y1) / 2; p.z = z + M.Round(-d, 3.2, h) + .6 * M.Fbm(x * .03, y * .03, 2, sd + 3); p.m = mat; p.u = upright ? y : x; p.v = upright ? (x - hx) * .30 : (y - hy) * .30; p.s = seed; return true;
        });
    }
    public static void Rivet(Kit k, double x, double y, double r, double z, int mat) { k.Disc(x, y, r * 1.35, r * 1.35, z - r * .15, r * .35, mat, 0); k.Disc(x, y, r, r, z, r * .9, mat, x); }
    public static void Plate(Kit k, double x0, double y0, double x1, double y1, double z, double h, int mat, double inset, double rv, double rough)            // forged iron with rivets in the corners
    {
        k.Block(x0, y0, x1, y1, z, h, 3.2, mat, rough, x0 * .01); if (rv <= 0) return; double e = inset; Rivet(k, x0 + e, y0 + e, rv, z + h, mat); Rivet(k, x1 - e, y0 + e, rv, z + h, mat); Rivet(k, x0 + e, y1 - e, rv, z + h, mat); Rivet(k, x1 - e, y1 - e, rv, z + h, mat);
    }
    public static void Wall(Kit k, double x0, double y0, double x1, double y1, double bw, double bh, double z, double h, double rough, int mat, double seed)            // masonry
    {
        int rows = Math.Max(1, (int)Math.Round((y1 - y0) / bh)); double rh = (y1 - y0) / rows; k.Hole(x0, y0, x1, y1, 0, z - 2, mat); int sd = (int)(seed * 71) + 5;
        for (int j = 0; j < rows; j++) { double x = x0, off = (j % 2 == 0 ? .5 : 0) + M.Hash(j, sd, 3) * .22; double first = bw * (off + .2); while (x < x1 - 1) { double w = first > 0 ? first : bw * (.78 + .5 * M.Hash((int)x, j, sd)); first = 0; double b = Math.Min(x1, x + w); if (x1 - b < bw * .3) b = x1; k.Block(x + .9, y0 + j * rh + .9, b - .9, y0 + (j + 1) * rh - .9, z, h * (.75 + .5 * M.Hash((int)x + 3, j, sd + 1)), 3.6, mat, rough, M.Hash((int)x, j, sd + 2)); x = b; } }
    }
    public static void Merlons(Kit k, double x0, double x1, double y, double w, double gap, double hh, double z, int mat, double seed)          // battlements with cap stones
    {
        int n = Math.Max(1, (int)Math.Round((x1 - x0 + gap) / (w + gap))); double st = (x1 - x0 + gap) / n; for (int i = 0; i < n; i++) { double a = x0 + i * st, b = a + st - gap; k.Block(a, y - 4, b, y + hh * .62, z, 6, 3, mat, .5, M.Hash(i, 5, (int)(seed * 91))); k.Block(a - 2.4, y + hh * .55, b + 2.4, y + hh, z + 2.5, 7, 3.4, mat, .5, M.Hash(i, 9, (int)(seed * 91))); }
    }
    public static void Lily(Kit k, double x, double y, double s, double z, int mat)            // the heraldic lily
    {
        k.Shape(Kit.Pts(x, y + s, x + .17 * s, y + .62 * s, x + .20 * s, y + .30 * s, x + .09 * s, y - .02 * s, x - .09 * s, y - .02 * s, x - .20 * s, y + .30 * s, x - .17 * s, y + .62 * s), z, s * .16, s * .17, 1, mat, 0);
        for (int i = -1; i <= 1; i += 2) { k.Tube(Kit.Curve(8, x + i * .08 * s, y - .04 * s, x + i * .26 * s, y + .24 * s, x + i * .50 * s, y + .46 * s, x + i * .66 * s, y + .32 * s, x + i * .60 * s, y + .14 * s), t => s * (.10 + .045 * Math.Sin(Math.PI * t)) * (1 - .35 * t), z, z, .9, mat, 0); k.Tube(Kit.Curve(6, x + i * .06 * s, y - .12 * s, x + i * .16 * s, y - .30 * s, x + i * .34 * s, y - .44 * s), t => s * .085 * (1 - .6 * t), z, z, .9, mat, 0); }
        k.Shape(Kit.Pts(x, y - .12 * s, x + .10 * s, y - .34 * s, x, y - .62 * s, x - .10 * s, y - .34 * s), z, s * .12, s * .12, 1, mat, 0); k.Block(x - .26 * s, y - .13 * s, x + .26 * s, y - .03 * s, z + s * .05, s * .12, s * .05, mat, 0, 0);
    }
    public static void Sword(Kit k, double x, double y, double ang, double len, double z, int blade, int hilt)            // x, y is the pommel
    {
        double ca = Math.Cos(ang * D), sa = Math.Sin(ang * D); Func<double, double, P2> q = (a, b) => new P2(x + (a * ca - b * sa) * len, y + (a * sa + b * ca) * len); double w = .042;
        k.Shape(new P2[] { q(.24, -w), q(.90, -w * .8), q(1, 0), q(.90, w * .8), q(.24, w) }, z, len * .035, w * len, 1, blade, 0); k.Tube(new List<P2>(new P2[] { q(.02, 0), q(.24, 0) }), t => len * .024, z, z, .9, T.LEATHER, 0); k.Tube(new List<P2>(new P2[] { q(.215, -.135), q(.245, 0), q(.215, .135) }), t => len * .026, z + 1, z + 1, 1, hilt, 0); P2 e = q(0, 0); k.Disc(e.x, e.y, len * .042, len * .042, z, len * .04, hilt, 0);
    }
    public static void Axe(Kit k, double x, double y, double ang, double len, double z, int blade, bool twin)             // x, y the foot of the shaft
    {
        double ca = Math.Cos(ang * D), sa = Math.Sin(ang * D); Func<double, double, P2> q = (a, b) => new P2(x + (a * ca - b * sa) * len, y + (a * sa + b * ca) * len); Plankish(k, q(0, 0), q(1, 0), len * .028, z, T.WOOD);
        for (int i = -1; i <= (twin ? 1 : -1); i += 2) { List<P2> o = new List<P2>(); for (int e = 0; e <= 10; e++) { double t = e / 10.0 * 2 - 1; o.Add(q(.80 + .20 * t, i * (.235 - .115 * t * t))); } for (int e = 0; e <= 8; e++) { double t = 1 - e / 8.0 * 2; o.Add(q(.80 + (.045 + .115 * t * t) * Math.Sign(t) * (Math.Abs(t) < .01 ? 0 : 1), i * (.025 + .075 * t * t))); } k.Shape(o.ToArray(), z + 1, len * .042, len * .060, 1, blade, i); }
        k.Tube(new List<P2>(new P2[] { q(.72, 0), q(.88, 0) }), t => len * .042, z + 3, z + 3, .9, T.IRON, 0); k.Disc(q(1, 0).x, q(1, 0).y, len * .03, len * .03, z + 1, len * .03, T.IRON, 0); for (int i = 0; i < 4; i++) { P2 a = q(.08 + .05 * i, -.03), b = q(.08 + .05 * i + .02, .03); k.Tube(new List<P2>(new P2[] { a, b }), t => len * .016, z + 2, z + 2, .9, T.LEATHER, 0); }
    }
    static void Plankish(Kit k, P2 a, P2 b, double r, double z, int mat) { k.Tube(new List<P2>(new P2[] { a, b }), t => r, z, z, .9, mat, .4); }
    public static void Flame(Kit k, double x, double y, double s, double z, int hot, int core, V light)          // tongues of fire and their light
    {
        for (int i = -2; i <= 2; i++) { double h = s * (1 - .24 * Math.Abs(i)) * k.R(.85, 1.1), a = x + i * s * .17, l = i * s * .05; k.Shape(Kit.Pts(a - s * .16, y + s * .06, a - s * .20, y + h * .30, a - s * .06 + l, y + h * .62, a + l * 2 + k.R(-2, 2), y + h, a + s * .10 + l, y + h * .58, a + s * .19, y + h * .26, a + s * .13, y), z - Math.Abs(i), 3, s * .14, 0, hot, i); }
        k.Shape(Kit.Pts(x - s * .12, y + s * .04, x - s * .14, y + s * .24, x, y + s * .62, x + s * .13, y + s * .22, x + s * .10, y + s * .02), z + 2, 3, s * .1, 0, core, 0); k.c.lights.Add(new Light(x, y + s * .4, z + s * .7, s * 5.4, 1.1, light));
    }
    public static void Scallop(Kit k, double cx, double cy, double r, double z, int mat, int n, double a0, double a1)             // the fan of a sea shell
    {
        k.c.Draw(cx - r * 1.05, cy - r * 1.05, cx + r * 1.05, cy + r * 1.05, Canvas.MAX, delegate(double x, double y, ref Px p)
        {
            double a = Math.Atan2(y - cy, x - cx) / D, q = Math.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy)); a = M.Mod(a - a0, 360); if (a > a1 - a0) return false; double t = a / (a1 - a0) * n, f = Math.Abs(Math.Sin(Math.PI * t)), lim = r * (.93 + .07 * Math.Sqrt(f)); if (q > lim) return false;
            double g = q / r, bow = Math.Sin(Math.PI * Math.Min(1, g * .62 + .10)); p.z = z + r * .16 * bow + r * .050 * Math.Sqrt(f) * M.Smooth(.10, .5, g) + .7 * Math.Sin(g * 34) * M.Smooth(.3, .6, g); p.m = mat; p.u = a; p.v = q; p.s = .2; return true;
        });
    }
    public static void Web(Kit k, double cx, double cy, double a0, double a1, int n, double r, int rings, double z, double thick)          // a spider's web, its threads sag towards the middle
    {
        P2[,] g = new P2[n + 1, rings + 2]; for (int i = 0; i <= n; i++) { double a = (a0 + (a1 - a0) * (i + k.R(-.14, .14)) / n) * D, R = r * k.R(.90, 1.08); for (int j = 0; j <= rings + 1; j++) { double q = R * Math.Pow((double)j / (rings + 1), .84); g[i, j] = new P2(cx + q * Math.Cos(a), cy + q * Math.Sin(a)); } k.Tube(new List<P2>(new P2[] { g[i, 0], g[i, rings + 1] }), t => thick, z, z, 1, T.WEB, 0); }
        for (int j = 1; j <= rings; j++) for (int i = 0; i < n; i++) { P2 a = g[i, j], b = g[i + 1, j]; double mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2; mx += (cx - mx) * .13; my += (cy - my) * .13; k.Tube(Kit.Curve(5, a.x, a.y, mx, my, b.x, b.y), t => thick * .72, z, z, 1, T.WEB, 0); }
    }
    public static void Leg(Kit k, double[] xy, double r, double z, int mat, double lift)            // a jointed spider's leg through its joints
    {
        int n = xy.Length / 2; for (int i = 0; i < n - 1; i++)
        {
            double ax = xy[2 * i], ay = xy[2 * i + 1], bx = xy[2 * i + 2], by = xy[2 * i + 3], q = r * (1 - .24 * i), dx = bx - ax, dy = by - ay, l = Math.Sqrt(dx * dx + dy * dy); bool last = i == n - 2; double nx = -dy / l, ny = dx / l;
            k.Tube(Kit.Curve(6, ax, ay, (ax + bx) / 2 + nx * l * .06, (ay + by) / 2 + ny * l * .06, bx, by), t => last ? q * (.95 - .86 * t) : q * (.62 + .42 * Math.Sin(Math.PI * M.Sat(t * .9 + .12)) - .12 * t), z + lift * Math.Sin(Math.PI * i / Math.Max(1, n - 1)), z + lift * Math.Sin(Math.PI * (i + 1) / Math.Max(1, n - 1)), 1, mat, i); if (!last) k.Disc(bx, by, q * .74, q * .74, z + lift * Math.Sin(Math.PI * (i + 1) / Math.Max(1, n - 1)) + q * .25, q * .7, mat, i);
            for (int j = 1; j < 5; j++) { double t = j / 5.0, s = q * (last ? 1.0 - t : .9); double px = ax + dx * t, py = ay + dy * t; k.Tube(new List<P2>(new P2[] { new P2(px + nx * q * .4, py + ny * q * .4), new P2(px + nx * (q * .7 + s) + dx / l * s, py + ny * (q * .7 + s) + dy / l * s) }), u => q * .17 * (1 - u) + .15, z + 1, z, 1, mat, 0); }
        }
    }
    public static void Tentacle(Kit k, double[] xy, double r0, double r1, double z, int mat, int cup, double side)            // an arm with suckers on one side
    {
        List<P2> p = Kit.Curve(10, xy); double tot = Kit.Length(p); k.Tube(p, t => M.Mix(r0, r1, Math.Pow(t, .85)) * (1 + .035 * Math.Sin(t * tot / 3.0)), z, z + 2, 1, mat, side); double at = 0, next = r0 * .8; if (cup > 0) for (int i = 1; i < p.Count; i++)
            {
                double dx = p[i].x - p[i - 1].x, dy = p[i].y - p[i - 1].y, l = Math.Sqrt(dx * dx + dy * dy); at += l; if (at < next) continue; double t = at / tot, r = M.Mix(r0, r1, Math.Pow(t, .85)); if (r < 1.5) break; next = at + r * .86; double nx = -dy / l * side, ny = dx / l * side, x = p[i].x + nx * r * .52, y = p[i].y + ny * r * .52;
                k.Disc(x, y, r * .36, r * .36, z + r * .72 + 2 * t, r * .22, cup, 0); double q = r * .19; k.c.Draw(x - q, y - q, x + q, y + q, Canvas.OVER, delegate(double a, double b, ref Px o) { if ((a - x) * (a - x) + (b - y) * (b - y) > q * q) return false; o.z -= r * .16; o.m = mat; return true; });
            }
    }
    public static void Eye(Kit k, double x, double y, double r, double z, int ball, int iris, int lid, double look, bool slit)             // look = turns the iris sideways
    {
        for (int i = 0; i < 3; i++) k.MouldArc(x, y, r * (.96 + .24 * i), -180, 180, z - i * r * .10, Seg.Bead(r * .30, r * (.34 - .07 * i), lid)); k.Disc(x, y, r, r, z, r * .80, ball, 0); double ix = x + look * r * .28, q = r * .56;
        k.c.Draw(ix - q, y - q, ix + q, y + q, Canvas.OVER, delegate(double a, double b, ref Px p) { double e = Math.Sqrt((a - ix) * (a - ix) + (b - y) * (b - y)) / q; if (e > 1) return false; double w = slit ? Math.Abs(a - ix) / (q * .24) : Math.Abs(a - ix) / (q * .42), h = Math.Abs(b - y) / (q * (slit ? .92 : .42)); p.m = w * w + h * h < 1 ? T.BLACK : e > .90 ? lid : iris; p.u = 0; p.v = .55 - e * .7 + .22 * Math.Sin(Math.Atan2(b - y, a - ix) * 22); return true; });
    }
    public static void Glyph(Kit k, double x, double y, double s, double z, int mat, int seed)                 // an angular rune
    {
        seed = Math.Abs(seed); double[] gx = { -.34, 0, .34 }, gy = { -.5, -.17, .17, .5 }; P2 a = new P2(x + gx[(int)(M.Hash(seed, 1, 5) * 3)] * s, y - .5 * s); for (int i = 0; i < 4; i++) { P2 b = new P2(x + gx[(int)(M.Hash(seed, i, 7) * 3)] * s, y + gy[Math.Min(3, i + (int)(M.Hash(seed, i, 8) * 2))] * s); if (Math.Abs(a.x - b.x) + Math.Abs(a.y - b.y) < .1) continue; k.Tube(new List<P2>(new P2[] { a, b }), t => s * .065, z, z, .5, mat, 0); a = b; }
        k.Tube(new List<P2>(new P2[] { new P2(x + gx[(seed % 3)] * s, y + .1 * s), new P2(x + gx[(seed + 1) % 3] * s, y + .42 * s) }), t => s * .055, z, z, .5, mat, 0);
    }
    public static void Sun(Kit k, double x, double y, double r, int n, double z, int mat, bool wavy)                   // a disc with straight and flaming rays
    {
        for (int i = 0; i < n; i++)
        {
            double a = 360.0 * i / n + 90, L = r * (i % 2 == 0 ? 1.0 : .72), ca = Math.Cos(a * D), sa = Math.Sin(a * D); if (i % 2 == 1 && wavy) { List<P2> p = new List<P2>(); for (int j = 0; j <= 12; j++) { double t = j / 12.0, q = r * .40 + (L - r * .40) * t, b = r * .05 * Math.Sin(t * 6.5); p.Add(new P2(x + q * ca - b * sa, y + q * sa + b * ca)); } k.Tube(p, t => r * .070 * (1 - t) + .3, z, z, .9, mat, i); }
            else { double w = r * .10; k.Shape(new P2[] { new P2(x + r * .38 * ca - w * sa, y + r * .38 * sa + w * ca), new P2(x + L * ca, y + L * sa), new P2(x + r * .38 * ca + w * sa, y + r * .38 * sa - w * ca) }, z, r * .07, w, 1, mat, i); }
        }
        k.MouldArc(x, y, r * .34, -180, 180, z, Seg.Bead(r * .10, r * .09, mat)); k.Disc(x, y, r * .35, r * .35, z, r * .16, mat, 0);
    }
    public static void Bone(Kit k, double x0, double y0, double x1, double y1, double r, double z, double seed)            // a long bone with its knuckles
    {
        double dx = x1 - x0, dy = y1 - y0, l = Math.Sqrt(dx * dx + dy * dy), nx = -dy / l, ny = dx / l, bow = l * .02 * Math.Sin(seed * 9); k.Tube(Kit.Curve(8, x0, y0, (x0 + x1) / 2 + nx * bow, (y0 + y1) / 2 + ny * bow, x1, y1), t => r * (.66 + .50 * Math.Pow(Math.Abs(2 * t - 1), 3.2)), z, z, .95, T.BONE, seed); foreach (double e in new double[] { 0, 1 }) { double px = x0 + dx * e, py = y0 + dy * e; for (int i = -1; i <= 1; i += 2) k.Disc(px + nx * i * r * .62, py + ny * i * r * .62, r * .74, r * .74, z + r * .3, r * .8, T.BONE, seed); }
    }
    public static void Thorn(Kit k, double x, double y, double ang, double len, double r, double z, int mat, double bend)       // spikes, horns, tusks
    {
        double a = ang * D; List<P2> p = new List<P2>(); int n = 14; double px = x, py = y; for (int i = 0; i <= n; i++) { p.Add(new P2(px, py)); a += bend * D / n; px += len / n * Math.Cos(a); py += len / n * Math.Sin(a); } k.Tube(p, t => r * (1 - .93 * Math.Pow(t, 1.15)), z, z + 1, .95, mat, x * .13 + y * .07);
    }
    public static void Chain(Kit k, double x0, double y0, double x1, double y1, double sag, double s, double z, int mat)
    {
        List<P2> p = Kit.Curve(12, x0, y0, (x0 + x1) / 2, (y0 + y1) / 2 - sag, x1, y1); double tot = Kit.Length(p), at = 0; int j = 1, i = 0; for (double q = 0; q < tot; q += s * .78, i++)
        {
            double l = 0; while (j < p.Count - 1) { l = Math.Sqrt((p[j].x - p[j - 1].x) * (p[j].x - p[j - 1].x) + (p[j].y - p[j - 1].y) * (p[j].y - p[j - 1].y)); if (at + l >= q) break; at += l; j++; }
            l = Math.Max(1e-6, Math.Sqrt((p[j].x - p[j - 1].x) * (p[j].x - p[j - 1].x) + (p[j].y - p[j - 1].y) * (p[j].y - p[j - 1].y))); double t = M.Sat((q - at) / l), x = M.Mix(p[j - 1].x, p[j].x, t), y = M.Mix(p[j - 1].y, p[j].y, t), a = Math.Atan2(p[j].y - p[j - 1].y, p[j].x - p[j - 1].x);
            if (i % 2 == 0) { List<P2> r = new List<P2>(); for (int e = 0; e <= 16; e++) { double b = e * Math.PI / 8, u = s * .52 * Math.Cos(b), v = s * .33 * Math.Sin(b); r.Add(new P2(x + u * Math.Cos(a) - v * Math.Sin(a), y + u * Math.Sin(a) + v * Math.Cos(a))); } k.Tube(r, u => s * .115, z, z, 1, mat, 0); }
            else k.Tube(new List<P2>(new P2[] { new P2(x - s * .42 * Math.Cos(a), y - s * .42 * Math.Sin(a)), new P2(x + s * .42 * Math.Cos(a), y + s * .42 * Math.Sin(a)) }), u => s * .13, z + s * .12, z + s * .12, 1, mat, 0);
        }
    }
    public static void Arc(Kit k, double cx, double cy, double r0, double r1, double a0, double a1, int n, double z, double h, int mat, double rough)       // the stones of an arch
    {
        for (int i = 0; i < n; i++) { double a = a0 + (a1 - a0) * i / n, b = a0 + (a1 - a0) * (i + 1) / n, m = (a + b) / 2, sd = M.Hash(i, 3, (int)(cx + cy)); k.c.Draw(cx - r1 - 2, cy - r1 - 2, cx + r1 + 2, cy + r1 + 2, Canvas.MAX, delegate(double x, double y, ref Px p) { double q = Math.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy)), an = M.Mod(Math.Atan2(y - cy, x - cx) / D - a, 360); if (an > b - a) return false; double e = Math.Min(Math.Min(an, b - a - an) * D * q - .9, Math.Min(q - r0, r1 - q)) - rough * (M.Fbm(x * .13, y * .13, 3, 71 + i) * 1.5 + .3); if (e <= 0) return false; p.z = z + M.Round(e, 3.4, h * (.85 + .3 * sd)); p.m = mat; p.u = x; p.v = y; p.s = sd; return true; }); }
    }
    public static void Shield(Kit k, double x, double y, double s, double z, int field, double fseed, int rim)                 // a heater shield, x y its middle
    {
        P2[] o = new P2[23]; for (int i = 0; i <= 20; i++) { double t = i / 20.0 * 2 - 1; o[i] = new P2(x + .80 * s * t * Math.Pow(1 - .0 * t, 1), y + s * (-1.0 + 1.32 * Math.Pow(Math.Abs(t), 1.75))); } o[21] = new P2(x + .80 * s, y + .86 * s); o[22] = new P2(x - .80 * s, y + .86 * s); k.Shape(o, z, s * .16, s * .5, 2, rim, 0);
        P2 c = new P2(x, y); P2[] q = new P2[23]; for (int i = 0; i < 23; i++) q[i] = new P2(x + (o[i].x - x) * .84, y + (o[i].y - y) * .84); k.c.Draw(x - s, y - s, x + s, y + s, Canvas.OVER, delegate(double a, double b, ref Px p) { double d = -M.Poly(a, b, q); if (d <= 0) return false; p.z = z + s * .10 + M.Round(d, s * .5, s * .10); p.m = field; p.u = a; p.v = b; p.s = fseed; return true; });
    }
}
