"""Warcraft III 1.24e map file writers (terrain, info, doodads, shadow, pathing).

Only the formats verified against stock Blizzard maps are implemented:
  war3map.w3e  (terrain, version 11)
  war3map.w3i  (map info, version 25)
  war3map.doo  (doodads/destructables, version 8 / sub 11)
"""
import math
import struct

LAYER_H = 128.0          # one cliff level
WATER_OFFSET = -89.6     # Water.slk height(-0.7) * 128


def f32(v):
    return struct.pack('<f', v)


def i32(v):
    return struct.pack('<i', v)


def cstr(s):
    return s.encode('latin1') + b'\0'


class Terrain:
    """Terrain in tile cells; (W+1)*(H+1) tile points, origin at the bottom left."""

    def __init__(self, W, H, tileset, ground, cliffs, margins):
        self.W, self.H = W, H
        self.nx, self.ny = W + 1, H + 1
        self.tileset = tileset
        self.ground = list(ground)
        self.cliffs = list(cliffs)
        self.margins = margins            # left, right, bottom, top (tiles)
        n = self.nx * self.ny
        self.layer = [2] * n
        self.off = [0.0] * n              # height offset inside the layer (world units)
        self.tex = [0] * n
        self.det = [0] * n
        self.cliff = [1] * n
        self.ramp = [False] * n
        self.water = [None] * n           # water surface z, or None
        self.blight = [False] * n

    def i(self, x, y):
        return y * self.nx + x

    def inb(self, x, y):
        return 0 <= x < self.nx and 0 <= y < self.ny

    def height(self, x, y):
        k = self.i(x, y)
        return (self.layer[k] - 2) * LAYER_H + self.off[k]

    def world(self, x, y):
        """world coordinates of tile point (x, y)"""
        return (x - self.W / 2.0) * 128.0, (y - self.H / 2.0) * 128.0

    def is_border(self, x, y):
        L, R, B, T = self.margins
        if x == self.nx - 1 or y == self.ny - 1:
            return False
        return x < L or x >= self.nx - 1 - R or y < B or y >= self.ny - 1 - T

    def to_w3e(self):
        custom = 1 if any(t[0] != self.tileset for t in self.ground) else 0
        out = bytearray(b'W3E!')
        out += i32(11) + self.tileset.encode() + i32(custom)
        out += i32(len(self.ground))
        for t in self.ground:
            out += t.encode('latin1')
        out += i32(len(self.cliffs))
        for t in self.cliffs:
            out += t.encode('latin1')
        out += i32(self.nx) + i32(self.ny)
        out += f32(-self.W * 64.0) + f32(-self.H * 64.0)
        for y in range(self.ny):
            for x in range(self.nx):
                k = self.i(x, y)
                layer = self.layer[k]
                gh = int(round(0x2000 + 4.0 * self.off[k]))
                real = self.height(x, y)
                w = self.water[k]
                if w is None:
                    wl = 0x2000
                    flag = 0
                else:
                    wl = int(round((w - WATER_OFFSET) * 4.0)) + 0x2000
                    flag = 0x40 if w > real else 0
                wl = max(0, min(0x3FFF, wl))
                if self.is_border(x, y):
                    wl |= 0x4000
                if self.ramp[k]:
                    flag |= 0x10
                if self.blight[k]:
                    flag |= 0x20
                b4 = (self.tex[k] & 15) | flag
                b6 = ((self.cliff[k] & 15) << 4) | (layer & 15)
                out += struct.pack('<hhBBB', max(-32768, min(32767, gh)), wl, b4, self.det[k], b6)
        return bytes(out)


def w3i_bytes(name, author, desc, players_rec, terrain, camera, comp, forces, players,
              tileset, flags, loading_text='', loading_title='', loading_sub='',
              fog=(0, 0.0, 0.0, 0.0, (0, 0, 0, 255)), weather=b'\0\0\0\0', light='L',
              water=(255, 255, 255, 255), sound_env='Default'):
    """Version 25 (TFT) map info file."""
    W, H = terrain.W, terrain.H
    L, R, B, T = comp
    out = bytearray()
    out += i32(25) + i32(1) + i32(6059)
    for s in (name, author, desc, players_rec):
        out += cstr(s)
    half_x, half_y = W * 64.0, H * 64.0
    cam = [-half_x + (L + 4) * 128.0, -half_y + (B + 2) * 128.0,
           half_x - (R + 4) * 128.0, half_y - (T + 2) * 128.0]
    for v in (cam[0], cam[1], cam[2], cam[3], cam[0], cam[3], cam[2], cam[1]):
        out += f32(v)
    out += i32(L) + i32(R) + i32(B) + i32(T)
    out += i32(W - L - R) + i32(H - B - T)
    out += i32(flags)
    out += tileset.encode()
    out += i32(-1)                       # campaign background
    out += cstr('')                      # loading screen model
    out += cstr(loading_text) + cstr(loading_title) + cstr(loading_sub)
    out += i32(0)                        # game data set (standard)
    out += cstr('') * 4                  # prologue
    out += i32(fog[0]) + f32(fog[1]) + f32(fog[2]) + f32(fog[3]) + bytes(fog[4])
    out += weather
    out += cstr(sound_env)
    out += light.encode()
    out += bytes(water)
    out += i32(len(players))
    for p in players:
        out += i32(p['id']) + i32(p['type']) + i32(p['race']) + i32(p.get('fixed', 1))
        out += cstr(p['name']) + f32(p['x']) + f32(p['y']) + i32(0) + i32(0)
    out += i32(len(forces))
    for fl, mask, nm in forces:
        out += i32(fl) + i32(mask) + cstr(nm)
    out += i32(0) * 4                    # upgrades, techs, random unit tables, random item tables
    return bytes(out)


class Doodads:
    def __init__(self):
        self.items = []
        self.cn = 0

    def add(self, did, x, y, z, angle=0.0, scale=1.0, var=0, flags=2, life=100):
        self.items.append((did, var, x, y, z, angle, scale, flags, life, self.cn))
        self.cn += 1

    def to_bytes(self):
        out = bytearray(b'W3do' + i32(8) + i32(11) + i32(len(self.items)))
        for did, var, x, y, z, ang, sc, flags, life, cn in self.items:
            out += did.encode('latin1') + i32(var)
            out += struct.pack('<7f', x, y, z, ang, sc, sc, sc)
            out += bytes([flags, life]) + i32(-1) + i32(0) + i32(cn)
        out += i32(0) + i32(0)
        return bytes(out)
