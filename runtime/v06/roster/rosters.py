"""Standalone, standard-library v04 roster. No source-file or engine I/O on import."""

import re
from types import MappingProxyType

if __package__:
    from ._printed import KITS as _KITS, PRINTED
else:
    from _printed import KITS as _KITS, PRINTED


FACTIONS = tuple(name for name, (kind, _) in PRINTED.items() if kind == "tower")
KITS = dict(_KITS)


def _record(name, kind, fields):
    base = dict(name=name, kind=kind, faction=fields.get("Φατρία", name),
                printed=MappingProxyType(fields))
    if kind == "tower":
        base.update(starting_land=fields["Starting Land"].split()[0],
                    faction_ability=fields["Faction Ability"])
    else:
        stats = re.fullmatch(r"Attack (\d+|-) / Health (\d+|-) / Core Damage (\d+)", fields["Stats"])
        atk, hp, core = (int(s) if s != "-" else None for s in stats.groups())
        base.update(force=int(fields["Force"]), lands=tuple(fields["Land"].split(" / ")),
                    roles=tuple(fields["Role"].split(" / ")), unit_type=fields["Type"],
                    damage_type=fields["Damage Type"], attack=atk, health=hp, core_damage=core,
                    ability=fields["Ability"], synergy=fields["Synergy"], interaction=fields["Interaction"])
    return MappingProxyType(base)


CARDS = MappingProxyType({n: _record(n, k, f) for n, (k, f) in PRINTED.items() if k != "tower"})
TOWERS = MappingProxyType({n: _record(n, k, f) for n, (k, f) in PRINTED.items() if k == "tower"})

# Each formation has eight champion slots. Always take the two pinned table support cards.
_FORMATIONS = {
    "Aegeon": ("Ayemon", "Hoplites team", "Kyanthea Waveborn", "Kyron the One-Eyed",
               "Darios Fenn", "Therin Silverbow", "Durgan Blackaxe", "TALOS"),
    "Althyr": ("Aelira Stormfeather", "Elder Oakheart", "Kalvira", "Sylwen Greeneye",
               "Thalanor Wildroot", "The Court of Lightwings", "The Three Thornbound", "Therin Silverbow"),
    "Culzaoun": ("AXIOM-9", "Law Squad", "Captain Elara Voss", "Doctor Veyron Flask",
                 "Doctor Yapes", "Pipwick Geargrin", "Pogo Crookedwing", "The Guard of Seven"),
    "Doryn": ("Morvos the Jester", "The Three Eagles", "Ursos the Bulwark", "Valeria Stormfire",
              "Bjorn and Sten", "Graven Stonewing", "Skrat Foul-Tail", "Pogo Crookedwing"),
    "Drakonia": ("Akio Masamori", "Ryuzan Arashimori, Rider of the Crimson Flame", "Akari, Aori and Kinri",
                 "Ashmaw", "Blimzo Skybomb", "Azan and Izkan", "Graven Stonewing", "Wukong"),
    "Elvenon": ("Elysara Dawnhand", "Kaelith Sunbow", "Nevran Frosthorn", "Sylvaris Twinblade",
                "Therin Silverbow", "Vaelorin Starweaver", "Cethrax Darkmantis", "Nazgul"),
    "Evgar": ("Aldric Crownwall", "Merovan the Grey", "Ser Meegan Ight", "Princess Elowen Brightcrown",
              "Ser Garan Vale", "Thalios Hookbearer", "Silas Brasshot", "Alderyx, Guardian of the Hearth"),
    "Frostulf": ("Bjorn and Sten", "Eiralyth, the Aurora Dragon", "Eirik Runebinder", "Ragna Frostspear",
                 "Sigrun Stormshield", "The Frostfang Pack", "Kragas Fourfist", "Nhalgor, the Frostbound Wyrm"),
    "Gobmire": ("Klink and Krank", "Zik Quickdart", "Princess Elowen Brightcrown", "The Five Irontusks",
                "Karkals", "Mogndun War-Elephant", "Grumbo Ironbelly", "Nib and Nob"),
    "HagZur": ("Drogath Ironjaw", "Goruk Tuskboar", "Mogndun War-Elephant", "The Three Umbra",
               "The Five Irontusks", "Po", "Glumbo Miremaw", "Skit Lizardrider"),
    "Necroth": ("The Hollow Legion", "Ossivar, King of Ashen Bones", "The Coral Trinity", "Klink and Krank",
               "Azrak Worldrender", "beholder", "Morostra, the Hollow Reaper", "Vorgka, Mother of Curses"),
    "Noctyra": ("Noxvir, the Living Dread", "Cyxana Duskeye", "Darth Gelumin", "Nyxaca Nightclaw",
                "The Moss Ambushers", "Vargan Moonrender", "Velmora Gravewhisper", "Vesper Kane, the Death-Dealt"),
    "Solar": ("Azram, Colossus of the Sun", "Jazanar ,The Mighty Giant", "Nahara and Zahri", "Sarek Sunscale",
              "Velmora Gravewhisper", "The Coral Trinity", "Koyosi", "Silas Brasshot"),
    "Stonebarrow": ("Borin Cloudrider", "Brom Boarhelm", "Kraggi Twins", "Moria Hogs", "Torvik Deepdelver",
                    "Borik Rootdelver", "The Guard of Seven", "Ursos the Bulwark"),
    "Trollenheim": ("Borik Rootdelver", "Brangar Warcrimer", "King Grondar", "The Moss Ambushers",
                    "Thrum Stonehand", "Yrsa Ironbolt", "Klink and Krank", "Torvik Deepdelver"),
    "Vaelora": ("Auleris", "Azura Blueflame", "Eytukan", "Kaelis Sharkrider", "Nymaras Tidecaller",
                "Saelira Reefstalker", "Borik Rootdelver", "Torvik Deepdelver"),
}
ROTATIONS = {"R-" + faction: (faction, (*KITS[faction][:2], *_FORMATIONS[faction])) for faction in FACTIONS}


if __package__:
    from .eligibility import decide
else:
    from eligibility import decide


def tower_bonus(tower, card_record):
    """Return printed, pre-combat (attack, health) deltas; never modifies a card."""
    return decide(tower, card_record, CARDS, TOWERS)[0]


def tower_uncertainty(tower, card_record):
    """Return a review reason for unresolved candidates, otherwise the empty string."""
    return decide(tower, card_record, CARDS, TOWERS)[1]
