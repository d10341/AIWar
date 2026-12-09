"""Magni Bronzebeard - kept for the callers (build_map.py, testmap.py).

Until 2026-12-09 this module held Magni's kit from the DD Universal Pack v5.1c (Instinct Flash, Nature Blessing, Algid
Aura, Electrolix Zap; Xal'atath's half moved to xalatath.py on 2026-12-05).  Magni was reworked as the dwarven racial
hero (hero upgrade batch 3): his kit, the trial of Blackrock Depths and the loot are in magni.py, and this module only
forwards to it.  The DD pack is no longer read for him.
"""
import magni

MAGNI = magni.HERO
HEROES = magni.HEROES


def load():
    return magni.load()


def w3a_entries(dd):
    return magni.w3a_entries(dd)


def w3h_entries(dd):
    return magni.w3h_entries(dd)


def units(dd):
    return magni.units(dd)


def files(dd):
    return magni.files(dd)


def inject(script, dd):
    return magni.inject(script, dd)
