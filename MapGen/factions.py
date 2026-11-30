"""The four Iron Legions: every melee race is re-dressed (names, hero names, armour tint, size) through the ORIGINAL
object table of war3map.w3u, so the unit ids stay the same and the built-in melee AI keeps working.

    Human     -> Ironclad Templars   (loyal)    steel-blue armour
    Night Elf -> Starborn Wardens    (loyal)    teal / silver
    Orc       -> Blood Reavers       (traitor)  blood red
    Undead    -> Plague Host         (traitor)  sickly green
All names are original.
"""

LEGIONS = [
    dict(race='Human', name='Ironclad Templars', side='loyal', tint=(165, 190, 255), color='|cff7fa8ff', units=[
        ('hpea', 'Labor Drone'), ('hfoo', 'Templar Trooper'), ('hrif', 'Bolt Gunner'), ('hkni', 'Iron Paladin'),
        ('hmpr', 'Field Chaplain'), ('hsor', 'Battle Seer'), ('hspt', 'Null Warden'), ('hmtm', 'Siege Mortar'),
        ('hgyr', 'Gunship'), ('hgry', 'Jump Assault Trooper'), ('hdhw', 'Interceptor'), ('hmtt', 'Ironclad Tank'),
    ], heroes=[
        ('Hpal', 'Grand Templar', 'Castor Vane,Aldric Thorne,Severin Holt,Marius Kade'),
        ('Hamg', 'Seer Primaris', 'Ilyan Voss,Corvin Ashe,Taddeus Rhel,Oren Malk'),
        ('Hmkg', 'Siege Champion', 'Brannoc Iron,Dagran Forge,Hallen Stone,Torvik Anvil'),
        ('Hblm', 'Pyre Inquisitor', 'Lysander Pyre,Kael Ember,Viron Sol,Ardent Vael'),
    ], buildings=[
        ('htow', 'Command Bastion'), ('hkee', 'Fortress Bastion'), ('hcas', 'Citadel Bastion'), ('hhou', 'Supply Depot'),
        ('hbar', 'Drill Hall'), ('hbla', 'Armory Forge'), ('hlum', 'Salvage Works'), ('harm', 'Machine Shrine'),
        ('hars', 'Sanctum of Seers'), ('hgra', 'Drop Port'), ('hwtw', 'Sentry Spire'), ('hgtw', 'Bolter Spire'),
        ('hctw', 'Las Cannon Spire'), ('hatw', 'Warding Spire'), ('halt', 'Hall of Heroes'), ('hvlt', 'Reliquary'),
    ]),
    dict(race='NightElf', name='Starborn Wardens', side='loyal', tint=(150, 255, 225), color='|cff7fffd4', units=[
        ('ewsp', 'Builder Wisp'), ('earc', 'Lance Ranger'), ('esen', 'Glaive Rider'), ('edry', 'Wraith Strider'),
        ('edoc', 'Warbeast Shaman'), ('edot', 'Storm Shaman'), ('emtg', 'Colossus Walker'), ('ehip', 'Skimmer'),
        ('ehpr', 'Skimmer Lancer'), ('echm', 'Void Wyrm'), ('ebal', 'Lance Battery'), ('efdr', 'Phase Drone'),
    ], heroes=[
        ('Edem', 'Shadow Blade', 'Ithral Vey,Sorren Dusk,Naelith Kor,Vashi Shade'),
        ('Ekee', 'Grove Archon', 'Thalindor,Eolas Varr,Myrr Greenhollow,Cerin Ash'),
        ('Emoo', 'Moon Commander', 'Selene Varis,Ayla Starfall,Nyssa Vael,Lirien Moon'),
        ('Ewar', 'Night Warden', 'Kyra Nightveil,Mirel Vos,Tessaly Dark,Ysolde Rook'),
    ], buildings=[
        ('etol', 'Spire of Life'), ('etoa', 'Spire of Ages'), ('etoe', 'Spire of Eternity'), ('emow', 'Star Well'),
        ('eate', 'Altar of Wardens'), ('eaom', 'War Engine Hall'), ('edob', 'Hunters Bastion'), ('etrp', 'Warden Sentinel'),
        ('eaoe', 'Archive of Lore'), ('eaow', 'Wind Foundry'), ('edos', 'Wyrm Roost'), ('eden', 'Vault of Wonders'),
    ]),
    dict(race='Orc', name='Blood Reavers', side='traitor', tint=(255, 125, 120), color='|cffff5050', units=[
        ('opeo', 'Thrall Laborer'), ('ogru', 'Reaver'), ('ohun', 'Spitter'), ('orai', 'Raider Cavalry'),
        ('okod', 'War Behemoth'), ('oshm', 'Warp Shaman'), ('odoc', 'Hex Doctor'), ('ospw', 'Demon Walker'),
        ('otau', 'Brute Champion'), ('ocat', 'Doom Catapult'), ('owyv', 'Hell Glider'), ('otbr', 'Fire Bomber'),
    ], heroes=[
        ('Obla', 'Blood Duelist', 'Karrog Redfang,Vrask the Flayer,Garth Bloodhand,Uzkar Skulltaker'),
        ('Ofar', 'Warp Prophet', 'Morgrath,Zul Ashtongue,Grisk Voidseer,Nakhar'),
        ('Otch', 'Brute Lord', 'Torgun Ironhide,Bruk Gorehorn,Mogrul,Varok Skullsplit'),
        ('Oshd', 'Hex Lord', 'Zalvex,Rhaz Skulltotem,Jinzo the Vile,Kraagh'),
    ], buildings=[
        ('ogre', 'War Pit'), ('ostr', 'Blood Stronghold'), ('ofrt', 'Skull Fortress'), ('otrb', 'Bunker Burrow'),
        ('obar', 'Slaughter Barracks'), ('ofor', 'Blood Forge'), ('obea', 'Beast Pens'), ('osld', 'Warp Lodge'),
        ('otto', 'Brute Totem'), ('oalt', 'Altar of Blood'), ('ovln', 'Black Market'), ('owtw', 'Watch Spike'),
    ]),
    dict(race='Undead', name='Plague Host', side='traitor', tint=(175, 255, 130), color='|cffa8ff60', units=[
        ('uaco', 'Plague Acolyte'), ('ugho', 'Plague Thrall'), ('ucry', 'Bile Crawler'), ('ugar', 'Rot Drone'),
        ('uabo', 'Plague Hulk'), ('unec', 'Death Cultist'), ('uban', 'Wailing Shade'), ('umtw', 'Corpse Engine'),
        ('uobs', 'Obsidian Effigy'), ('ubsp', 'Void Ravager'), ('ufro', 'Rot Wyrm'), ('ushd', 'Watcher Shade'),
    ], heroes=[
        ('Udea', 'Fallen Champion', 'Malgrave,Sir Corvan the Rotten,Draeven Hollow,Morthis'),
        ('Ulic', 'Plague Sorcerer', 'Vexilor,Nhaal the Withered,Kel Morrow,Zethrin'),
        ('Udre', 'Dread Prince', 'Azgoroth,Varimath,Belzhar,Malhorrex'),
        ('Ucrl', 'Hive Lord', 'Skrixxa,Nerak the Burrower,Thokk,Vashkaar'),
    ], buildings=[
        ('unpl', 'Plague Nexus'), ('unp1', 'Plague Sanctum'), ('unp2', 'Plague Throne'), ('uzig', 'Rot Spire'),
        ('uzg1', 'Plague Spire'), ('uzg2', 'Bile Spire'), ('usep', 'Thrall Pens'), ('ugrv', 'Corpse Yard'),
        ('utom', 'Tomb of Relics'), ('uaod', 'Altar of Rot'), ('uslh', 'Flesh Works'), ('utod', 'Temple of Decay'),
        ('ubon', 'Bone Hangar'), ('usap', 'Sacrificial Pit'),
    ]),
]


