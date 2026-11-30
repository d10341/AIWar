"""Tiny MDX reader: animation (sequence) names of a model in the game MPQs."""
import struct
import gamedata


def sequences(path):
    p = path.replace(chr(92), '/')
    if p.lower().endswith('.mdl'):
        p = p[:-4]
    if not p.lower().endswith('.mdx'):
        p += '.mdx'
    data = gamedata.read(p)
    if not data:
        return None
    if data[:4] != b'MDLX':
        return None
    pos = 4
    while pos + 8 <= len(data):
        tag = data[pos:pos + 4]
        size = struct.unpack_from('<I', data, pos + 4)[0]
        if tag == b'SEQS':
            out = []
            for i in range(size // 132):
                rec = data[pos + 8 + i * 132: pos + 8 + (i + 1) * 132]
                out.append(rec[:80].split(b'\0')[0].decode('latin1'))
            return out
        pos += 8 + size
    return []
