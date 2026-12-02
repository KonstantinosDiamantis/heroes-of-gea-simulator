"""Printed selectors and narrow evidence rulings, not additions to the card taxonomy."""

from collections.abc import Mapping


# Slashes are alternatives. Trollenheim is the single qualified selector (see decide).
# (printed selector, delta, exact role alternatives, reviewed secondary alternatives)
RULES = {
    "Aegeon": ("Formation/Center", (0, 1), (), ("Formation/Center",)),
    "Althyr": ("Beast/Root", (0, 1), (), ("Root",)),
    "Culzaoun": ("Machine/Building", (0, 1), ("Building",), ("Machine",)),
    "Doryn": ("Rapid Single", (1, 0), (), ()),
    "Drakonia": ("Duelist/Dragonblade", (1, 0), (), ("Duelist/Dragonblade",)),
    "Elvenon": ("Marksman/Astral", (1, 0), ("Marksman",), ("Astral",)),
    "Evgar": ("Guardian/Protector", (0, 1), (), ("Guardian", "Protector")),
    "Frostulf": ("Frost/Kragas Fourfist", (0, 1), (), ("Frost/Kragas",)),
    "Gobmire": ("Scrap/Distraction(Bait)", (1, 0), ("Distraction(Bait)",), ("Scrap",)),
    "HagZur": ("Warband/Fighter", (1, 0), ("Fighter",), ()),
    "Necroth": ("Undead/Mage", (1, 0), ("Mage",), ()),
    "Noctyra": ("Hidden/Ambush", (1, 0), (), ("Hidden/Ambush",)),
    "Solar": ("Sun/Protector", (0, 1), (), ("Sun", "Protector")),
    "Stonebarrow": ("Siege/Building", (0, 1), ("Siege", "Building"), ()),
    "Trollenheim": ("Troll/Root Tank", (0, 1), (), ("Root",)),
    "Vaelora": ("Tide/Flying", (1, 0), (), ("Tide",)),
}

# Each quote is verified against the named champion's own field. These are decisions
# about the printed card, never temporary state, target classification, or faction lore.
EVIDENCE = {
    "Formation/Center": {
        "Ayemon": ("synergy", "Center Phalanx"),
        "Hoplites team": ("synergy", "Spear Net Formation"),
        "Law Squad": ("synergy", "Warrant Formation"),
        "Morvos the Jester": ("ability", "τοποθετηθεί Center"),
        "Torvik Deepdelver": ("synergy", "Center→Left/Right"),
    },
    "Root": {
        "Elder Oakheart": ("ability", "Ancient Root Mark"),
        "Thalanor Wildroot": ("synergy", "Rooted Escort"),
        "Eirik Runebinder": ("ability", "Root ένα αντίπαλη Front unit"),
        "Brangar Warcrimer": ("synergy", "δίνει και Root"),
    },
    "Machine": {"AXIOM-9": ("synergy", "Machine Protocol")},
    "Duelist/Dragonblade": {"Akio Masamori": ("synergy", "Duelist Tempo")},
    "Astral": {"Vaelorin Starweaver": ("ability", "Βάζει Astral Mark"),
               "Kaelith Sunbow": ("synergy", "Astral Circuit")},
    "Guardian": {"Alderyx, Guardian of the Hearth": ("ability", "Hearth Guardian")},
    "Protector": {"Thrum Stonehand": ("ability", "ως Front protector")},
    "Frost/Kragas": {"Kyanthea Waveborn": ("ability", "Frost Control"),
                     "Hroth the White": ("ability", "Frost Body"),
                     "Nhalgor, the Frostbound Wyrm": ("ability", "Frostbound Growth"),
                     "Kragas Fourfist": ("name", "Kragas Fourfist")},
    "Scrap": {"Nib and Nob": ("ability", "Scrap Heavy Spell")},
    "Hidden/Ambush": {"The Moss Ambushers": ("ability", "Μπαίνει Hidden")},
    "Sun": {"Azahar, the Sun Sovereign": ("ability", "Sun Sovereign Edict"),
            "Azram, Colossus of the Sun": ("name", "Colossus of the Sun"),
            "Kaelith Sunbow": ("ability", "Sunbow Discharge"),
            "Setkar the Bound": ("synergy", "Sun Chain")},
    "Tide": {"Auleris": ("ability", "Tide Medic"),
             "Nymaras Tidecaller": ("ability", "Βάζει Tide Mark"),
             "Saelira Reefstalker": ("synergy", "Tide Barrage")},
}

