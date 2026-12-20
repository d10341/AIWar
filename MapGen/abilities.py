"""Custom item abilities: war3map.w3a (format version 2, as written by the 1.2x World Editor).

file  = int version, table(original objects), table(custom objects)
entry = char[4] base id, char[4] new id, int mod count, mods
mod   = char[4] field, int type (0 int, 1 real, 2 unreal, 3 string), int level, int data pointer, value, char[4] end
Field types, data pointers and whether a field has levels come from Units/AbilityMetaData.slk.
"""
import struct

# (new id, base ability alias, name, {field: value})   - fields with levels are written for level 1
ABILITIES = [
    # ---- divine (vault) items
    ('A000', 'AIx5', 'Divine Wisdom', {'Iagi': 200, 'Iint': 200, 'Istr': 200}),
    ('A001', 'AIsx', 'Divine Fury', {'Isx1': 5.0}),
    ('A002', 'AId1', 'Divine Aegis', {'Idef': 200}),
    ('A003', 'AIrm', 'Divine Fount', {'Imrp': 100.0}),
    ('A004', 'AIsp', 'Avatar of Dimensius', {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': 900.0}),
    # Eternal Warbanner (I165): a map-wide command aura on every own and allied unit (+100% damage) with its own buff
    # B6D1 (the icon in the unit's buff bar); the armor part (x3, or +5 at 0 armor) is A6D2, set from divine.py
    ('A6D1', 'AIcd', 'Divine Warbanner', {'Cac1': 1.0, 'Ear2': 1, 'Ear3': 1, 'Ear4': 0, 'aare': 99999.0,
                                          'atar': 'air,ground,friend,self,vulnerable,invulnerable', 'abuf': 'B6D1',
                                          'atat': ''}),
    ('A6D2', 'AId1', 'Divine Warbanner Armor', {'alev': 2, 'Idef': 0}),
    # ---- Dimensius (the avatar unit n005): four attack spells, level 1 unit abilities
    ('A005', 'AHtb', 'Dark Matter', {
        'aher': 0, 'alev': 1, 'Htb1': 400.0, 'adur': 2.0, 'ahdu': 2.0, 'acdn': 6.0, 'amcs': 50, 'aran': 800.0,
        'amat': 'Abilities\\Spells\\Undead\\OrbOfDeath\\AnnihilationMissile.mdl', 'amsp': 1000,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNOrbOfDarkness.blp', 'abpx': 0, 'abpy': 2, 'ahky': 'Q',
        'atp1': 'Dark Matter [|cffffcc00Q|r]',
        'aub1': 'Hurls a sphere of dark matter at an enemy: 400 damage and a 2 second stun.|n|n|cffffcc00Cooldown:|r 6 seconds.'}),
    ('A006', 'AHtc', 'Gravity Collapse', {
        'aher': 0, 'alev': 1, 'Htc1': 300.0, 'Htc3': 0.6, 'Htc4': 0.5, 'aare': 450.0, 'adur': 4.0, 'ahdu': 3.0,
        'acdn': 8.0, 'amcs': 75,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNWarStomp.blp', 'abpx': 1, 'abpy': 2, 'ahky': 'W',
        'atp1': 'Gravity Collapse [|cffffcc00W|r]',
        'aub1': 'Crushes the ground around Dimensius: 300 damage to enemies within 450, which move 60% and attack 50% '
                'slower for a few seconds.|n|n|cffffcc00Cooldown:|r 8 seconds.'}),
    ('A007', 'ANdr', 'Consume', {
        'aher': 0, 'alev': 1, 'Ndr1': 120.0, 'Ndr3': 1.0, 'Ndr4': 120.0, 'adur': 6.0, 'ahdu': 6.0, 'acdn': 10.0,
        'amcs': 50, 'aran': 600.0,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNLifeDrain.blp', 'abpx': 2, 'abpy': 2, 'ahky': 'E',
        'atp1': 'Consume [|cffffcc00E|r]',
        'aub1': 'Devours the life of an enemy: drains 120 hit points per second into Dimensius for up to 6 seconds.'
                '|n|n|cffffcc00Cooldown:|r 10 seconds.'}),
    ('A008', 'AEsf', 'Stellar Collapse', {
        'aher': 0, 'alev': 1, 'Esf1': 100.0, 'Esf2': 1.0, 'adur': 8.0, 'ahdu': 8.0, 'aare': 700.0, 'acdn': 30.0,
        'amcs': 150,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNStarfall.blp', 'abpx': 3, 'abpy': 2, 'ahky': 'R',
        'atp1': 'Stellar Collapse [|cffffcc00R|r]',
        'aub1': 'Dimensius tears the stars from the sky: every second for 8 seconds, all enemies within 700 take 100 '
                'damage. Dimensius must keep channeling.|n|n|cffffcc00Cooldown:|r 30 seconds.'}),
    # ---- transformation relics (avatars.py, divine.py): Migdol Golem n006 and Ragnaros n007, 3/4 of a Vault Titan
    ('A009', 'AIsp', 'Avatar of the Migdol Golem', {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': 600.0}),
    ('A2V5', 'AIfb', 'Voidflame Splash', {'Idam': 12.0, 'aare': 200.0,                         # Ember (xalatath.py)
                                         'amat': 'Abilities\\Spells\\Undead\\OrbOfDeath\\OrbOfDeathMissile.mdl'}),
    ('A00B', 'AIsp', 'Break the Seal', {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': 0.0}),   # zovaal.py
    # Frozen Heart Orb (I02F), 12-20: it carried the stock Orb of Freezing (AIzb), whose freeze (buff Bfre) lasts 0 s,
    # which the game takes as for ever - every hit froze the target until it died: the heroes that stood still with an
    # empty command card (12-19), caught by the debug map on 12-20. Now an item Bash: a chance to freeze (the BPSE
    # stun, which always wears off) for a set time.
    ('A00C', 'AIbx', 'Frozen Heart Orb (freeze)', {'Hbh1': 20.0, 'Hbh3': 25.0, 'adur': 1.5, 'ahdu': 1.0,
                                                   'atar': 'air,ground'}),
    ('A00A', 'AIsp', 'Avatar of Ragnaros', {'Ispi': 0.0, 'adur': 0.01, 'ahdu': 0.01, 'acdn': 600.0}),
    ('A0U1', 'AHtb', 'Boulder Toss', {
        'aher': 0, 'alev': 1, 'Htb1': 250.0, 'adur': 1.5, 'ahdu': 1.0, 'acdn': 8.0, 'amcs': 50, 'aran': 700.0,
        'amat': 'Abilities\\Weapons\\RockBoltMissile\\RockBoltMissile.mdl', 'amsp': 900,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNGolemStormBolt.blp', 'abpx': 0, 'abpy': 2, 'ahky': 'Q',
        'atp1': 'Boulder Toss [|cffffcc00Q|r]',
        'aub1': 'Hurls a boulder at an enemy: 250 damage and a 1.5 second stun (1 second on heroes).'
                '|n|n|cffffcc00Cooldown:|r 8 seconds.'}),
    ('A0U2', 'AOws', 'Seismic Slam', {
        'aher': 0, 'alev': 1, 'Wrs1': 175.0, 'aare': 350.0, 'adur': 2.0, 'ahdu': 1.0, 'acdn': 10.0, 'amcs': 75,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNSeaGiantWarStomp.blp', 'abpx': 1, 'abpy': 2, 'ahky': 'W',
        'atp1': 'Seismic Slam [|cffffcc00W|r]',
        'aub1': 'Slams the ground: 175 damage to enemies within 350, stunned for 2 seconds (1 second on heroes).'
                '|n|n|cffffcc00Cooldown:|r 10 seconds.'}),
    ('A0U3', 'AHbh', 'Crushing Blows', {
        'aher': 0, 'alev': 1, 'Hbh1': 25.0, 'Hbh3': 40.0, 'adur': 2.0, 'ahdu': 1.0,
        'aart': 'ReplaceableTextures\\PassiveButtons\\PASBTNBash.blp', 'abpx': 2, 'abpy': 2,
        'atp1': 'Crushing Blows',
        'aub1': '25% chance on attack to deal 40 extra damage and stun the target for 2 seconds (1 second on heroes).'}),
    ('A0U4', 'AUim', 'Fissure', {
        'aher': 0, 'alev': 1, 'Uim1': 700.0, 'Uim2': 0.3, 'Uim3': 220.0, 'Uim4': 1.0, 'aare': 250.0, 'aran': 700.0,
        'adur': 2.0, 'ahdu': 1.5, 'acdn': 18.0, 'amcs': 100,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNEarthquake.blp', 'abpx': 3, 'abpy': 2, 'ahky': 'R',
        'atp1': 'Fissure [|cffffcc00R|r]',
        'aub1': 'Splits the earth in a line: enemies in its path are thrown up, take 220 damage and are stunned for 2 '
                'seconds (1.5 on heroes).|n|n|cffffcc00Cooldown:|r 18 seconds.'}),
    ('A0F1', 'ANfb', 'Wrath of Ragnaros', {
        'aher': 0, 'alev': 1, 'Htb1': 250.0, 'adur': 1.5, 'ahdu': 1.0, 'acdn': 8.0, 'amcs': 50, 'aran': 700.0,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNFireBolt.blp', 'abpx': 0, 'abpy': 2, 'ahky': 'Q',
        'atp1': 'Wrath of Ragnaros [|cffffcc00Q|r]',
        'aub1': 'Hurls a ball of fire at an enemy: 250 damage and a 1.5 second stun (1 second on heroes).'
                '|n|n|cffffcc00Cooldown:|r 8 seconds.'}),
    ('A0F2', 'AOsh', 'Lava Wave', {
        'aher': 0, 'alev': 1, 'Osh1': 200.0, 'Osh2': 1000.0, 'Osh3': 800.0, 'Osh4': 150.0, 'aare': 150.0, 'aran': 800.0,
        'acdn': 10.0, 'amcs': 75, 'amat': 'Abilities\\Spells\\Other\\BreathOfFire\\BreathOfFireMissile.mdl',
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNWallOfFire.blp', 'abpx': 1, 'abpy': 2, 'ahky': 'W',
        'atp1': 'Lava Wave [|cffffcc00W|r]',
        'aub1': 'Sends a wave of lava forward: 200 damage to every enemy ground unit in a line 800 long.'
                '|n|n|cffffcc00Cooldown:|r 10 seconds.'}),
    ('A0F3', 'ANpi', 'Molten Aura', {
        'aher': 0, 'alev': 1, 'Eim1': 35.0, 'Eim2': 0.0, 'Eim3': 0.0, 'aare': 300.0,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNImmolationOn.blp', 'abpx': 2, 'abpy': 2,
        'atp1': 'Molten Aura',
        'aub1': 'Ragnaros burns everything around him: 35 damage per second to enemy ground units within 300.'}),
    ('A0F4', 'ANvc', 'Fury of the Firelord', {
        'aher': 0, 'alev': 1, 'acdn': 60.0, 'amcs': 150,
        'aart': 'ReplaceableTextures\\CommandButtons\\BTNVolcano.blp', 'abpx': 3, 'abpy': 2, 'ahky': 'R',
        'atp1': 'Fury of the Firelord [|cffffcc00R|r]',
        'aub1': 'Raises a volcano that erupts in waves, hurling burning rocks: 100 damage and a short stun to the '
                'enemies they hit, double damage to buildings (the Firelord\'s Volcano).|n|n|cffffcc00Cooldown:|r '
                '60 seconds.'}),
    # ---- new relics
    ('A010', 'AIfs', 'Legion of Bones', {'Isn1': 8, 'Ist1': 'nsce', 'Isn2': 0, 'adur': 60.0, 'ahdu': 60.0, 'acdn': 45.0}),
    ('A011', 'AIfd', 'Call of the Drakes', {'Isn1': 2, 'Ist1': 'nrdr', 'adur': 75.0, 'ahdu': 75.0, 'acdn': 75.0}),
    ('A012', 'AIfu', 'Doom Gate', {'Isn1': 1, 'Ist1': 'nba2', 'adur': 90.0, 'ahdu': 90.0, 'acdn': 120.0}),
    ('A013', 'AIuw', 'Ursa Warband', {'Isn1': 3, 'Ist1': 'nfra', 'adur': 75.0, 'ahdu': 75.0, 'acdn': 75.0}),
    ('A014', 'Arel', 'Phoenix Regeneration', {'Ihpr': 40}),
    ('A015', 'AIh1', 'Phoenix Rebirth', {'Ihpg': 1500, 'acdn': 25.0}),
    ('A016', 'AIre', 'Eternal Font', {'Ihps': 1200, 'Imps': 600, 'acdn': 30.0}),
    ('A017', 'AIhw', 'Lifebinder Ward', {'hwdu': 'ohwd', 'adur': 40.0, 'ahdu': 40.0, 'acdn': 40.0}),
    ('A018', 'AIha', 'Lifebinder Pulse', {'Ihpg': 600, 'aare': 800.0, 'acdn': 30.0}),
    ('A019', 'AIl2', 'Titan Vitality', {'Ilif': 2000}),
    ('A01A', 'AItc', 'Wraith Edge', {'Iatt': 80}),
    ('A01B', 'AIi6', 'Thousand Minds', {'Iint': 60, 'Iagi': 0, 'Istr': 0}),
    # ---- recovery / regeneration
    ('A030', 'Arel', 'Mending', {'Ihpr': 4}),
    ('A031', 'Arel', 'Vigor', {'Ihpr': 8}),
    ('A032', 'AIrm', 'Clarity', {'Imrp': 1.0}),
    ('A033', 'AIhw', 'Healing Totem', {'hwdu': 'ohwd', 'adur': 30.0, 'ahdu': 30.0, 'acdn': 60.0}),
    ('A034', 'AIh1', 'Mending Draught', {'Ihpg': 400, 'acdn': 25.0}),
    ('A035', 'AIre', 'Restoration', {'Ihps': 300, 'Imps': 150, 'acdn': 35.0}),
    ('A036', 'AIva', 'Bloodthirst', {'Ivam': 0.15}),
    ('A037', 'AIha', 'Healing Call', {'Ihpg': 250, 'aare': 600.0, 'acdn': 30.0}),
    ('A038', 'Arel', 'Troll Blood', {'Ihpr': 12}),
    ('A039', 'AIrm', 'Sage Mind', {'Imrp': 0.75}),
    ('A03A', 'Arel', 'Moss', {'Ihpr': 3}),
    ('A03B', 'AIrn', 'Spring Mind', {'Imrp': 0.3}),
    ('A03C', 'Arel', 'Spring Water', {'Ihpr': 6}),
    ('A03D', 'Arel', 'Twin Font Life', {'Ihpr': 5}),
    ('A03E', 'AIrm', 'Twin Font Mana', {'Imrp': 0.6}),
    # ---- summons
    ('A040', 'AIfs', 'Bone Dice', {'Isn1': 2, 'Ist1': 'nsce', 'Isn2': 0, 'adur': 40.0, 'ahdu': 40.0, 'acdn': 60.0}),
    ('A041', 'AIff', 'Wolf Whistle', {'Isn1': 2, 'Ist1': 'nwlt', 'adur': 45.0, 'ahdu': 45.0, 'acdn': 60.0}),
    ('A042', 'AIfr', 'Golem Core', {'Isn1': 1, 'Ist1': 'ngst', 'adur': 60.0, 'ahdu': 60.0, 'acdn': 90.0}),
    ('A043', 'AIfh', 'Fel Leash', {'Isn1': 1, 'Ist1': 'nfel', 'adur': 60.0, 'ahdu': 60.0, 'acdn': 70.0}),
    ('A044', 'AIfs', 'Spider Sac', {'Isn1': 4, 'Ist1': 'nspr', 'Isn2': 0, 'adur': 40.0, 'ahdu': 40.0, 'acdn': 60.0}),
    ('A045', 'AIfs', 'Murloc Bag', {'Isn1': 3, 'Ist1': 'nmrl', 'Isn2': 0, 'adur': 45.0, 'ahdu': 45.0, 'acdn': 45.0}),
    ('A046', 'AIfs', 'Treant Seed', {'Isn1': 2, 'Ist1': 'efon', 'Isn2': 0, 'adur': 40.0, 'ahdu': 40.0, 'acdn': 50.0}),
    ('A047', 'AIfs', 'Whelp Egg', {'Isn1': 2, 'Ist1': 'nbdr', 'Isn2': 0, 'adur': 40.0, 'ahdu': 40.0, 'acdn': 70.0}),
    ('A048', 'AIrd', 'Soul Lantern', {'acdn': 30.0}),
    # ---- attack speed
    ('A050', 'AIsx', 'Quickdraw', {'Isx1': 0.25}),
    ('A051', 'AIsx', 'Frenzy', {'Isx1': 0.35}),
    ('A052', 'AIsx', 'Haste', {'Isx1': 0.10}),
    ('A053', 'AIsx', 'Berserk Rhythm', {'Isx1': 0.50}),
    # ---- movement
    ('A060', 'AIms', 'Light Step', {'Imvb': 30}),
    ('A061', 'AIms', 'Courier Step', {'Imvb': 45}),
    ('A062', 'AIms', 'Wind Step', {'Imvb': 75}),
    ('A063', 'AIsp', 'Sprint', {'Ispi': 0.5, 'adur': 8.0, 'ahdu': 8.0, 'acdn': 30.0}),
    ('A064', 'AIsa', 'Rally', {'Ispi': 0.6, 'adur': 8.0, 'ahdu': 8.0, 'acdn': 45.0}),
    # ---- fun / troll
    ('A070', 'AIfs', 'Party Sheep', {'Isn1': 4, 'Ist1': 'nshe', 'Isn2': 0, 'adur': 30.0, 'ahdu': 30.0, 'acdn': 30.0}),
    ('A071', 'AIfs', 'Chicken Coop', {'Isn1': 6, 'Ist1': 'nech', 'Isn2': 0, 'adur': 30.0, 'ahdu': 30.0, 'acdn': 30.0}),
    ('A072', 'AIil', 'Vanity Mirror', {'Iild': 0.0, 'Iilw': 2.0, 'adur': 30.0, 'ahdu': 30.0, 'acdn': 20.0}),
    ('A073', 'AIsi', 'Owl Sight', {'Isib': 1200}),
    ('A074', 'AIv1', 'Vanishing', {'adur': 20.0, 'ahdu': 20.0, 'acdn': 60.0}),
    ('A075', 'AItp', 'Recall Rune', {'acdn': 120.0}),
    ('A076', 'AIcy', 'Bottled Tornado', {'acdn': 30.0}),
    ('A077', 'AIfa', 'Flare', {'acdn': 20.0}),
    ('A078', 'AImo', 'Lure', {'acdn': 60.0}),
    ('A079', 'AIbt', 'Tower Kit', {'acdn': 90.0}),
    ('A07A', 'Amec', 'Critter Box', {'acdn': 30.0}),
    ('A07B', 'AItb', 'Seeing Dust', {'acdn': 30.0}),
    # ---- misc
    ('A080', 'AIl2', 'Giant Blood', {'Ilif': 500}),
    # ---- experience tomes sold at marketplaces (objects.XP_TOMES)
    ('A081', 'AIem', 'Tome of Experience 100', {'Ixpg': 100}),
    ('A082', 'AIem', 'Tome of Experience 1000', {'Ixpg': 1000}),
    ('A083', 'AIem', 'Tome of Experience 10000', {'Ixpg': 10000}),
]
ABILITY_IDS = [a[0] for a in ABILITIES]
TYPE = {'int': 0, 'bool': 0, 'real': 1, 'unreal': 2}


def _meta():
    import slk
    _, meta = slk.load('Units/AbilityMetaData.slk')
    return {r['ID']: r for r in meta}


def _check_bases(entries):
    """Every custom ability must be based on a real ability id (AbilityData.slk 'alias'). 2026-12-06: A0AG was based on
    'AIde' - the internal code of AId1, not an id - and the game crashed (access violation) as soon as an item carrying
    it was given to a hero."""
    import slk
    _, ad = slk.load('Units/AbilityData.slk')
    known = {r['alias'] for r in ad}
    bad = sorted({(nid, base) for base, nid, _ in entries if base not in known})
    if bad:
        raise SystemExit('custom abilities based on unknown ability ids (crash in game): %s' % bad)


def w3a_bytes(meta=None, extra=()):
    """extra: ready entries (base, new id, [(field, type, level, data pointer, value)]), e.g. the Lich King pack"""
    meta = meta or _meta()
    entries = []
    for (nid, base, name, fields) in ABILITIES:
        mods = [('anam', 3, 0, 0, name)]
        for fid, val in fields.items():
            m = meta[fid]
            typ = TYPE.get(m['type'], 3)
            level = 1 if int(m.get('repeat') or 0) > 0 else 0
            dp = int(m.get('data') or 0)
            mods.append((fid, typ, level, dp, val))
        entries.append((base, nid, mods))
    entries += list(extra)
    _check_bases(entries)
    out = struct.pack('<ii', 2, 0)                     # version, no changed originals
    out += struct.pack('<i', len(entries))
    for base, nid, mods in entries:
        out += base.encode('ascii') + nid.encode('ascii') + struct.pack('<i', len(mods))
        for (fid, typ, level, dp, val) in mods:
            out += fid.encode('ascii') + struct.pack('<iii', typ, level, dp)
            if typ == 0:
                out += struct.pack('<i', int(val))
            elif typ in (1, 2):
                out += struct.pack('<f', float(val))
            else:
                out += str(val).encode('latin1') + b'\0'
            out += nid.encode('ascii')
    return out


def parse(data):
    p = 4
    tables = []
    for _ in range(2):
        n = struct.unpack_from('<i', data, p)[0]
        p += 4
        ents = []
        for _ in range(n):
            base, new, nm = data[p:p + 4].decode(), data[p + 4:p + 8].decode('latin1'), struct.unpack_from('<i', data, p + 8)[0]
            p += 12
            mods = []
            for _ in range(nm):
                fid = data[p:p + 4].decode()
                typ, lvl, dp = struct.unpack_from('<iii', data, p + 4)
                p += 16
                if typ == 3:
                    e = data.index(b'\0', p)
                    v = data[p:e].decode('latin1')
                    p = e + 1
                else:
                    v = struct.unpack_from('<i' if typ == 0 else '<f', data, p)[0]
                    p += 4
                p += 4
                mods.append((fid, typ, lvl, dp, v))
            ents.append((base, new, mods))
        tables.append(ents)
    assert p == len(data), (p, len(data))
    return tables


if __name__ == '__main__':
    import slk
    meta = _meta()
    _, ad = slk.load('Units/AbilityData.slk')
    A = {r['alias']: r for r in ad}
    _, units = slk.load('Units/UnitData.slk')
    U = {r['unitID'] for r in units}
    assert len(set(ABILITY_IDS)) == len(ABILITY_IDS)
    for (nid, base, name, fields) in ABILITIES:
        assert base in A, (nid, base)
        code = A[base]['code']
        for fid, val in fields.items():
            m = meta[fid]
            spec = m.get('useSpecific', '')
            if spec and code not in spec.split(',') and base not in spec.split(','):
                raise SystemExit('%s: field %s does not belong to %s (%s)' % (nid, fid, base, code))
            if m['type'] == 'unitCode':
                assert val in U, (nid, val)
    t = parse(w3a_bytes(meta))
    print('abilities ok: %d custom abilities, round-trip ok' % len(t[1]))
