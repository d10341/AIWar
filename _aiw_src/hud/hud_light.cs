// the HUD forge, second half: what the materials look like, and the light
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Threading.Tasks;

public static class T                                               // the materials
{
    public const int NONE = 0, MARBLE = 1, GOLD = 2, LAPIS = 3, STARGLASS = 4, BLACK = 5, NIGHT = 6, SILVER = 7, IRON = 8, STONE = 9, BRICK = 10,
        WOOD = 11, BONE = 12, LEATHER = 13, CLOTH = 14, LEAF = 15, BARK = 16, VOIDROCK = 17, CRYSTAL = 18, FLESH = 19, CORAL = 20, SHELL = 21, BRONZE = 22,
        SCALE = 23, WATER = 24, CHITIN = 25, WEB = 26, NERUB = 27, SUNSTONE = 28, SILK = 29, OBSIDIAN = 30, SAND = 31, PEARL = 32, FUR = 33, ICE = 34, STEEL = 35, DARK = 36, PLASTER = 37, ENAMEL = 38, MOON = 39, RIFT = 46, VEYE = 47, ROSE = 48, CUP = 49,
        GEMB = 40, GEMR = 41, GEMG = 42, GEMV = 43, GEMC = 44, GEMY = 45, GLOWB = 50, GLOWG = 51, GLOWV = 52, GLOWR = 53, GLOWY = 54, GLOWC = 55, EGG = 56, GLASS = 57, MODEL = 60;
}

public struct Sm { public double x, y, u, v, s, z, cav, big, ao; public int m; }
public struct Mt { public V col, em; public double spec, gloss, metal, wrap; }

public class Look                                                      // the mood of one race
{
    public V key = new V(1.10, 1.04, .94), sky = new V(.42, .47, .58), ground = new V(.20, .17, .16);
    public V L = new V(-.34, .74, .58).Unit(); public double ao = 1.0, shadow = .72, low = .70, sat = 1.06, contrast = 1.10, gain = 1.0, bloom = .55, edge = .55, dirt = .8;
    public V darkA = M.Hex(0x1c1f26), darkB = M.Hex(0x0c0d11), plaster = M.Hex(0x8a8378), enamel = M.Hex(0x1c49a8);        // the quiet ground behind texts and buttons; a wall of one's own colour
    public Func<int, V, V> tint;                                      // last word on a material's colour
    public V glint = new V(.66, .84, 1.10);                           // the sky that a figure with soft edges mirrors
}