def original_mods():
    """[(unit id, mods)] for the ORIGINAL table of war3map.w3u"""
    out = []
    for lg in LEGIONS:
        r, g, b = lg['tint']
        tint = [('uclr', 0, r), ('uclg', 0, g), ('uclb', 0, b)]
        for uid, name in lg['units']:
            out.append((uid, [('unam', 3, name), ('utip', 3, 'Train ' + name)] + tint))
        for uid, name, proper in lg['heroes']:
            out.append((uid, [('unam', 3, name), ('upro', 3, proper), ('utip', 3, 'Summon ' + name)] + tint))
        for uid, name in lg['buildings']:
            out.append((uid, [('unam', 3, name), ('utip', 3, 'Build ' + name)] + tint))
    return out


def all_ids():
    ids = []
    for lg in LEGIONS:
        ids += [u for u, _ in lg['units']] + [u for u, _, _ in lg['heroes']] + [u for u, _ in lg['buildings']]
    return ids


if __name__ == '__main__':
    import slk
    _, units = slk.load('Units/UnitData.slk')
    known = {r['unitID']: r for r in units}
    _, meta = slk.load('Units/UnitMetaData.slk')
    fields = {r['ID']: r['type'] for r in meta}
    bad = [u for u in all_ids() if u not in known]
    print('unknown ids:', bad)
    print('fields:', {f: fields.get(f) for f in ('unam', 'upro', 'utip', 'uclr', 'uclg', 'uclb')})
    print('dupes:', len(all_ids()) - len(set(all_ids())))
    print(len(all_ids()), 'objects re-dressed')
