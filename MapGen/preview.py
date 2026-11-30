"""Render a top-down preview PNG of a Layout (for checking the design without the game)."""
import sys
from PIL import Image, ImageDraw
import variants


NAME_COL = {'Lgrs': (96, 150, 70), 'Lgrd': (62, 112, 56), 'Ldrt': (150, 118, 78), 'Ldro': (128, 100, 70), 'Ldrg': (120, 140, 70),
            'Lrok': (120, 120, 120), 'Zsan': (214, 196, 140), 'Vcbp': (170, 160, 150), 'Vstp': (150, 150, 160), 'Vgrt': (84, 170, 80),
            'Nsnw': (236, 240, 248), 'Ndrt': (140, 120, 100), 'Ndrd': (100, 86, 76), 'Nrck': (128, 128, 136), 'Ngrs': (120, 140, 110),
            'Nice': (180, 214, 236), 'Nsnr': (200, 204, 212), 'Idki': (110, 150, 190), 'Itbk': (120, 124, 140), 'Isnw': (220, 228, 240),
            'Zgrs': (70, 130, 60), 'Zvin': (40, 95, 45), 'Zdrt': (130, 105, 70), 'Zdtr': (110, 90, 60), 'Zdrg': (100, 120, 60), 'Zsan': (214, 196, 140),
            'Zbks': (150, 140, 120), 'Zbkl': (140, 130, 115), 'Alvd': (120, 95, 50), 'Avin': (60, 80, 40),
            'Bdsr': (214, 170, 110), 'Bdsd': (180, 135, 85), 'Bdrt': (160, 120, 80), 'Bdrh': (140, 105, 70), 'Bdrg': (150, 140, 80),
            'Bgrr': (110, 140, 60), 'Bdrr': (170, 150, 120), 'Bflr': (120, 100, 90),
            'Odrt': (120, 95, 80), 'Odtr': (140, 115, 95), 'Osmb': (105, 85, 75), 'Ofst': (125, 105, 100), 'Olgb': (110, 100, 110),
            'Orok': (90, 80, 85), 'Ofsl': (135, 125, 120), 'Oaby': (12, 8, 24),
            'Idrt': (130, 120, 115), 'Idtr': (115, 105, 100), 'Iice': (170, 205, 230), 'Idki': (90, 120, 160), 'Irbk': (100, 110, 130),
            'Itbk': (120, 125, 140), 'Ibkb': (70, 70, 80),
            'Fgrs': (150, 140, 60), 'Fgrd': (120, 105, 45), 'Fdrt': (140, 105, 70), 'Fdro': (120, 90, 60), 'Fdrg': (135, 120, 65), 'Frok': (115, 110, 105),
            'Agrs': (60, 110, 70), 'Agrd': (45, 90, 60), 'Adrt': (110, 95, 75), 'Adrd': (95, 80, 65), 'Adrg': (85, 100, 65), 'Alvd': (100, 80, 50),
            'Arck': (105, 105, 110), 'Avin': (40, 70, 45), 'Ldrt': (150, 118, 78),
            'Xdtr': (95, 88, 82), 'Xdrt': (115, 105, 95), 'Xblm': (40, 40, 45), 'Xbtl': (130, 85, 70), 'Xsqd': (150, 145, 140),
            'Xrtl': (140, 135, 125), 'Xgsb': (80, 100, 60), 'Xhdg': (70, 90, 55), 'Xwmb': (200, 200, 205)}


def render(lay, path, S=4, show_trees=True):
    t = lay.t
    W, H = t.W, t.H
    TILE_COL = {i: NAME_COL.get(n, (255, 0, 255)) for i, n in enumerate(t.ground)}
    img = Image.new('RGB', (W * S, H * S))
    px = img.load()
    for cy in range(H):
        for cx in range(W):
            corners = [(cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1)]
            tex = t.tex[t.i(cx, cy)]
            col = TILE_COL.get(tex, (255, 0, 255))
            layer = max(t.layer[t.i(*c)] for c in corners)
            lmin = min(t.layer[t.i(*c)] for c in corners)
            real = sum((t.layer[t.i(*c)] - 2) * 128 + t.off[t.i(*c)] for c in corners) / 4.0
            shade = 1.0 + (layer - 2) * 0.16
            if any(t.ground[t.tex[t.i(*c)]] == 'Oaby' for c in corners):
                col = (12, 8, 24)
            elif real < -85:
                depth = min(1.0, (-85 - real) / 160.0)
                col = (int(70 - 40 * depth), int(130 - 50 * depth), int(210 - 40 * depth))
            elif real < -30:
                col = (200, 190, 140)
            col = tuple(min(255, int(c * shade)) for c in col)
            if lmin != layer and not all(t.ramp[t.i(*c)] for c in corners):
                col = (50, 40, 40)          # cliff cell
            elif any(t.ramp[t.i(*c)] for c in corners) and lmin != layer:
                col = (230, 220, 90)        # ramp slope
            for dy in range(S):
                for dx in range(S):
                    px[cx * S + dx, (H - 1 - cy) * S + (S - 1 - dy)] = col
    d = ImageDraw.Draw(img)
    if show_trees:
        for tid, x, y, z, sc, var in lay.trees:
            X, Y = x * S, (H - y) * S
            c = (30, 90, 30) if tid not in ('FTtw',) else (190, 110, 30)
            if tid == 'FTtw':
                c = (190, 110, 30)
            if tid in ('YTwt', 'YTft', 'YTct'):
                c = (60, 50, 45)
            if tid == 'BTtw':
                c = (60, 110, 40)
            d.ellipse((X - 1.5, Y - 1.5, X + 1.5, Y + 1.5), fill=c)
    for (x, y, amt, tag) in lay.mines:
        X, Y = x * S, (H - y) * S
        d.ellipse((X - 6, Y - 6, X + 6, Y + 6), fill=(255, 215, 0), outline=(0, 0, 0))
    for (x, y, lvl, units) in lay.camps:
        X, Y = x * S, (H - y) * S
        d.rectangle((X - 5, Y - 5, X + 5, Y + 5), fill=(220, 40, 40), outline=(0, 0, 0))
        d.text((X - 3, Y - 5), str(lvl), fill=(255, 255, 255))
    for (id_, x, y) in lay.shops:
        X, Y = x * S, (H - y) * S
        d.polygon([(X, Y - 7), (X + 7, Y + 5), (X - 7, Y + 5)], fill=(170, 60, 200), outline=(0, 0, 0))
    for i, (wx, wy) in enumerate(lay.starts):
        X, Y = (wx / 128 + W / 2) * S, (H - (wy / 128 + H / 2)) * S
        d.ellipse((X - 8, Y - 8, X + 8, Y + 8), fill=(255, 255, 255), outline=(0, 0, 0))
        d.text((X - 4, Y - 5), str(i + 1), fill=(0, 0, 0))
    img.save(path)


if __name__ == '__main__':
    v = sys.argv[1] if len(sys.argv) > 1 else 'river'
    out = sys.argv[2] if len(sys.argv) > 2 else 'preview_%s.png' % v
    render(variants.make(v), out, S=4)
