"""The High Elves, the 9th race (he_data.py, he_code.j): its models, textures and icons.

files() -> {archive path: bytes}; model_path(key) / fx_path(key) / icon_path(key) are the paths the data writes.

The user asked for them on 2026-12-24 ("bring in the other two races of that map if you can"): the beings and the meshes of
the buildings are the Reforged ones of the map "Playable Nerubian - High Elf - Naga races (Reforged HD only)", painted down
to classic models by rf_elf and rf_spire (rf_kit, rf_house, rf_paint, rf_trim); most buttons are the map's too. The effects
(he_fx) are made here. The Arcane Phoenix is the Highborne's (hb_assets), so it takes no room twice. The made files are kept
in assets\\highelf with stamp.txt: another machine builds from those."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from rf_race import Race

UNITS = {
    'worker': 'ElvenArtisan', 'engineer': 'SunstoneEngineer', 'swordsman': 'SilvermoonSwordsman', 'archer': 'SilvermoonArcher', 'waywatcher': 'Farstrider',
    'lynxrider': 'LynxRider', 'ballista': 'ThalassianBallista', 'spellblade': 'Spellblade', 'golem': 'SunstoneGolem', 'priest': 'SunwellPriest',
    'adept': 'ArcaneAdept', 'spellbreaker': 'SilvermoonSpellbreaker', 'manawyrm': 'ManaWyrm', 'sunhawk': 'Sunhawk', 'lancer': 'Sunlancer',
    'pyromancer': 'Pyromancer', 'swordmaster': 'SwordMaster', 'arcanemage': 'ArcaneMage', 'ranger': 'RangerCaptain',
}
BUILDINGS = {
    'hall': 'SunHall', 'keep': 'SunKeep', 'castle': 'SunPalace', 'farm': 'GoldenVineyard', 'altar': 'AltarOfDawn', 'garrison': 'SunguardGarrison',
    'mill': 'GoldenwoodMill', 'forge': 'SunsteelForge', 'atelier': 'ArcaneAtelier', 'sanctum': 'SanctumOfTheSun', 'aviary': 'HawkSpire',
    'garden': 'BotanistsGarden', 'guard': 'GuardSpire', 'sky': 'SkyFurySpire', 'sunfury': 'SunFuryTower', 'barricade': 'MagicBarricade',
}
# he_code.j names those with a capital in its strings
FX = {
    'sunshot': 'SunShot', 'arrow': 'LightArrow', 'firearrow': 'SunfireArrow', 'bolt': 'CrystalBolt', 'spark': 'ArcaneSpark', 'holy': 'HolySpark',
    'firewall': 'FireWall', 'sunray': 'SunRay', 'light': 'SunLight', 'sand': 'SandWhirl', 'blades': 'SwordStorm', 'bless': 'NatureBlessing',
    'chains': 'ArcaneChains', 'flare': 'SunFlare', 'frost': 'FrostEruption', 'disrupt': 'ArcaneDisruption', 'algid': 'ColdRing', 'rush': 'SwordRush',
    'mana': 'ManaTouch', 'captive': 'CaptiveSun', 'elemental': 'SunfireElemental',
}
HEROES = ('pyromancer', 'swordmaster', 'arcanemage', 'ranger')
# key: a button of the Reforged map, taken as it is (64 x 64); a unit named here has the map's instead of a drawn one
MAP_ICONS = {
    'worker': 'BTNHighElfWorker2', 'engineer': 'BTNHighElfWorker', 'swordsman': 'BTNHighElfPaladin', 'lynxrider': 'BTNLynx_Rider', 'ballista': 'BTNElven_Ballista',
    'spellblade': 'BTNFelblade', 'golem': 'BTNhegolem', 'priest': 'btnpriest', 'spellbreaker': 'btnHEspellbreaker', 'manawyrm': 'BTNManaWyrm',
    'lancer': 'BTNHigh_Elf_Knight',
    'sk_sun': 'PASBlessing_Sun', 'sk_fury': 'PASSun_Fury', 'sk_evoke': 'BTNEvoke_Sun', 'sk_captive': 'BTNSun',
    'sk_lancer': 'BTNSummon_Lancer', 'sk_lance': 'PASSundering_Lance', 'sk_shield': 'BTNSunder_Shield', 'sk_shieldoff': 'BTNSunder_Shield2',
    'sk_meld': 'BTNHighElfAmbush', 'sk_rapid': 'PASRapid_Fire', 'sk_hawk': 'BTNHawk_Companion', 'sk_crit': 'PASLynx_Rider_Crit', 'sk_bolt': 'PASArcane_Bolt',
    'sk_oil': 'PASMagical_Oil', 'sk_suppress': 'BTNSurpress', 'sk_bane': 'PASArcane_Bane', 'sk_bind': 'BTNArcaneChains', 'sk_motive': 'PASMotivation',
    'sk_stored': 'BTNSunlight', 'sk_mend': 'BTNRevealingLight', 'sk_carry': 'BTNSpell_Holy_SurgeOfLight', 'sk_barrier': 'BTNMana_Barrier1',
    'sk_barrieroff': 'BTNMana_Barrier2', 'sk_touch': 'BTNMana_Touch', 'sk_blind': 'BTNLightbomb', 'sk_shackle': 'BTNArcane_Chain',
    'sk_wall': 'BTNFirewall', 'sk_flame': 'PASFlame_Aura', 'sk_ray': 'BTNSun_Ray', 'sk_rush': 'BTNRush_Elven', 'sk_sand': 'BTNSand_Storm',
    'sk_fatal': 'PASFatal_Strike', 'sk_storm': 'BTNSword_Storm', 'sk_frost': 'BTNFrost_Eruption', 'sk_disrupt': 'BTNArcane_Disruption',
    'sk_algid': 'PASAlgid_Aura', 'sk_nature': 'BTNNature_Blessing', 'sk_arrow': 'BTNSunfire_Arrow', 'sk_watch': 'PASWatcher_Aura', 'sk_multi': 'BTNMultishot',
    'sk_elem': 'BTNFlame_Aura', 'sk_magic': 'BTNArcane',
    'rs_sword1': 'BTNTempered_Swords1', 'rs_sword2': 'BTNTempered_Swords2', 'rs_sword3': 'BTNTempered_Swords3',
    'rs_sun1': 'BTNStrength_Sun1', 'rs_sun2': 'BTNStrength_Sun2', 'rs_sun3': 'BTNStrength_Sun3',
    'rs_plate1': 'BTNTempered_Plating1', 'rs_plate2': 'BTNTempered_Plating2', 'rs_plate3': 'BTNTempered_Plating3',
    'rs_stud1': 'BTNStudded_Armor1', 'rs_stud2': 'BTNStudded_Armor2', 'rs_stud3': 'BTNStudded_Armor3',
    'rs_wall1': 'BTNColumns1', 'rs_wall2': 'BTNColumns2', 'rs_wall3': 'BTNColumns3',
    'rs_wood1': 'BTNImporoved_Timber', 'rs_wood2': 'BTNLotsOfLumber', 'rs_crit': 'BTNLynx_Rider_Crit', 'rs_bows': 'BTNImproved_Bows', 'rs_rapid': 'BTNRapid_Fire',
    'rs_hawk': 'BTNHawkAspect', 'rs_bolt': 'BTNArcane_Bolt', 'rs_oil': 'BTNMagical_Oil', 'rs_motive': 'BTNMotivation', 'rs_stored': 'BTNSunstone',
    'rs_blade1': 'BTNAssassinUp1', 'rs_blade2': 'BTNAssassinUp2', 'rs_adept1': 'BTNSorceressSapphire', 'rs_adept2': 'BTNSorceressRuby',
    'it_orb': 'BTNOrb_Sun',
}
# key: the game's button (without BTN)
STOCK_ICONS = {'rs_priest1': 'PriestAdept', 'rs_priest2': 'PriestMaster', 'sk_dispel': 'DispelMagic', 'sk_slow': 'Slow', 'sk_unseen': 'Invisibility',
               'sk_poly': 'Polymorph', 'sk_wood': 'BundleOfLumber', 'rs_blind': 'CloudOfFog',
               'sk_nosun': 'MoonStone'}
R = Race('HighElf', UNITS, BUILDINGS, FX, MAP_ICONS, STOCK_ICONS, 'rf_elf', 'rf_spire', 'he_fx', HEROES,
         keep={'worker': ('Stand Gold 1', 'Walk Gold 1', 'Attack Gold 1', 'Stand Ready Gold 1', 'Stand Work Gold 1'), 'spellblade': ('Spell Throw 1',)},
         view={'hall': (24, 35, 118, 196, 0), 'keep': (24, 35, 130, 196, 0), 'castle': (18, 30, 205, 245, 0), 'farm': (20, 30, 66, 84, 0),
               'altar': (18, 25, 74, 118, 0), 'garrison': (22, 30, 128, 176, 0), 'mill': (22, 35, 112, 152, 0), 'forge': (24, 35, 84, 146, 0),
               'atelier': (24, 30, 104, 164, 0), 'sanctum': (28, 25, 74, 150, 0), 'aviary': (12, 25, 190, 196, 0), 'garden': (20, 25, 84, 128, 0),
               'guard': (14, 25, 88, 100, 0), 'sky': (14, 25, 126, 142, 0), 'sunfury': (12, 25, 108, 128, 0), 'barricade': (22, 30, 48, 66, 0)},
         data='he_data', modules=('he_assets.py', 'he_fx.py', 'ng_fx.py', 'nb_fx.py', 'rf_elf.py', 'rf_spire.py', 'rf_mason.py', 'rf_trim.py', 'rf_paint.py', 'rf_tiles.py', 'rf_nerub.py'))
model_path, fx_path, icon_path, dis_path, files, check = R.model_path, R.fx_path, R.icon_path, R.dis_path, R.files, R.check

if __name__ == '__main__':
    R.main()