# A plausible cue on the card, but not explicit self-classification. The
# conservative (0,0) is not a negative design decision on these candidates.
_PROTECTOR_REVIEW = {
    n: "Shields, guards or intercepts for an ally; text does not call this champion a Protector."
    for n in ("Aquila Skyguard", "Ayemon", "Constantin Adamantguard", "Graven Stonewing",
              "Hoplites team", "Leontius Shieldbearer", "Po", "Ser Garan Vale", "Thalanor Wildroot")
}
REVIEW = {
    "Althyr": {"Borik Rootdelver": "Rootdelver is a name; Burrow Deploy does not grant Root."},
    "Culzaoun": {"Pogo Crookedwing": "Rotor/Airframe wording does not classify the champion as Machine.",
                 "Tink Cloudgear": "Clockwork Decoy is a separate object; Machine ally is not a self tag."},
    "Drakonia": {"Master Shenzai, the Thousandfold Blade": "Blade name and ally duel are not a Duelist/Dragonblade tag.",
                 "Ryuzan Arashimori, Rider of the Crimson Flame": "Dragon Charge Path is not Dragonblade."},
    "Evgar": _PROTECTOR_REVIEW,
    "Frostulf": {n: "Frost appears only in the proper name, without a personal Frost effect."
                 for n in ("Ragna Frostspear", "Nevran Frosthorn", "The Frostfang Pack")},
    "HagZur": {"The Five Irontusks": "A pack of fighters in ordinary language is not a printed Warband or Fighter role."},
    "Necroth": {n: "Hollow, bone, death or soul text is not an explicit Undead classification of the champion."
                for n in ("The Hollow Legion", "Morostra, the Hollow Reaper", "Ossivar, King of Ashen Bones",
                          "Ser Morkan the Headless", "Noxvir, the Living Dread", "Lord Vaedric Bloodveil",
                          "Azan and Izkan")},
    "Noctyra": {"Noxvir, the Living Dread": "Ghost Step restricts targeting but does not print Hidden/Ambush.",
                "Yrsa Ironbolt": "Cloak Volley describes a protected state, not Hidden.",
                "Borik Rootdelver": "Burrow deployment is not expressly Ambush."},
    "Solar": {**_PROTECTOR_REVIEW,
              "Alderyx, Guardian of the Hearth": "Guardian is explicit, Protector is not a printed synonym.",
              "Sarek Sunscale": "Sunscale is a proper name; Whirl Guard does not assign Sun or Protector."},
}


def _value(record, key, default=None):
    return record.get(key, default) if isinstance(record, Mapping) else getattr(record, key, default)


def decide(tower, record, cards, towers):
    """Return (delta, unresolved reason, positive evidence) for one printed base card."""
    selector, delta, roles, secondary = RULES[tower]  # Fail on unknown Tower, never mask a typo.
    no = (0, 0), "", ""
    name = record if isinstance(record, str) else _value(record, "name", _value(record, "Name"))
    if _value(record, "kind") in ("spell", "structure", "tower", "token", "generated") or any(
        _value(record, flag) is True for flag in ("generated", "is_generated", "is_token")
    ):
        return no
    if name in towers:
        return no
    card = cards.get(name)
    if card is None:
        return (0, 0), "No canonical printed card for this record; eligibility unclassified.", ""
    if card["kind"] != "unit" or (delta[0] and card["attack"] == 0):
        return no
    if tower == "Trollenheim" and "Tank" not in card["roles"]:
        return no
    if tower == "Doryn" and card["damage_type"] == selector:
        return delta, "", "Damage Type: Rapid Single"
    if tower == "Vaelora" and card["unit_type"] in ("Flying Melee", "Flying Ranged"):
        return delta, "", "Type: " + card["unit_type"]
    for role in roles:
        if role in card["roles"]:
            return delta, "", "Role: " + role
    for group in secondary:
        evidence = EVIDENCE[group].get(name)
        if evidence:
            field, quote = evidence
            return delta, "", f"{field}: {quote}"
    if tower == "Trollenheim":
        return (0, 0), "Tank role verified; neither Troll nor Root identity evidenced in own text.", ""
    return (0, 0), REVIEW.get(tower, {}).get(name, ""), ""
