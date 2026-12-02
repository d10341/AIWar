"""war3mapMap.blp (BLP1, paletted) and war3map.mmp (menu minimap icons), plus the pathing map."""
import struct
from PIL import Image

PLAYER_BGRA = [(3, 3, 255), (255, 66, 0), (185, 230, 28), (129, 0, 84), (1, 252, 255), (14, 138, 254),
               (0, 192, 32), (229, 91, 176), (149, 150, 151), (241, 191, 126), (70, 98, 16), (4, 42, 78)]


# ground tiles with buildable=0 in TerrainArt/Terrain.slk (the ones the maps use)
UNBUILDABLE = ('Lrok', 'Vcbp', 'Vstp', 'Nrck', 'Nsnr', 'Idki', 'Itbk', 'Ibkb', 'Irbk', 'Ibsq', 'Xblm', 'Arck', 'Avin', 'Zbks', 'Zbkl', 'Ztil', 'Bdrr', 'Bflr', 'Orok', 'Oaby')


def make_blp1(img):
    img = img.convert('RGB').resize((256, 256), Image.BICUBIC)
    q = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()[:768]
    pal += [0] * (768 - len(pal))
    idx = q.tobytes()
    hdr = b'BLP1' + struct.pack('<IIIIII', 1, 0, 256, 256, 5, 0)
    mo = [156 + 1024] + [0] * 15
    ms = [256 * 256] + [0] * 15
    hdr += struct.pack('<16I', *mo) + struct.pack('<16I', *ms)
    palette = b''.join(bytes((pal[i * 3 + 2], pal[i * 3 + 1], pal[i * 3], 255)) for i in range(256))
    return hdr + palette + idx


def make_mmp(lay):
    ents = []
    W, H = lay.t.W, lay.t.H

    def mm(px, py):
        return int(px / W * 256), int(255 - py / H * 256)
    for (x, y, amt, tag) in lay.mines:
        mx, my = mm(x, y)
        ents.append((0, mx, my, (255, 255, 255, 255)))
    for (id_, x, y) in lay.shops:
        mx, my = mm(x, y)
        ents.append((1, mx, my, (255, 255, 255, 255)))
    for (x, y) in getattr(lay, 'gates', None) or []:          # Way Gates show as neutral buildings
        mx, my = mm(x, y)
        ents.append((1, mx, my, (255, 255, 255, 255)))
    for i, (wx, wy) in enumerate(lay.starts):
        mx, my = mm(wx / 128.0 + W / 2.0, wy / 128.0 + H / 2.0)
        b, g, r = PLAYER_BGRA[i]
        ents.append((2, mx, my, (b, g, r, 255)))
    out = struct.pack('<ii', 0, len(ents))
    for t, x, y, c in ents:
        out += struct.pack('<iii4B', t, x, y, *c)
    return out


def build_wpm(t):
    """Terrain pathing map following the rules measured from stock maps."""
    from wc3map import LAYER_H
    Wc, Hc = t.W, t.H
    Wp = Wc * 4
    cells = bytearray(Wp * Hc * 4)
    unbuild = {t.ground.index(n) for n in UNBUILDABLE if n in t.ground}
    abyss = t.ground.index('Oaby') if 'Oaby' in t.ground else None
    real = [(t.layer[k] - 2) * LAYER_H + t.off[k] for k in range(len(t.layer))]
    for cy in range(Hc):
        for cx in range(Wc):
            c = ((cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1))
            ks = [t.i(x, y) for (x, y) in c]
            nb = sum(1 for (x, y) in c if t.is_border(x, y))
            layers = [t.layer[k] for k in ks]
            ramps = [t.ramp[k] for k in ks]
            if nb >= 2:
                flag = 0xCE
            elif abyss is not None and sum(1 for k in ks if t.tex[k] == abyss) >= 2:
                flag = 0xCA                     # Outland abyss: like a cliff, nothing walks or builds there
            elif len(set(layers)) > 1 and not all(ramps):
                flag = 0xCA
            else:
                depth = sum(-89.6 - real[k] for k in ks) / 4.0
                if depth >= 50.0:
                    flag = 0x0A
                elif depth >= 10.0:
                    flag = 0x08
                elif depth > -12.0 or all(ramps):
                    flag = 0x48 if not all(ramps) else 0x40
                else:
                    flag = 0x40
                    if sum(1 for k in ks if t.tex[k] in unbuild) >= 3:
                        flag = 0x48
            row = bytes([flag]) * 4
            for j in range(4):
                o = (cy * 4 + j) * Wp + cx * 4
                cells[o:o + 4] = row
    return b'MP3W' + struct.pack('<III', 0, Wp, Hc * 4) + bytes(cells)