public static class Mats
{
    public static V DarkA, DarkB, Plaster, Enamel;
    static V H(int c) { return M.Hex(c); }
    static readonly V White = new V(1, 1, 1);
    // small roughness of the surface, in texels of height
    public static double Bump(ref Sm p)
    {
        double x = p.x, y = p.y;
        switch (p.m)
        {
            case T.MARBLE: return .16 * M.Fbm(x * .16, y * .16, 2, 3);
            case T.GOLD: case T.SILVER: case T.BRONZE: case T.STEEL: return .13 * M.Fbm(x * .33, y * .33, 3, 5) + .05 * M.Ns(x * 1.1, y * 1.1, 9);
            case T.IRON: return .42 * M.Fbm(x * .24, y * .24, 3, 5) + .12 * M.Ns(x * .9, y * .9, 9);
            case T.STONE: { double a, b, c; M.Cell(x * .045 + p.s, y * .045, 21, out a, out b, out c); return 1.25 * M.Fbm(x * .13, y * .13, 4, 11) + .35 * M.Ns(x * .7, y * .7, 12) - 1.1 * M.Smooth(.07, 0, b - a) * M.Smooth(-.1, .5, M.Ns(x * .02, y * .02, 77)); }
            case T.BRICK: return .95 * M.Fbm(x * .15, y * .15, 4, 11) + .4 * M.Ns(x * .8, y * .8, 12);
            case T.LAPIS: return .06 * M.Ns(x * .4, y * .4, 4);
            case T.WOOD: case T.BARK:
                {
                    double g = M.Fbm(p.u * .018 + p.s * 13, p.v * .42 + 1.2 * M.Ns(p.u * .012, p.v * .05, 31 + (int)(p.s * 50)), 4, 33); return (p.m == T.BARK ? 2.6 : 1.05) * g + .22 * M.Ns(x * .7, y * .7, 5);
                }
            case T.BONE: return .55 * M.Fbm(p.u * .05 + p.s * 7, p.v * 2.4, 3, 41) + .5 * M.Fbm(x * .1, y * .1, 3, 42) - .9 * Math.Pow(M.Ridge(p.u * .03 + p.s * 3, p.v * 1.1, 3, 43), 9);
            case T.LEATHER: { double a, b, c; M.Cell(x * .22, y * .22, 51, out a, out b, out c); return .5 * M.Smooth(0, .3, b - a) + .5 * M.Fbm(x * .04, y * .04, 3, 52); }
            case T.VOIDROCK: { double a, b, c; M.Cell(x * .05, y * .05, 61, out a, out b, out c); return 1.6 * M.Ridge(x * .05, y * .05, 4, 62) + .5 * M.Fbm(x * .3, y * .3, 3, 63) - 1.6 * M.Smooth(.09, 0, b - a); }
            case T.OBSIDIAN: return .5 * M.Ridge(x * .045, y * .045, 3, 66) + .12 * M.Fbm(x * .4, y * .4, 2, 67);
            case T.FLESH: return .55 * M.Fbm(x * .16, y * .16, 3, 71) + .3 * M.Ns(x * .5, y * .5, 72);
            case T.CORAL: { double a, b, c; M.Cell(x * .42, y * .42, 81, out a, out b, out c); return -.95 * M.Smooth(.34, .10, a) + .4 * M.Fbm(x * .1, y * .1, 3, 82); }
            case T.SHELL: return .18 * M.Fbm(x * .2, y * .2, 3, 91);
            case T.NERUB: { double a, b, c; M.Cell(x * .035 + p.s, y * .035, 95, out a, out b, out c); return 1.0 * M.Fbm(x * .11, y * .11, 4, 96) + .4 * M.Ns(x * .6, y * .6, 97) - 1.2 * M.Smooth(.06, 0, b - a); }
            case T.SCALE: { double a, b, c; M.Cell(x * .30, y * .30, 87, out a, out b, out c); return -.55 * M.Smooth(.22, .02, b - a) + .2 * M.Fbm(x * .1, y * .1, 3, 88); }
            case T.EGG: return .5 * M.Ridge(x * .09 + p.s * 7, y * .09, 3, 531);
            case T.CHITIN: return .35 * M.Fbm(x * .09, y * .3, 3, 99) + .15 * M.Ns(x * .8, y * .8, 98);
            case T.SAND: return .75 * M.Fbm(x * .1, y * .1, 4, 101) + .3 * M.Ns(x * .9, y * .9, 102);
            case T.SUNSTONE: return .3 * M.Fbm(x * .12, y * .12, 3, 105) + .1 * M.Ns(x * .7, y * .7, 106);
            case T.CLOTH: case T.SILK: return .10 * Math.Sin(x * 2.1) * Math.Sin(y * 2.1) + .25 * M.Fbm(x * .06, y * .02, 3, 111);
            case T.FUR: return 1.7 * M.Fbm(p.u * .10, p.v * 5.5, 3, 113);
            case T.ICE: return .8 * M.Ridge(x * .05, y * .03, 3, 115);
            case T.DARK: return .55 * M.Fbm(x * .07, y * .07, 4, 121) + .16 * M.Ns(x * .7, y * .7, 122);
            case T.PLASTER: return .5 * M.Fbm(x * .09, y * .09, 4, 123) + .16 * M.Ns(x * .8, y * .8, 124);
        }
        return 0;
    }
    static V Gem(double u, double v, V dark, V mid, V lit, out V em, double glow)
    {
        double r = Math.Sqrt(u * u + v * v), g = M.Sat(.5 + .5 * (u * .42 - v * .85)); V c = V.Mix(dark, mid, M.Smooth(.18, .62, g)); c = V.Mix(c, lit, M.Smooth(.58, 1.0, g) * (1 - M.Smooth(.78, 1, r)));
        c = c * (1 - .55 * M.Smooth(.80, 1, r)); double a = (u + .34) / .34, b = (v - .42) / .22, h = Math.Exp(-(a * a + b * b) * 1.1); c = c + White * (.95 * h);
        a = (u - .38) / .16; b = (v + .48) / .12; c = c + lit * (.5 * Math.Exp(-(a * a + b * b))); em = c * glow; return c;
    }
    static double Stars(double x, double y, double k, int s, double few)
    {
        int i = (int)Math.Floor(x * k), j = (int)Math.Floor(y * k); if (M.Hash(i, j, s) > few) return 0; double a = (i + .2 + .6 * M.Hash(i, j, s + 1)) / k - x, b = (j + .2 + .6 * M.Hash(i, j, s + 2)) / k - y, q = .45 + 1.0 * Math.Pow(M.Hash(i, j, s + 3), 3);
        double d = a * a + b * b; return Math.Exp(-d / (q * q)) * (.35 + .65 * M.Hash(i, j, s + 4)) + (q > 1.0 ? .4 * Math.Exp(-Math.Abs(a) * 1.0 - Math.Abs(b) * 5) + .4 * Math.Exp(-Math.Abs(b) * 1.0 - Math.Abs(a) * 5) : 0);
    }
    public static double StarField(double x, double y) { return M.Sat(Stars(x, y, .070, 201, .42) + Stars(x, y, .20, 211, .20) * .42); }
    static V Metal(V a, V b, V c, ref Sm p, out double dummy) { dummy = 0; double n = M.Fbm(p.x * .07, p.y * .07, 3, 17); V k = V.Mix(a, b, M.Sat(.45 + n * .8)); return V.Mix(k, c, M.Sat(-p.cav * 1.3 + (1 - p.ao) * .75)); }
    public static void Eval(ref Sm p, ref Mt o)
    {
        double x = p.x, y = p.y, q; o.em = new V(0, 0, 0); o.spec = .15; o.gloss = 18; o.metal = 0; o.wrap = 0; o.col = White;
        double gv = p.v < -1 || p.v > 1 ? .15 : p.v * .5 + .1, n1 = M.Fbm(x * .02 + p.s * 3.1, y * .02, 4, 301), n2 = M.Fbm(x * .09, y * .09, 3, 302);
        switch (p.m)
        {
            case T.MARBLE:
                {
                    double wp = M.Fbm(x * .012 + p.s, y * .012, 3, 311) * 2.2, v = Math.Pow(M.Ridge(x * .011 + wp + p.s * 5, y * .016 + wp * .7, 3, 312), 11), v2 = Math.Pow(M.Ridge(x * .034 + wp, y * .03 - wp, 3, 315), 13);
                    o.col = V.Mix(H(0xdcdae2), H(0xb4bad2), M.Sat(.45 + n1 * 1.2)); o.col = V.Mix(o.col, H(0x8d97b8), M.Sat(v * .9 + v2 * .45)); o.col = V.Mix(o.col, H(0xf2e6d6), M.Sat(n2 * .55)); o.spec = .30; o.gloss = 34; break;
                }
            case T.GOLD: o.col = Metal(H(0xf4b942), H(0xffd878), H(0x5c2a0c), ref p, out q); o.metal = 1; o.spec = .9; o.gloss = 26; break;
            case T.SILVER: o.col = Metal(H(0xb9c4d8), H(0xe6ecf6), H(0x2c3142), ref p, out q); o.metal = 1; o.spec = .9; o.gloss = 28; break;
            case T.STEEL: o.col = Metal(H(0x8e98a8), H(0xb9c2cf), H(0x1c2029), ref p, out q); o.metal = 1; o.spec = .8; o.gloss = 22; break;
            case T.IRON: o.col = Metal(H(0x565a63), H(0x7c7f86), H(0x231a15), ref p, out q); o.col = V.Mix(o.col, H(0x7a4422), M.Sat(n2 * 1.2 - .1) * .5); o.metal = .75; o.spec = .5; o.gloss = 14; break;
            case T.BRONZE: o.col = Metal(H(0xc58a43), H(0xe0b06a), H(0x4a2a14), ref p, out q); o.col = V.Mix(o.col, H(0x2f9a86), M.Sat(.15 + n2 * 1.1 - p.cav * .9 + (1 - p.ao) * .6)); o.metal = .8; o.spec = .7; o.gloss = 20; break;
            case T.LAPIS:
                {
                    o.col = V.Mix(H(0x1a3f9c), H(0x0d1f66), M.Sat(.5 + n1 * 1.4)); o.col = V.Mix(o.col, H(0x3f78d8), M.Sat(n2 * 1.1 - .12)); double a, b, c; M.Cell(x * .33, y * .33, 325, out a, out b, out c);
                    if (c > .82 && a < .2) o.col = V.Mix(o.col, H(0xf0c860), .85); o.spec = .55; o.gloss = 40; break;
                }
            case T.STARGLASS:
                {
                    double nb = M.Fbm(x * .013, y * .013, 4, 331), nc = M.Fbm(x * .02 + 9, y * .02, 4, 332); V c = V.Mix(H(0x070a20), H(0x101a4a), M.Sat(.5 + nb * 1.3)); c = V.Mix(c, H(0x3a2a78), M.Sat(nc * 1.2 - .05) * .8); c = V.Mix(c, H(0x1f5fa8), M.Sat(nb * nc * 3) * .6);
                    double st = StarField(x, y); o.col = c * .6; o.em = c * .42 + new V(.75, .85, 1) * (st * .9); o.spec = .5; o.gloss = 60; break;
                }
            case T.NIGHT:
                {
                    double nb = M.Fbm(x * .011, y * .011, 4, 341); V c = V.Mix(H(0x05070f), H(0x0d1433), M.Sat(.5 + nb * 1.2)); o.col = c; double st = Stars(x, y, .075, 343, .42) * .28; o.em = c * .35 + new V(.6, .7, 1) * st; o.spec = 0; break;
                }
            case T.BLACK: o.col = new V(.0016, .0016, .0020); o.spec = 0; break;
            case T.DARK: o.col = V.Mix(DarkA, DarkB, M.Sat(.5 + n1 * .75)); o.col = V.Mix(o.col, DarkA * 1.35, M.Sat(n2 * .4)); o.spec = .05; o.gloss = 10; break;
            case T.ENAMEL: o.col = V.Mix(Enamel, Enamel * .45, M.Sat(.42 + n1 * 1.2)); o.col = V.Mix(o.col, Enamel * 1.5, M.Sat(n2 * .6)); o.spec = .5; o.gloss = 30; break;
            case T.MOON: o.col = V.Mix(H(0xe6eefc), H(0xb4c2e0), M.Sat(.45 + n1 * 1.3 + n2 * .4)); o.em = o.col * .20; o.spec = .05; o.wrap = .3; break;
            case T.RIFT:
                {
                    double r = Math.Sqrt(p.u * p.u + p.v * p.v), an = Math.Atan2(p.v, p.u) + 2.6 * Math.Log(r + .06); double w1 = M.Fbm(Math.Cos(an) * 1.7 + 5, Math.Sin(an) * 1.7 + r * 2.2, 4, 501), arm = Math.Pow(M.Sat(.5 + .5 * Math.Sin(an * 3 + w1 * 3.2)), 2.2), rim = M.Smooth(.10, .30, r) * (1 - M.Smooth(.62, 1.02, r)); V c = V.Mix(H(0x3a0f86), H(0xb45cff), arm); c = V.Mix(c, H(0x5ce0ff), M.Sat(w1 * 1.2 - .1) * .35);
                    o.col = c * .15; o.em = c * (rim * (.10 + 1.05 * arm)) + H(0xe8c8ff) * (.75 * Math.Exp(-Math.Pow((r - .20) / .055, 2)) * (.6 + .5 * w1)) + H(0x12052c) * (.7 * (1 - M.Smooth(.9, 1, r))); double st = StarField(x * 1.3, y * 1.3); o.em = o.em + new V(.8, .7, 1) * (st * .7 * M.Smooth(.3, .6, r)); if (r < .16) { o.em = o.em * M.Smooth(.05, .16, r); } o.spec = 0; break;
                }
            case T.VEYE: { double r = Math.Sqrt(p.u * p.u + p.v * p.v), an = Math.Atan2(p.v, p.u), vn = Math.Pow(M.Ridge(an * 2.2 + 9, r * 1.3 + an * .6, 3, 521), 7) * M.Smooth(.42, .95, r); o.col = V.Mix(H(0x3a1470), H(0x120524), M.Smooth(.45, 1.0, r)); o.em = H(0x8a34e8) * (.30 * (1 - M.Smooth(.40, .95, r))) + H(0xd070ff) * (vn * .5); o.spec = 1.0; o.gloss = 60; break; }
            case T.ROSE: o.col = Metal(H(0xd9a58e), H(0xf4cdb8), H(0x43202c), ref p, out q); o.metal = 1; o.spec = .9; o.gloss = 26; break;
            case T.CUP: o.col = V.Mix(H(0xb79be0), H(0x7d62b4), M.Sat(.5 + n2)); o.spec = .4; o.gloss = 20; o.wrap = .25; break;
            case T.EGG: { double r = Math.Sqrt(p.u * p.u + p.v * p.v), vn = Math.Pow(M.Ridge(x * .09 + p.s * 7, y * .09, 3, 531), 9); o.col = V.Mix(H(0xd9dfc4), H(0x7c9a8c), M.Sat(.35 + n2 * .8 + r * .35)); o.col = V.Mix(o.col, H(0x4a6d74), M.Sat(vn * .8)); o.em = H(0x3fd6b8) * (.30 * (1 - M.Smooth(.0, .9, r))); o.spec = .6; o.gloss = 30; o.wrap = .3; break; }
            case T.GLASS: { V[] g = { H(0x1f78c8), H(0x58b8ea), H(0xb4e2f4), H(0xf6b93a), H(0xf08a2a), H(0xfbe7ae) }; V c = g[((int)(p.s + .01)) % 6]; double w = .74 + .5 * M.Fbm(x * .05 + p.s, y * .05, 3, 541); o.col = c * (.45 * w); o.em = c * (.40 * w * w); o.spec = .8; o.gloss = 40; break; }
            case T.PLASTER: o.col = V.Mix(Plaster, Plaster * .55, M.Sat(.45 + n1 * 1.2)); o.col = V.Mix(o.col, Plaster * 1.35, M.Sat(n2 * .7)); o.spec = .1; o.gloss = 12; break;
            case T.STONE: o.col = V.Mix(H(0x7b7f86), H(0x55585f), M.Sat(.5 + n1 * 1.3 + (p.s % 1 - .5) * .5)); o.col = V.Mix(o.col, H(0x9a948a), M.Sat(n2 * .8)); o.spec = .10; o.gloss = 10; break;
            case T.BRICK: o.col = V.Mix(H(0x6d6a6c), H(0x4d4a50), M.Sat(.5 + n1 + (p.s % 1 - .5) * .9)); o.col = V.Mix(o.col, H(0x8a6a58), M.Sat(n2 * .9)); o.spec = .08; o.gloss = 9; break;
            case T.WOOD:
                {
                    double g = M.Fbm(p.u * .018 + p.s * 13, p.v * .42 + 1.2 * M.Ns(p.u * .012, p.v * .05, 31 + (int)(p.s * 50)), 4, 33); o.col = V.Mix(H(0x6b3d1f), H(0x3a1d0e), M.Sat(.5 - g * 1.4)); o.col = V.Mix(o.col, H(0x9a6232), M.Sat(g * 1.2 + n1 * .5)); o.spec = .12; o.gloss = 12; break;
                }
            case T.BARK:
                {
                    double g = M.Fbm(p.u * .018 + p.s * 13, p.v * .42 + 1.2 * M.Ns(p.u * .012, p.v * .05, 31 + (int)(p.s * 50)), 4, 33); o.col = V.Mix(H(0x6a4a34), H(0x2e1d16), M.Sat(.5 - g * 1.5)); o.col = V.Mix(o.col, H(0x8d6b4c), M.Sat(g * 1.3 + n1 * .4)); o.col = V.Mix(o.col, H(0x5a4a5e), M.Sat(n2 * .7)); o.spec = .08; o.gloss = 9; break;
                }
            case T.BONE: o.col = V.Mix(H(0xd9c9a2), H(0xa08a62), M.Sat(.45 + n1 * 1.2 + n2 * .6)); o.col = V.Mix(o.col, H(0x4b3622), M.Sat((1 - p.ao) * 1.0 - p.cav * 1.1)); o.spec = .22; o.gloss = 18; o.wrap = .15; break;
            case T.LEATHER: o.col = V.Mix(H(0x5a3a26), H(0x2e1c13), M.Sat(.5 + n1 * 1.4)); o.col = V.Mix(o.col, H(0x7d5433), M.Sat(n2 * .9)); o.spec = .16; o.gloss = 14; break;
            case T.CLOTH: { int k = ((int)p.s) % 6; V a = k == 0 ? H(0x1c3f9e) : k == 1 ? H(0x9e1c1c) : k == 2 ? H(0x5a1f7a) : k == 3 ? H(0x1d6b4a) : k == 4 ? H(0xb08a3a) : H(0x24304f); o.col = V.Mix(a, a * .45, M.Sat(.4 + n1 * 1.2)); o.col = V.Mix(o.col, a * 1.5, M.Sat(n2 * .5)); o.spec = .06; o.gloss = 8; o.wrap = .2; break; }
            case T.SILK: { int k = ((int)p.s) % 6; V a = k == 0 ? H(0x2346b8) : k == 1 ? H(0xb01c22) : k == 2 ? H(0x6a2a9a) : k == 3 ? H(0x159a92) : k == 4 ? H(0xc79a45) : H(0x1c2a5c); o.col = V.Mix(a, a * .5, M.Sat(.4 + n1)); o.spec = .35; o.gloss = 9; o.wrap = .15; break; }
            case T.LEAF:
                {
                    double k = p.s % 1; V a = k < .6 ? V.Mix(H(0x4f8a1e), H(0x2f6a1a), k / .6) : k < .85 ? V.Mix(H(0x7fae2c), H(0x4d8a22), (k - .6) / .25) : V.Mix(H(0xb8b43a), H(0x8fa030), (k - .85) / .15);
                    double dk = .50 + .34 * M.Mod(p.s * 7.31, 1); a = a * dk; o.col = V.Mix(a, a * .42, M.Sat(.35 + n2 * .9)); o.col = V.Mix(o.col, a * 1.8, M.Smooth(.16, .0, Math.Abs(p.v)) * .55); o.spec = .20; o.gloss = 14; o.wrap = .25; break;
                }
            case T.VOIDROCK: o.col = V.Mix(H(0x2c2a3c), H(0x0e0c16), M.Sat(.5 + n1 * 1.3 + (p.s % 1 - .5) * .5)); o.col = V.Mix(o.col, H(0x504a72), M.Sat(n2 * .9)); o.spec = .35; o.gloss = 22; { double a, b, c; M.Cell(x * .05, y * .05, 61, out a, out b, out c); double k = M.Smooth(.05, 0, b - a) * M.Smooth(-.05, .45, M.Ns(x * .017, y * .017, 63)); o.em = H(0x9a3cff) * (k * .7); } break;
            case T.OBSIDIAN: o.col = V.Mix(H(0x1d1a26), H(0x0c0b12), M.Sat(.5 + n1 * 1.3)); o.col = V.Mix(o.col, H(0x4a3e66), M.Sat(n2 * .8)); o.spec = .75; o.gloss = 30; break;
            case T.CRYSTAL: { double k = p.v; V a = V.Mix(H(0x3a1478), H(0x8a3cf0), M.Sat(k)); a = V.Mix(a, H(0xd6a8ff), M.Smooth(.62, 1.05, k)); o.col = a; o.em = a * (.22 + .55 * M.Sat(p.u)); o.spec = 1.0; o.gloss = 46; break; }
            case T.FLESH: o.col = V.Mix(H(0x2f3278), H(0x14123a), M.Sat(.5 + n1 * 1.2)); o.col = V.Mix(o.col, H(0x6c5cc8), M.Sat(n2 * .9 + .1)); o.spec = .55; o.gloss = 24; o.wrap = .2; break;
            case T.CORAL: { double k = p.s % 1; V a = k < .34 ? H(0xe2574a) : k < .67 ? H(0xe88a4e) : H(0xd2558e); o.col = V.Mix(a, a * .45, M.Sat(.4 + n2 * 1.2)); o.col = V.Mix(o.col, H(0xffd9c0), M.Sat(p.cav * .8)); o.spec = .2; o.gloss = 12; o.wrap = .2; break; }
            case T.SHELL: { double k = M.Sat(.5 + n1); o.col = V.Mix(H(0xf1dfc6), H(0xd9a58a), k); o.col = V.Mix(o.col, H(0x9ed0d8), M.Sat(n2 * .9)); o.spec = .5; o.gloss = 26; o.wrap = .2; break; }
            case T.PEARL: { double k = p.v; o.col = V.Mix(H(0xf4eef0), H(0xb9cfe0), M.Sat(.5 - k * .6)); o.col = V.Mix(o.col, H(0xf0c9d8), M.Sat(p.u * .7)); o.spec = .9; o.gloss = 30; o.wrap = .3; break; }
            case T.SCALE: o.col = V.Mix(H(0x1f7a72), H(0x0f3f4a), M.Sat(.5 + n1 * 1.2 + (p.s % 1 - .5) * .7)); o.col = V.Mix(o.col, H(0x58c2a2), M.Sat(n2 * .8)); o.spec = .6; o.gloss = 24; break;
            case T.WATER:
                {
                    double a, b, c, d1 = M.Ns(x * .02, y * .02, 401) * .8; M.Cell(x * .032 + d1, y * .05 + d1, 402, out a, out b, out c); double k = Math.Pow(M.Sat(1 - (b - a) * 2.6), 5); V w = V.Mix(H(0x03181f), H(0x06363f), M.Sat(.5 + n1 * 1.2)); o.col = w; o.em = w * .4 + H(0x2fb7b0) * (k * .10); o.spec = 0; break;
                }
            case T.NERUB: o.col = V.Mix(H(0x525a5e), H(0x2c3237), M.Sat(.5 + n1 * 1.3 + (p.s % 1 - .5) * .5)); o.col = V.Mix(o.col, H(0x6f8478), M.Sat(n2 * .8)); o.spec = .16; o.gloss = 13; break;
            case T.CHITIN: o.col = V.Mix(H(0x3a4f5c), H(0x161f29), M.Sat(.5 + n1 * 1.1)); o.col = V.Mix(o.col, H(0x5aa08e), M.Sat(n2 * .9)); o.spec = .85; o.gloss = 22; break;
            case T.WEB: o.col = H(0xb4c2cc); o.em = H(0x9fb4bf) * .05; o.spec = .1; o.wrap = .5; break;
            case T.SUNSTONE: o.col = V.Mix(H(0xf0e4cd), H(0xd8c3a0), M.Sat(.45 + n1 * 1.1)); o.col = V.Mix(o.col, H(0xfbf3e4), M.Sat(n2 * .7)); o.spec = .24; o.gloss = 26; break;
            case T.SAND: o.col = V.Mix(H(0xc8ab78), H(0x8f7348), M.Sat(.45 + n1 * 1.2)); o.col = V.Mix(o.col, H(0x5f8f82), M.Sat(n2 * .8 + (1 - p.ao) * .5)); o.spec = .1; o.gloss = 10; break;
            case T.FUR: o.col = V.Mix(H(0xd8d2c6), H(0x8b7f70), M.Sat(.45 + n2 * 1.2)); o.spec = .08; o.wrap = .25; break;
            case T.ICE: o.col = V.Mix(H(0x7fb6d6), H(0x2d5f8e), M.Sat(.5 + n1 * 1.2)); o.col = V.Mix(o.col, H(0xe2f5ff), M.Sat(p.cav * .9 + n2 * .5)); o.em = o.col * .10; o.spec = .8; o.gloss = 30; break;
            case T.GEMB: o.col = Gem(p.u, p.v, H(0x06103a), H(0x1c49c8), H(0x7fc4ff), out o.em, .35); o.spec = .3; o.gloss = 60; break;
            case T.GEMR: o.col = Gem(p.u, p.v, H(0x2a0408), H(0xb01420), H(0xff8a6a), out o.em, .35); o.spec = .3; o.gloss = 60; break;
            case T.GEMG: o.col = Gem(p.u, p.v, H(0x04240e), H(0x149a3c), H(0xa6ff8a), out o.em, .35); o.spec = .3; o.gloss = 60; break;
            case T.GEMV: o.col = Gem(p.u, p.v, H(0x16062e), H(0x7a22c8), H(0xe0a0ff), out o.em, .40); o.spec = .3; o.gloss = 60; break;
            case T.GEMC: o.col = Gem(p.u, p.v, H(0x04262a), H(0x129aa0), H(0x9affee), out o.em, .40); o.spec = .3; o.gloss = 60; break;
            case T.GEMY: o.col = Gem(p.u, p.v, H(0x3a1a02), H(0xe08a10), H(0xfff0a0), out o.em, .45); o.spec = .3; o.gloss = 60; break;
            case T.GLOWB: o.col = H(0x7fc4ff); o.em = H(0x4f9cff) * (.6 + gv); o.spec = 0; break;
            case T.GLOWG: o.col = H(0xa6ff8a); o.em = H(0x39e05a) * (.6 + gv); o.spec = 0; break;
            case T.GLOWV: o.col = H(0xd6a8ff); o.em = H(0xa040ff) * (.6 + gv); o.spec = 0; break;
            case T.GLOWR: o.col = H(0xffb070); o.em = H(0xff5a20) * (.6 + gv); o.spec = 0; break;
            case T.GLOWY: o.col = H(0xfff0b0); o.em = H(0xffc040) * (.6 + gv); o.spec = 0; break;
            case T.GLOWC: o.col = H(0xb0fff4); o.em = H(0x30e0d0) * (.6 + gv); o.spec = 0; break;
        }
    }
}

