// A baseline JPEG as BLP1 textures hold it (four plain channels: blue, green, red, alpha), as small as it gets for a wanted closeness
// to the picture (2026-12-27; tight.py builds and calls it, hud_art.py too). What an ordinary encoder rounds, this one weighs: a
// coefficient stays only if the error it takes away is worth the bits it costs (trellis quantisation). Any decoder reads the result.
// Close is measured in two ways, channel by channel, against what plain rounding at a given quality leaves: the squared error, and the
// error of every 8 x 8 block against how busy that block is (the structural similarity, SSIM, which for such blocks can be read off
// the coefficients). So quiet skin keeps its faint lines and the bits are saved where the picture is noisy.
//   jpegrd.exe in.bin out.bin [threads]
//   in:   int n, n times: int width, int height, int quality (as blpsmall._table counts), 4 floats (dB each channel may lose against
//         plain rounding: blue, green, red, alpha), width * height * 4 bytes RGBA
//   out:  int n, n times: int bytes of the head (SOI and tables of steps), int bytes of the whole, the JPEG
using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;

static class JpegRD
{
    static readonly int[] Zig = { 0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28,
        35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63 };
    static readonly int[] Eye = { 16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51,
        87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99 };
    static readonly double[,] Cos = Table();
    const double Flat = .5;             // how much of the eye's table is in the steps; the rest is level
    static readonly double[] Weighs = { .02, .05, .11 };     // the worth of a bit in squared steps: the best of them is taken

    static double[,] Table()
    {
        double[,] c = new double[8, 8];
        for (int u = 0; u < 8; u++) for (int x = 0; x < 8; x++) c[u, x] = Math.Cos((2 * x + 1) * u * Math.PI / 16) * (u == 0 ? Math.Sqrt(.125) : .5);
        return c;
    }

    static readonly int[] Turn = { -8, 1, -3, 0 };      // blpsmall._jpeg: the quality of blue, green, red and alpha against the one asked for
    static int[] Plain(int quality)     // blpsmall._table
    {
        quality = Math.Max(5, Math.Min(99, quality)); double s = quality < 50 ? 5000.0 / quality : 200.0 - 2 * quality; int[] q = new int[64];
        for (int k = 0; k < 64; k++) q[k] = Math.Max(1, Math.Min(255, (int)((.65 * Eye[Zig[k]] + 8.4) * s / 100.0 + .5)));
        q[0] = q[0] >= 8 ? 8 : q[0] >= 4 ? 4 : q[0] >= 2 ? 2 : 1; return q;
    }

    static int Size(int v) { int n = 0; if (v < 0) v = -v; while (v > 0) { n++; v >>= 1; } return n; }

    // the steps of a channel in zigzag order for a scale (100 = JPEG quality 50); flat black and white stay exact
    static int[] Steps(double s)
    {
        int[] q = new int[64];
        for (int k = 0; k < 64; k++) q[k] = Math.Max(1, Math.Min(255, (int)((Flat * Eye[Zig[k]] + 24 * (1 - Flat)) * s / 100 + .5)));
        q[0] = q[0] >= 8 ? 8 : q[0] >= 4 ? 4 : q[0] >= 2 ? 2 : 1;
        return q;
    }

    sealed class Plane                  // the coefficients of a channel, block after block in zigzag order
    {
        public int n; public float[] c; public short[] v; public int[] q; public double err, odd; public int pixels; float[] w;
        public Plane(byte[] rgba, int at, int wide, int h, int channel)
        {
            int bw = (wide + 7) / 8, bh = (h + 7) / 8; n = bw * bh; c = new float[64 * n]; v = new short[64 * n]; pixels = wide * h;
            double[] p = new double[64], t = new double[64];
            for (int by = 0; by < bh; by++) for (int bx = 0; bx < bw; bx++)
                {
                    for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++)
                            p[8 * y + x] = rgba[at + 4 * (Math.Min(h - 1, 8 * by + y) * wide + Math.Min(wide - 1, 8 * bx + x)) + channel] - 128.0;
                    for (int y = 0; y < 8; y++) for (int u = 0; u < 8; u++) { double s = 0; for (int x = 0; x < 8; x++) s += Cos[u, x] * p[8 * y + x]; t[8 * y + u] = s; }
                    int o = 64 * (by * bw + bx);
                    for (int k = 0; k < 64; k++) { int u = Zig[k] & 7, w2 = Zig[k] >> 3; double s = 0; for (int y = 0; y < 8; y++) s += Cos[w2, y] * t[8 * y + u]; c[o + k] = (float)s; }
                }
            this.w = new float[n]; double all = 0; for (int b = 0; b < n; b++) { double e = 0; for (int k = 1; k < 64; k++) e += c[64 * b + k] * (double)c[64 * b + k]; w[b] = (float)(1 / (2 * e + 63 * 58.5)); all += w[b]; }
            for (int b = 0; b < n; b++) { this.w[b] = (float)(w[b] * n / all); }        }
        public double Db { get { return err <= 1e-9 ? 99 : 10 * Math.Log10(65025.0 * 64 * n / err); } }

