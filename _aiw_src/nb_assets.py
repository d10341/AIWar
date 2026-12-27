"""The Nerubians, the 8th race (nb_data.py, nb_code.j): its models, textures and icons.

files() -> {archive path: bytes}; model_path(key) / fx_path(key) / icon_path(key) are the paths the data writes.

The user asked for them on 2026-12-24 ("bring in the other two races of that map if you can"): the beings and the meshes of
the buildings are the Reforged ones of the map "Playable Nerubian - High Elf - Naga races (Reforged HD only)", painted down
to classic models by rf_nerub and rf_nest (rf_kit, rf_house); the buttons are the map's too. The effects (nb_fx) are made
here. The made files are kept in assets\\nerubian with stamp.txt: another machine builds from those."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from rf_race import Race

UNITS = {
    'beetle': 'ScarabLaborer', 'tender': 'BroodTender', 'warrior': 'NerubianWarrior', 'webspinner': 'NerubianWebspinner', 'jormungar': 'NerubJormungar',
    'flyer': 'CarrionFly', 'scholar': 'ScarabScholar', 'seer': 'NerubianSeer', 'swarmmother': 'Broodmother', 'bloodseeker': 'BloodfangGlider',
    'spitter': 'AcidScarab', 'warbeast': 'SwarmBehemoth', 'devourer': 'ScarabDevourer', 'broodqueen': 'BroodQueen', 'vizier': 'GrandVizier',
    'frostspinner': 'Frostspinner',
}
BUILDINGS = {
    'nest': 'SpiderNest', 'altar': 'AltarOfAzjol', 'chambers': 'WarriorChambers', 'mausoleum': 'WebbedMausoleum', 'seers': 'HallOfSeers',
    'vault': 'VaultOfRelics', 'tunnel': 'DeepTunnel', 'warren': 'BeastWarren', 'mine': 'WebbedGoldMine', 'silkworks': 'SilkWorks', 'egg': 'EggSac',
    'trap': 'TrapdoorSpider',
}
# nb_code.j names those with a capital in its strings
FX = {
    'hatch': 'Hatch', 'web': 'Web', 'iceweb': 'IceWeb', 'snare': 'Snare', 'mound': 'Mound', 'bile': 'BilePool', 'bileshot': 'BileShot', 'silkshot': 'SilkShot',
    'soulbolt': 'SoulBolt', 'frostshot': 'FrostShot', 'whiteout': 'Whiteout', 'frostburst': 'FrostBurst', 'nectar': 'Nectar', 'pull': 'Pull', 'bite': 'Bite',
}
HEROES = ('devourer', 'broodqueen', 'vizier', 'frostspinner')
# key: a button of the Reforged map, taken as it is (64 x 64)
MAP_ICONS = {
    'hall1': 'BTNNesthold_1', 'hall2': 'BTNNesthold_2', 'hall3': 'BTNNesthold_3',
    'sk_rush': 'BTNRush', 'sk_webs': 'PASSticking_Webs', 'sk_bile': 'PASSymbiotic_Bile', 'sk_toxic': 'PASToxic Shell', 'sk_hatch': 'PASIncubation',
    'sk_bleed': 'PASBleeding', 'sk_gush': 'BTNRegurgitate', 'sk_dread': 'PASScary_Creature', 'sk_hiss': 'BTNTauntic_Hiss', 'sk_thorns': 'PASSpikedThorns',
    'sk_brood': 'PASBrood', 'sk_young': 'BTNSwarmlings', 'sk_nectar': "BTNQueen's_Nectar", 'sk_lay': 'BTNBirthing_Egg', 'sk_tunnel': 'BTNDeep_Tunnel',
    'sk_dominion': "PASQueen's_Dominion", 'sk_trap': 'BTNTrap_Spider', 'sk_suffuse': 'ATCSuffuse', 'sk_cleanse': 'BTNLustrate',
    'sk_quicken': "ATCScholar's_Ingenuity", 'sk_larvae': 'ATCMystic_Larvae', 'sk_perceive': 'BTNPerceive', 'sk_prison': 'BTNSoul_Prison',
    'sk_wound': 'BTNDeepening_Wounds', 'sk_frenzy': 'BTNFeeding_Frenzy', 'sk_feast': 'PASUnquenchable', 'sk_invasion': 'BTNInvasion',
    'sk_host': 'BTNHost', 'sk_clutch': 'BTNSpawning_Sac', 'sk_molt': 'BTNEnliven', 'sk_sea': 'BTNDegestive_Bile', 'sk_abduct': 'BTNAbduct',
    'sk_mind': 'PASVehemence_Aura', 'sk_field': 'BTNFreezing_Field', 'sk_pull': 'BTNFrost_Bite', 'sk_breath': 'BTNFrostBlast', 'sk_iceweb': 'BTNWeb2',
    'sk_venom': 'PASSlow_Poison', 'sk_white': 'BTNFrostSpell',
    'rs_pincer1': 'BTNGirded_Pincers1', 'rs_pincer2': 'BTNGirded_Pincers2', 'rs_pincer3': 'BTNGirded_Pincers3',
    'rs_venom1': 'BTNActinic_Synthesis1', 'rs_venom2': 'BTNActinic_Synthesis2', 'rs_venom3': 'BTNActinic_Synthesis3',
    'rs_shell1': 'BTNAdapted_Exoskeleton1', 'rs_shell2': 'BTNAdapted_Exoskeleton2', 'rs_shell3': 'BTNAdapted_Exoskeleton3',
    'rs_wing1': 'BTNImperishable_Hindwings1', 'rs_wing2': 'BTNImperishable_Hindwings2', 'rs_wing3': 'BTNImperishable_Hindwings3',
    'rs_food': 'BTNFood3', 'rs_wood': 'BTNForest_Webs', 'rs_eyes': 'BTNOcular_Refinement', 'rs_rush': 'BTNRush', 'rs_webs': 'BTNSticking_Webs',
    'rs_bile': 'BTNSymbiotic_Bile', 'rs_toxic': 'BTNToxic Shell', 'rs_hatch': 'BTNIncubation', 'rs_bleed': 'BTNBleeding_Training1', 'rs_gush': 'BTNRegurgitate',
    'rs_seer1': 'BTNAdvisor_Adept_Traning1', 'rs_seer2': 'BTNAdvisor_Adept_Traning2', 'rs_scholar1': 'BTNSibyl_Adept_Training1',
    'rs_scholar2': 'BTNSibyl_Adept_Training2', 'rs_breed': 'BTNAccelerated_Reproduction', 'rs_brood': 'BTNBrood', 'rs_thorns': 'BTNSpikedThorns',
    'rs_larvae': 'BTNMystic_Larvae_Mastery',
}
# key: the game's button (without BTN)
STOCK_ICONS = {
    'sk_eject': 'Unload', 'up_nest1': 'StoneArchitecture', 'up_nest2': 'ArcaniteArchitecture', 'up_nest3': 'ImbuedMasonry', 'it_silk': 'SpiderSilkBroach',
}
R = Race('Nerubian', UNITS, BUILDINGS, FX, MAP_ICONS, STOCK_ICONS, 'rf_nerub', 'rf_nest', 'nb_fx', HEROES,
         keep={'beetle': ('Morph',), 'broodqueen': ('Spell Throw 1',)},
         view={'nest': (26, 35, 112, 180, 0), 'altar': (18, 10, 132, 160, 0), 'chambers': (22, 35, 116, 150, 0), 'mausoleum': (26, 35, 62, 148, 0),
               'seers': (30, 25, 74, 138, 0), 'vault': (26, 35, 64, 116, 0), 'tunnel': (28, 35, 46, 104, 0), 'warren': (28, 25, 72, 128, 0),
               'mine': (24, 20, 138, 176, 0), 'silkworks': (26, 25, 68, 112, 0), 'egg': (22, 0, 28, 48, 0), 'trap': (34, 20, 14, 44, 0)},
         data='nb_data', modules=('nb_assets.py', 'nb_fx.py', 'ng_fx.py', 'rf_nerub.py', 'rf_nest.py', 'rf_mason.py', 'rf_paint.py', 'rf_trim.py', 'rf_tiles.py'))
model_path, fx_path, icon_path, dis_path, files, check = R.model_path, R.fx_path, R.icon_path, R.dis_path, R.files, R.check

if __name__ == '__main__':
    R.main()