public class Pic                                                       // a finished picture, straight alpha, sRGB 0..1
{
    public int W, H; public float[] r, g, b, a; public Pic(int w, int h) { W = w; H = h; r = new float[w * h]; g = new float[w * h]; b = new float[w * h]; a = new float[w * h]; }
    public void Save(string path)
    {
        Bitmap bm = new Bitmap(W, H, PixelFormat.Format32bppArgb); BitmapData d = bm.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb); byte[] o = new byte[W * H * 4];
        for (int i = 0; i < W * H; i++) { o[4 * i] = B(b[i]); o[4 * i + 1] = B(g[i]); o[4 * i + 2] = B(r[i]); o[4 * i + 3] = B(a[i]); }
        Marshal.Copy(o, 0, d.Scan0, o.Length); bm.UnlockBits(d); bm.Save(path, ImageFormat.Png); bm.Dispose();
    }
    static byte B(float x) { return (byte)(x <= 0 ? 0 : x >= 1 ? 255 : (int)(x * 255 + .5f)); }
}

public static class Lamp
{
    static float[] Blur(float[] a, int w, int h, double sg, float lo)          // three box blurs
    {
        int r = Math.Max(1, (int)Math.Round((Math.Sqrt(sg * sg * 3 + 1) - 1) / 2)); float[] x = new float[a.Length], y = new float[a.Length]; for (int i = 0; i < a.Length; i++) x[i] = a[i] < lo ? lo : a[i];
        for (int k = 0; k < 4; k++)
        {
            Parallel.For(0, h, j => { int o = j * w; double t = 0; for (int i = -r; i <= r; i++) t += x[o + Math.Min(w - 1, Math.Max(0, i))]; for (int i = 0; i < w; i++) { y[o + i] = (float)(t / (2 * r + 1)); t += x[o + Math.Min(w - 1, i + r + 1)] - x[o + Math.Max(0, i - r)]; } });
            Parallel.For(0, w, i => { double t = 0; for (int j = -r; j <= r; j++) t += y[Math.Min(h - 1, Math.Max(0, j)) * w + i]; for (int j = 0; j < h; j++) { x[j * w + i] = (float)(t / (2 * r + 1)); t += y[Math.Min(h - 1, j + r + 1) * w + i] - y[Math.Max(0, j - r) * w + i]; } });
        }
        return x;
    }
    static double MetalSky(double t)                                          // what polished metal mirrors, from below (0) to above (1)
    {
        double[] k = { .36, .17, .09, .20, .38, .78, 1.20, 1.10, .66 }; double q = M.Clamp(t, 0, .9999) * 8; int i = (int)q; double f = q - i; f = f * f * (3 - 2 * f); return k[i] + (k[i + 1] - k[i]) * f;
    }
    public static Pic Shade(Canvas c, Look k)
    {
        Mats.DarkA = k.darkA; Mats.DarkB = k.darkB; Mats.Plaster = k.plaster; Mats.Enamel = k.enamel; int w = c.w, h = c.h, S = c.S, n = w * h; float[] z = c.z, zb = new float[n];
        Parallel.For(0, h, j =>
        {
            Sm p = new Sm(); for (int i = 0; i < w; i++)
            {
                int o = j * w + i; if (z[o] <= Canvas.EMPTY) { zb[o] = Canvas.EMPTY; continue; } p.x = c.X0 + (i + .5) / S; p.y = c.Y0 + c.H - (j + .5) / S; p.u = c.u[o]; p.v = c.v[o]; p.s = c.s[o]; p.m = c.m[o]; zb[o] = (float)(z[o] + Mats.Bump(ref p));
            }
        });
        float[] b1 = Blur(zb, w, h, 1.1 * S, -40), b2 = Blur(zb, w, h, 6.0 * S, -40);
        float[] R = new float[n], G = new float[n], B = new float[n], A = new float[n], er = new float[c.W * c.H], eg = new float[c.W * c.H], eb = new float[c.W * c.H]; object gate = new object();
        double T0 = 3.2; int nd = 8; double[] rad = { 1.6, 3.6, 7.5, 14, 25, 42 }; double lxy = Math.Sqrt(k.L.x * k.L.x + k.L.y * k.L.y), up = k.L.z / lxy, ux = k.L.x / lxy, uy = k.L.y / lxy; double[] st = { 1.2, 2.4, 4, 6, 8.6, 12, 16, 21, 27, 34, 42, 52, 64 };
        V hv = (k.L + new V(0, 0, 1)).Unit();
        Parallel.For(0, h, j =>
        {
            Sm p = new Sm(); Mt q = new Mt(); for (int i = 0; i < w; i++)
            {
                int o = j * w + i; if (z[o] <= Canvas.EMPTY) continue; float z0 = zb[o]; p.x = c.X0 + (i + .5) / S; p.y = c.Y0 + c.H - (j + .5) / S; p.u = c.u[o]; p.v = c.v[o]; p.s = c.s[o]; p.m = c.m[o]; p.z = z[o];
                // the slope: on a step take the side that belongs to this surface
                double zl = i > 0 ? zb[o - 1] : z0, zr = i < w - 1 ? zb[o + 1] : z0, zu = j > 0 ? zb[o - w] : z0, zd = j < h - 1 ? zb[o + w] : z0, a = (z0 - zl) * S, b = (zr - z0) * S, gx, gy;
                if (Math.Abs(a) > T0 && Math.Abs(b) <= T0) gx = b; else if (Math.Abs(b) > T0 && Math.Abs(a) <= T0) gx = a; else gx = M.Clamp((a + b) / 2, -T0, T0);
                a = (zu - z0) * S; b = (z0 - zd) * S; if (Math.Abs(a) > T0 && Math.Abs(b) <= T0) gy = b; else if (Math.Abs(b) > T0 && Math.Abs(a) <= T0) gy = a; else gy = M.Clamp((a + b) / 2, -T0, T0);
                V N = new V(-gx, -gy, 1).Unit(); if (c.nx != null && !float.IsNaN(c.nx[o])) { double ax = c.nx[o], ay = c.ny[o]; N = new V(ax, ay, Math.Sqrt(Math.Max(0, 1 - ax * ax - ay * ay))); N = (N + new V(-gx, -gy, 0) * .22).Unit(); }
                // sky that is hidden by what stands around
                double rot = M.Hash(i, j, 5) * Math.PI * 2 / nd, oc = 0; for (int d = 0; d < nd; d++)
                {
                    double an = rot + d * Math.PI * 2 / nd, cx = Math.Cos(an), sy = Math.Sin(an), best = 0; for (int e = 0; e < rad.Length; e++)
                    {
                        int ii = i + (int)(cx * rad[e] * S), jj = j - (int)(sy * rad[e] * S); if (ii < 0 || jj < 0 || ii >= w || jj >= h) break; double t = (zb[jj * w + ii] - z0) / rad[e] - .08; if (t > best) best = t * (1 - e * .07);
                    }
                    oc += best / Math.Sqrt(1 + best * best);
                }
                p.ao = Math.Pow(1 - oc / nd, 1.35 * k.ao); p.cav = M.Clamp((z0 - b1[o]) * .9, -1, 1); p.big = M.Clamp((z0 - b2[o]) * .12, -1, 1);
                // the shadow of the key light
                double sh = 1, jit = .80 + .42 * M.Hash(i, j, 9); for (int e = 0; e < st.Length; e++)
                {
                    double se = st[e] * jit; int ii = i + (int)(ux * se * S), jj = j - (int)(uy * se * S); if (ii < 0 || jj < 0 || ii >= w || jj >= h) break; double over = zb[jj * w + ii] - (z0 + up * se); if (over > 0) { double g = 1 - M.Sat(over / (1.2 + se * .22)); if (g < sh) sh = g; if (sh <= 0) break; }
                }
                sh = 1 - k.shadow * (1 - sh); Mats.Eval(ref p, ref q); double soft = 0; if (c.em != null) { q.em = q.em + new V(c.em[4 * o], c.em[4 * o + 1], c.em[4 * o + 2]); soft = c.em[4 * o + 3]; } V col = q.col; if (k.tint != null) col = k.tint(p.m, col);
                if (c.tx != null && c.tx[o] != 0) { int tq = c.tx[o]; V tc = M.Hex(tq & 0xffffff); if (p.m == T.MODEL) { col = tc; q.spec = .25; q.gloss = 16; q.wrap = .15; } else col = col * (.42 + 1.15 * Math.Sqrt(tc.Lum())); }
                double nl = M.Sat((N.Dot(k.L) + q.wrap) / (1 + q.wrap)), sk = .5 + .5 * N.y; V amb = V.Mix(k.ground, k.sky, sk) * p.ao; V lit = amb + k.key * (nl * sh * (.45 + .55 * p.ao)); V glow = new V(0, 0, 0);
                foreach (Light l in c.lights)
                {
                    V dl = new V(l.x - p.x, l.y - p.y, l.z - p.z); double dd = dl.Len(); if (dd > l.r) continue; double f = 1 - dd / l.r; f = f * f * l.k * (.35 + .65 * M.Sat(N.Dot(dl * (1 / dd)))); glow = glow + l.c * f;
                }
                V dif = col * (lit + glow * (.4 + .6 * p.ao)); double hh = Math.Pow(M.Sat(N.Dot(hv)), q.gloss) * q.spec * sh * p.ao; V outc;
                if (q.metal > 0)
                {
                    double ry = 2 * N.z * N.y, rx = 2 * N.z * N.x, env = MetalSky(.5 + .5 * (ry * .92 - rx * .30)); V me = col * ((env * 1.25 * (.35 + .65 * p.ao)) * (.45 + .55 * sh)) + col * glow * .8 + V.Mix(col, new V(1, .97, .9), .55) * (hh * 1.3); outc = V.Mix(dif + new V(hh, hh, hh) * .4, me, q.metal);
                }
                else outc = dif + V.Mix(new V(1, .98, .94), k.glint, soft) * hh;
                // worn edges, dirt in the grooves
                double ed = M.Sat(p.cav * 1.6 - .12) * k.edge * (.35 + .65 * sk) * sh, dr = M.Sat(-p.cav * 1.5 - .06) * k.dirt; if (q.em.x + q.em.y + q.em.z < .3) { outc = outc + V.Mix(col, new V(1, 1, 1), .25 * (1 - soft)) * (ed * .55); outc = outc * (1 - .55 * dr); }
                double low = M.Mix(k.low, 1, M.Smooth(-10, 170, p.y)); outc = outc * (low * k.gain) + q.em; int px = (j / S) * c.W + i / S; float ss = 1f / (S * S);
                if (q.em.x + q.em.y + q.em.z > .12) lock (gate) { er[px] += (float)q.em.x * ss; eg[px] += (float)q.em.y * ss; eb[px] += (float)q.em.z * ss; }
                R[o] = (float)outc.x; G[o] = (float)outc.y; B[o] = (float)outc.z; A[o] = 1;
            }
        });
        Pic r = new Pic(c.W, c.H); float[] h1r = Blur(er, c.W, c.H, 3, 0), h1g = Blur(eg, c.W, c.H, 3, 0), h1b = Blur(eb, c.W, c.H, 3, 0), h2r = Blur(er, c.W, c.H, 12, 0), h2g = Blur(eg, c.W, c.H, 12, 0), h2b = Blur(eb, c.W, c.H, 12, 0);
        Parallel.For(0, c.H, j =>
        {
            for (int i = 0; i < c.W; i++)
            {
                double a = 0, x = 0, y = 0, zz = 0; for (int jj = 0; jj < S; jj++) for (int ii = 0; ii < S; ii++) { int o = (j * S + jj) * w + i * S + ii; if (A[o] == 0) continue; a++; x += Tone(R[o]); y += Tone(G[o]); zz += Tone(B[o]); }
                int e = j * c.W + i; double bx = (h1r[e] * .9 + h2r[e] * 2.4) * k.bloom, by = (h1g[e] * .9 + h2g[e] * 2.4) * k.bloom, bz = (h1b[e] * .9 + h2b[e] * 2.4) * k.bloom; double cov = a / (S * S);
                if (a > 0) { x /= a; y /= a; zz /= a; } V cc = new V(x, y, zz); double lu = cc.Lum(); cc = new V(lu, lu, lu) + (cc - new V(lu, lu, lu)) * k.sat; cc = new V(Con(cc.x, k.contrast), Con(cc.y, k.contrast), Con(cc.z, k.contrast));
                V bl = new V(Tone(bx), Tone(by), Tone(bz)); V on = new V(1 - (1 - M.Sat(cc.x)) * (1 - M.Sat(bl.x) * .8), 1 - (1 - M.Sat(cc.y)) * (1 - M.Sat(bl.y) * .8), 1 - (1 - M.Sat(cc.z)) * (1 - M.Sat(bl.z) * .8));
                double ha = Math.Max(bl.x, Math.Max(bl.y, bl.z)); ha = .80 * M.Smooth(.10, 1.15, ha); V hc = ha > 0 ? bl * (1 / Math.Max(.02, Math.Max(bl.x, Math.Max(bl.y, bl.z)))) : bl; double fa = cov + (1 - cov) * ha; V f = fa > 0 ? (on * cov + hc * ((1 - cov) * ha)) * (1 / fa) : on;
                r.r[e] = (float)f.x; r.g[e] = (float)f.y; r.b[e] = (float)f.z; r.a[e] = (float)fa;
            }
        });
        return r;
    }
    static double Tone(double c) { c = Math.Max(0, c); c = c * (1 + c * .10) / (1 + c * .32); return M.ToSrgb(Math.Min(1, c)); }
    static double Con(double c, double k) { c = M.Sat(c); double s = c < .42 ? .42 * Math.Pow(c / .42, k) : 1 - .58 * Math.Pow((1 - c) / .58, k); return s; }
}