        // quantise with the steps of scale s; len: bits of every AC symbol (null: plain rounding)
        public void Quantise(double s, int[] len, double weigh) { Quantise(Steps(s), len, weigh); }
        public void Quantise(int[] steps, int[] len, double weigh)
        {
            q = steps; double sum = 0, rel = 0; double mid = 0; for (int k = 1; k < 64; k++) mid += Math.Log(q[k]); mid = Math.Exp(mid / 63); double lam = weigh * mid * mid;
            double[] zero = new double[64], best = new double[64]; int[] from = new int[64], val = new int[64], list = new int[64];
            for (int b = 0; b < n; b++)
            {
                int o = 64 * b; int dc = (int)Math.Round(c[o] / q[0]); v[o] = (short)dc; double e = c[o] - dc * q[0]; sum += e * e; double lb = lam * Math.Min(Most, 1 / w[b]), before = sum;
                if (len == null)
                {
                    for (int k = 1; k < 64; k++) { int x = (int)Math.Round(c[o + k] / q[k]); v[o + k] = (short)x; e = c[o + k] - x * q[k]; sum += e * e; }
                    rel += (sum - before) * w[b]; continue;
                }
                zero[0] = 0; int m = 0; list[m++] = 0; best[0] = 0;
                for (int k = 1; k < 64; k++)
                {
                    double a = Math.Abs(c[o + k]); zero[k] = zero[k - 1] + a * a; v[o + k] = 0; int hi = (int)(a / q[k] + .5); if (hi == 0) continue;
                    double top = double.MaxValue; int tf = 0, tv = 0;
                    for (int x = hi; x >= Math.Max(1, hi - 1); x--)
                    {
                        double d = a - x * q[k]; d *= d; int size = Size(x);
                        for (int i = m - 1; i >= 0; i--)
                        {
                            int j = list[i], run = k - j - 1; double cost = best[j] + zero[k - 1] - zero[j] + d; if (cost >= top) continue;
                            cost += lb * ((run >> 4) * len[0xF0] + len[(run & 15) << 4 | size] + size); if (cost < top) { top = cost; tf = j; tv = x; }
                        }
                    }
                    best[k] = top; from[k] = tf; val[k] = tv; list[m++] = k;
                }
                double end = double.MaxValue; int last = 0;
                for (int i = 0; i < m; i++) { int j = list[i]; double cost = best[j] + zero[63] - zero[j] + (j < 63 ? lb * len[0] : 0); if (cost < end) { end = cost; last = j; } }
                int z = last; double err1 = zero[63] - zero[last];
                while (z > 0) { double d = Math.Abs(c[o + z]) - val[z] * q[z]; err1 += d * d; v[o + z] = (short)(c[o + z] < 0 ? -val[z] : val[z]); int f = from[z]; err1 += zero[z - 1] - zero[f]; z = f; }
                sum += err1; rel += err1 * w[b];
            }
            err = sum; odd = rel;
        }
        public void Count(long[] dc, long[] ac)
        {
            int was = 0;
            for (int b = 0; b < n; b++)
            {
                int o = 64 * b; dc[Size(v[o] - was)]++; was = v[o]; int run = 0;
                for (int k = 1; k < 64; k++) { if (v[o + k] == 0) { run++; continue; } while (run > 15) { ac[0xF0]++; run -= 16; } ac[run << 4 | Size(v[o + k])]++; run = 0; }
                if (run > 0) ac[0]++;
            }
        }
        public double Cost(int[] len)
        {
            double z = 0; for (int b = 0; b < n; b++) { int run = 0, o = 64 * b; for (int k = 1; k < 64; k++) { if (v[o + k] == 0) { run++; continue; } int x = Size(v[o + k]); z += (run >> 4) * len[0xF0] + len[(run & 15) << 4 | x] + x; run = 0; } if (run > 0) z += len[0]; }
            return z;
        }
        // the coarsest steps that leave no more error than `most` (squared) and `odds` (against the busyness)
        void Reach(double most, double odds, int[] len, double weigh)
        {
            double lo = 0.5, hi = 420; Quantise(hi, len, weigh); if (err <= most && odd <= odds) return;
            for (int i = 0; i < 10; i++) { double m = Math.Sqrt(lo * hi); Quantise(m, len, weigh); if (err <= most && odd <= odds) { lo = m; if (hi / lo < 1.02) return; } else hi = m; }
            Quantise(lo, len, weigh);
        }
        public double most, odds; double best = -1;
        public void Goal(int[] steps, double loss) { Quantise(steps, null, 0); most = Math.Max(err * Math.Pow(10, loss / 10), 1e-6); odds = Math.Max(odd * Math.Pow(10, loss / 10), 1e-6); }
        public void Best(int[] len)
        {
            if (best < 0) { double low = double.MaxValue; foreach (double g in Weighs) { Reach(most * Slack, odds, len, g); double z = Cost(len); if (z < low) { low = z; best = g; } } }
            Reach(most * Slack, odds, len, best);
        }
    }
    const double Most = 2.5;            // in a busy block a bit is worth at most so much more than on average
    const double Slack = 1.12;         // the plain squared error may be half a dB larger as long as the other measure holds

    // best code lengths of at most 16 bits (JPEG K.2, the code of only ones is kept free)
    static void Huffman(long[] freq, out byte[] count, out List<int> order, out int[] length)
    {
        long[] f = new long[257]; for (int i = 0; i < 256; i++) f[i] = freq[i]; f[256] = 1; int[] size = new int[257], next = new int[257]; for (int i = 0; i < 257; i++) next[i] = -1;
        while (true)
        {
            int a = -1, b = -1; for (int i = 0; i < 257; i++) if (f[i] > 0 && (a < 0 || f[i] <= f[a])) a = i; for (int i = 0; i < 257; i++) if (f[i] > 0 && i != a && (b < 0 || f[i] <= f[b])) b = i; if (b < 0) break;
            f[a] += f[b]; f[b] = 0; size[a]++; while (next[a] >= 0) { a = next[a]; size[a]++; } next[a] = b; size[b]++; while (next[b] >= 0) { b = next[b]; size[b]++; }
        }
        int[] bits = new int[300]; for (int i = 0; i < 257; i++) if (size[i] > 0) bits[size[i]]++;
        if (bits[0] == 0 && freq != null) { int some = 0; for (int i = 1; i < 300; i++) some += bits[i]; if (some == 0) bits[1] = 1; }
        for (int i = 299; i > 16; i--) while (bits[i] > 0) { int j = i - 2; while (bits[j] == 0) j--; bits[i] -= 2; bits[i - 1]++; bits[j + 1] += 2; bits[j]--; }
        int e = 16; while (e > 0 && bits[e] == 0) e--; if (e > 0) bits[e]--;
        count = new byte[16]; for (int i = 0; i < 16; i++) count[i] = (byte)bits[i + 1]; order = new List<int>();
        for (int s = 1; s < 300; s++) for (int i = 0; i < 256; i++) if (size[i] == s) order.Add(i);
        length = new int[256]; int k = 0; for (int s = 0; s < 16; s++) for (int i = 0; i < count[s]; i++) length[order[k++]] = s + 1;
    }

    static int[] Prices(long[] freq)     // bits a symbol costs; what did not occur yet costs a long code
    {
        byte[] c; List<int> o; int[] l; Huffman(freq, out c, out o, out l); for (int i = 0; i < 256; i++) if (l[i] == 0) l[i] = 15; return l;
    }

    sealed class Bits
    {
        public MemoryStream s = new MemoryStream(); ulong v; int n;
        public void Put(int code, int len) { if (len == 0) return; v = v << len | (uint)(code & ((1 << len) - 1)); n += len; while (n >= 8) { byte b = (byte)(v >> (n - 8)); s.WriteByte(b); if (b == 255) s.WriteByte(0); n -= 8; } }
        public void End() { if (n > 0) Put((1 << (8 - n)) - 1, 8 - n); }
    }

    static int[] Codes(byte[] count, List<int> order) { int[] c = new int[256]; int code = 0, k = 0; for (int s = 0; s < 16; s++) { for (int i = 0; i < count[s]; i++) c[order[k++]] = code++; code <<= 1; } return c; }

    static void Mark(Stream s, int mark, byte[] b) { s.WriteByte(255); s.WriteByte((byte)mark); s.WriteByte((byte)((b.Length + 2) >> 8)); s.WriteByte((byte)(b.Length + 2)); s.Write(b, 0, b.Length); }

    public static byte[] Make(byte[] rgba, int at, int w, int h, int quality, double[] loss, out int head)
    {
        int[] ch = { 2, 1, 0, 3 }; Plane[] p = new Plane[4]; for (int i = 0; i < 4; i++) { p[i] = new Plane(rgba, at, w, h, ch[i]); p[i].Goal(Plain(quality + Turn[i]), loss[i]); }
        long[][] dc = null, ac = null; int[][] len = { null, null };
        dc = new long[][] { new long[256], new long[256] }; ac = new long[][] { new long[256], new long[256] };
        for (int i = 0; i < 4; i++) p[i].Count(dc[i / 3], ac[i / 3]); for (int g = 0; g < 2; g++) len[g] = Prices(ac[g]);
        for (int round = 0; round < 3; round++)
        {
            for (int i = 0; i < 4; i++) p[i].Best(len[i / 3]);
            dc = new long[][] { new long[256], new long[256] }; ac = new long[][] { new long[256], new long[256] };
            for (int i = 0; i < 4; i++) p[i].Count(dc[i / 3], ac[i / 3]);
            if (round < 2) for (int g = 0; g < 2; g++) len[g] = Prices(ac[g]);
        }
        MemoryStream s = new MemoryStream(); s.WriteByte(255); s.WriteByte(0xD8);
        byte[] t = new byte[4 * 65]; for (int i = 0; i < 4; i++) { t[65 * i] = (byte)i; for (int k = 0; k < 64; k++) t[65 * i + 1 + k] = (byte)p[i].q[k]; }
        Mark(s, 0xDB, t); head = (int)s.Length;
        byte[] f = { 8, (byte)(h >> 8), (byte)h, (byte)(w >> 8), (byte)w, 4, 1, 0x11, 0, 2, 0x11, 1, 3, 0x11, 2, 4, 0x11, 3 }; Mark(s, 0xC0, f);
        MemoryStream d = new MemoryStream(); int[][] dl = new int[2][], al = new int[2][], dk = new int[2][], ak = new int[2][];
        for (int g = 0; g < 2; g++) for (int c = 0; c < 2; c++)
            {
                byte[] count; List<int> order; int[] l; Huffman(c == 0 ? dc[g] : ac[g], out count, out order, out l); d.WriteByte((byte)(c << 4 | g)); d.Write(count, 0, 16); foreach (int x in order) d.WriteByte((byte)x);
                if (c == 0) { dl[g] = l; dk[g] = Codes(count, order); } else { al[g] = l; ak[g] = Codes(count, order); }
            }
        Mark(s, 0xC4, d.ToArray()); Mark(s, 0xDA, new byte[] { 4, 1, 0, 2, 0, 3, 0, 4, 0x11, 0, 63, 0 });
        Bits o = new Bits(); int[] was = new int[4];
        for (int b = 0; b < p[0].n; b++) for (int i = 0; i < 4; i++)
            {
                short[] v = p[i].v; int g = i / 3, at0 = 64 * b, x = v[at0] - was[i]; was[i] = v[at0]; int z = Size(x); o.Put(dk[g][z], dl[g][z]); o.Put(x < 0 ? x - 1 : x, z); int run = 0;
                for (int k = 1; k < 64; k++)
                {
                    x = v[at0 + k]; if (x == 0) { run++; continue; } while (run > 15) { o.Put(ak[g][0xF0], al[g][0xF0]); run -= 16; }
                    z = Size(x); int sym = run << 4 | z; o.Put(ak[g][sym], al[g][sym]); o.Put(x < 0 ? x - 1 : x, z); run = 0;
                }
                if (run > 0) o.Put(ak[g][0], al[g][0]);
            }
        o.End(); byte[] body = o.s.ToArray(); s.Write(body, 0, body.Length); s.WriteByte(255); s.WriteByte(0xD9); return s.ToArray();
    }

    static int Main(string[] a)
    {
        byte[] b = File.ReadAllBytes(a[0]); int n = BitConverter.ToInt32(b, 0), p = 4; int[] at = new int[n]; for (int i = 0; i < n; i++) { at[i] = p; p += 28 + 4 * BitConverter.ToInt32(b, p) * BitConverter.ToInt32(b, p + 4); }
        byte[][] made = new byte[n][]; int[] heads = new int[n]; ParallelOptions how = new ParallelOptions(); how.MaxDegreeOfParallelism = a.Length > 2 ? int.Parse(a[2]) : 1;
        Parallel.For(0, n, how, i =>
        {
            int w = BitConverter.ToInt32(b, at[i]), h = BitConverter.ToInt32(b, at[i] + 4); double[] g = new double[4]; for (int k = 0; k < 4; k++) g[k] = BitConverter.ToSingle(b, at[i] + 12 + 4 * k); int head; made[i] = Make(b, at[i] + 28, w, h, BitConverter.ToInt32(b, at[i] + 8), g, out head); heads[i] = head;
        });
        using (BinaryWriter w = new BinaryWriter(File.Create(a[1]))) { w.Write(n); for (int i = 0; i < n; i++) { w.Write(heads[i]); w.Write(made[i].Length); w.Write(made[i]); } }
        return 0;
    }
}
