"""v04 faction cards. Public choices contain live objects, never copies.

The runner owns deployment, Force, the basic attack, death dispatch and cleanup.
See JUDGE.md for the two optional combat/target selection adapters.
"""

LANES = ("L", "C", "R")
SPELLS = (
    "Tide of Aegeon", "Rootsnare Grove", "Overclock Spark", "Imperial Command",
    "Dragon Kata", "Astral Arrowfall", "Oath of the Hearth", "Whiteout Roar",
    "Scrap Trap", "War Cry of HagZur", "Gravecall", "Night Veil", "Sun Edict",
    "Stonebolt Volley", "Ancient Rootwall", "Coral Surge",
)
STRUCTURES = (
    "Sea Bastion", "Rootwatch Grove", "Stormcoil Reactor", "Imperial War Gate",
    "Ember Dojo", "Astral Aegis Spire", "Lionheart Keep", "Frostfang Lodge",
    "Scrap Mortar Yard", "Bloodtusk War Totem", "Bonewake Crypt", "Veil Obelisk",
    "Sunforge Pyramid", "Ironbore Foundry", "Rootwall Bastion", "Coral Tidegate",
)
A, S = "Ability", "Synergy"


def _board(g, i, lane=None):
    return list(g.board(i, lane))


def _body(u):
    return u.kind in ("unit", "token")


def _building(u):
    return u.kind == "structure" or "Building" in u.roles


def _has(u, key):
    return bool(u.status.get(key) or u.temp.get(key))


def _tag(u, tag):
    if tag == "Root":
        return "Root" in u.roles or bool(u.status.get("root_ally"))
    return tag in u.roles or _has(u, tag.lower())


def _small(u):
    return _body(u) and ("Swarm" in u.roles or _tag(u, "Small") or
                         (u.kind == "token" and u.maxhp == 1))


def _add(u, key, n):
    u.temp[key] = u.temp.get(key, 0) + n


def _core_down(u):
    if u.core + u.temp.get("core", 0) > 0:
        _add(u, "core", -1)


def _can_move(g, u, lane, pos):
    return (not any(_has(u, x) for x in ("root", "frozen", "no_move"))
            and getattr(g, "fx_can_move", lambda *_: True)(u, lane, pos))


def _move(g, u, lane, pos):
    if not _can_move(g, u, lane, pos):
        return False
    if hasattr(g, "move"):
        return g.move(u, lane, pos)
    u.lane, u.pos = lane, pos
    return True


def _adj(lane):
    return ("L", "R") if lane == "C" else ("C",)


def _pick(g, name, clause, options):
    """Optional runner choice among legal secondary candidates (None = decline)."""
    opts = list(options)
    if not opts:
        return None
    result = getattr(g, "fx_pick", lambda _n, _c, o: o[0])(name, clause, opts)
    if not any(result is o for o in opts):
        raise ValueError(f"{name}: illegal secondary choice for {clause}")
    return result


def _token(g, i, name, lane, pos, label, hp, atk=None):
    missing = "Attack/Core" if atk is None else "Core"
    g.flag(i, name, f"{label}: {missing} not printed; provisionally 0. Placement: {lane}-{pos}.")
    return g.token(i, lane, pos, label, atk or 0, hp, 0)


def _effect_hit(g, src, dst, n, name, damage_type="", spell=False):
    """Non-basic faction packet. Never dispatch it as an ordinary attack."""
    if dst.hp <= 0:
        return 0
    veiled = spell and dst.status.get("fx_veil") and _has(dst, "hidden")
    if damage_type == "Splash Damage":
        for lodge in g.board(dst.seat, dst.lane):
            if (n > 0 and lodge.name == "Frostfang Lodge" and lodge.kind == "structure"
                    and dst.faction == "Frostulf" and dst.roles & {"Swarm", "MiniTank"}
                    and not lodge.temp.get("fx_shelter") and g.gate(lodge.seat, lodge.name, S)):
                lodge.temp["fx_shelter"] = True
                n -= 1
                g.mark(lodge.seat, lodge.name, S, "Prevented 1 non-basic Splash")
    if n > 0 and ("fx_oath" in dst.temp or dst.temp.get("fx_sunshield")):
        if "fx_oath" in dst.temp:
            uid = dst.temp.pop("fx_oath")
            guard = next((x for x in g.board(dst.seat) if x.uid == uid), None)
            if src and guard:
                _effect_hit(g, guard, src, 1, "Hearthbond counter")
        else:
            dst.temp.pop("fx_sunshield")
            if src:
                _effect_hit(g, None, src, 1, "Solar Crown Law: unhealable")
        return 0
    dealt = g.hit(src, dst, n, name)
    if spell and dealt and dst.status.pop("fx_veil", False):
        dst.status.pop("hidden", None)
        dst.status.pop("fx_countershade", None)
    elif veiled and not dealt:
        dst.status["hidden"] = True
    if (dst.name == "Rootwall Bastion" and 0 < dst.hp < 3 <= dst.hp + dealt
            and g.gate(dst.seat, dst.name, S)):
        _root_guard(g, dst)
    return dealt


def _soul(g, i, lane):
    return (any(d.lane == lane and _body(d) for d in g.deaths)
            or any(_has(u, "soul_stack") for s in (i, 1-i) for u in g.board(s, lane))
            or lane in getattr(g, "fx_soul_lanes", ()))


def _kata_duel(g, a):
    return a.pos == "F" and any(_body(v) and v.pos == "F" and not _has(v, "hidden")
               and (not v.flying or a.ranged or a.flying or _has(a, "anti_air"))
               and getattr(g, "reach", lambda *_: True)(a, v)
               for v in g.board(1-a.seat, a.lane))


def spell_targets(g, i, name):
    """Legal productive primary declarations. Third slot is always friendly."""
    if name not in SPELLS or not g.gate(i, name, A):
        return []
    out = []
    for lane in LANES:
        friends = [u for u in g.board(i, lane) if _body(u)]
        enemies = _board(g, 1-i, lane)
        visible = [u for u in enemies if not _has(u, "hidden")]
        front = [u for u in visible if _body(u) and u.pos == "F"]
        if name == "Tide of Aegeon":
            for u in front:
                out.append((lane, u, None))  # reduce Core, not a move
                if lane != "C" and _can_move(g, u, "C", "F"):
                    anchors = [a for a in g.board(i, "C") if _body(a) and
                               a.pos == "F" and a.faction == "Aegeon" and g.gate(i, name, S)]
                    out.extend(("C", u, a) for a in anchors or [None])
        elif name in ("Rootsnare Grove", "Whiteout Roar"):
            out.extend((lane, u, None) for u in front)
        elif name in ("Overclock Spark", "Dragon Kata", "Oath of the Hearth",
                      "Night Veil", "Sun Edict", "Coral Surge"):
            for a in friends:
                if name == "Overclock Spark" and "Tech" not in a.lands:
                    continue
                if name in ("Dragon Kata", "Oath of the Hearth") and a.pos != "F":
                    continue
                push = [u for u in front if _can_move(g, u, lane, "B")]
                out.extend((lane, u, a) for u in
                           (push or [None] if name == "Coral Surge" else [None]))
        elif name == "Astral Arrowfall":
            out.extend((lane, u, None) for u in visible if u.kind == "unit"
                       and (u.pos == "B" or u.flying))
        elif name == "Stonebolt Volley":
            out.extend((lane, u, None) for u in visible if _building(u))
            if enemies:
                out.append((lane, None, None))  # Pierce mode
        elif (name == "Ancient Rootwall"
              or name == "Gravecall" and _soul(g, i, lane)
              or name == "Scrap Trap" and any(_small(u) for u in enemies)
              or name == "Imperial Command" and friends
              or name == "War Cry of HagZur" and any(u.pos == "F" for u in friends)):
            out.append((lane, None, None))
    return out


def cast(g, i, name, choice):
    """Resolve one choice; False = stale/illegal, no side effects or marks."""
    if not isinstance(choice, (tuple, list)) or len(choice) != 3:
        return False
    lane, t, a = choice
    if not any(lane == l and t is target and a is ally
               for l, target, ally in spell_targets(g, i, name)):
        return False
    team = _board(g, i)
    friends = [u for u in team if _body(u) and u.lane == lane]
    foes = _board(g, 1-i, lane)
    syn = g.gate(i, name, S)

    def synergy(detail):
        g.mark(i, name, S, detail)

    def has(tag):
        return any(_body(u) and _tag(u, tag) for u in team)

    def hit(u, n):
        _effect_hit(g, None, u, n, name, "Splash Damage" if name == "Stonebolt Volley" and t else "", True)

    g.mark(i, name, A, f"{lane}: target={t.uid if t else '-'}, ally={a.uid if a else '-'}")
    if t and t.name == "Stormcoil Reactor" and t.kind == "structure":
        apply_struct(g, t, "targeted", src=None, dst=t)
    affected = []
    if name == "Tide of Aegeon":
        if lane == t.lane:
            _core_down(t)
        else:
            if _move(g, t, lane, t.pos) and a:
                g.buffhp(a, 1)
                synergy("Aegeon Front held the Center pull: +1 HP")
        affected = [t]
    elif name == "Rootsnare Grove":
        t.temp["root"] = True
        t.temp["fx_root_bonuses"] = True
        g.flag(i, name, "Strip Pressure/Charge bonuses only with known provenance; not base Attack/Core.")
        if syn and (has("Beast") or has("Root")):
            t.temp["fx_rootlock"] = i
            t.temp["no_heal"] = True
            synergy("No healing this round; +1 on first allied Back Support hit")
        affected = [t]
    elif name == "Overclock Spark":
        _add(a, "atk", 1)
        _add(a, "fx_spark", 1)
        g.flag(i, name, "Duplicated HP wording: propose exactly 1 HP lost after combat if this ally attacked.")
        if syn and has("Machine"):
            key = a.status.get("fx_reload_key")
            if key and a.temp.get(key):
                a.temp.pop(key)
                g.flag(i, name, "Duplicated HP wording: propose exactly 1 HP lost per successful reload.")
                g.hit(None, a, 1, "Overload reload: lose Health")
                synergy("Reloaded one identified spent ability; lost 1 HP")
            else:
                g.flag(i, name, "Machine reload needs an identified, spent once-per-round ability; do not clear all temp flags or charge an unpaid reload.")
    elif name == "Imperial Command":
        for pos in ("F", "B"):
            u = _pick(g, name, pos, (x for x in friends if x.pos == pos))
            if u:
                g.buffhp(u, 1) if pos == "F" else _add(u, "atk", 1)
        ds = [x for x in friends if x.faction == "Doryn"]
        f = _pick(g, name, "Doryn Front", (x for x in ds if x.pos == "F"))
        b = _pick(g, name, "Doryn Back", (x for x in ds if x.pos == "B"))
        if syn and f and b:
            g.buffhp(f, 1)
            _add(b, "atk", 1)
            synergy("Doryn Front/Back pair: additional +1 HP / +1 Attack")
    elif name == "Dragon Kata":
        # A defender can still enter or leave before start. Do not remove another
        # card's first strike when reconciling Kata at the end of responses.
        if not _has(a, "first_strike"):
            a.temp["fx_kata_pending"] = True
            if _kata_duel(g, a):
                a.temp["first_strike"] = True
        if a.flying:
            _add(a, "atk", 1)
        if syn and has("Duelist"):
            a.temp["fx_perfect"] = True
            g.flag(i, name, "Clean Front duel only; judge decoy bypass before selecting target.")
    elif name == "Astral Arrowfall":
        second = [u for u in foes if u is not t and u.kind == "unit" and
                  not _has(u, "hidden") and (u.pos == "B" or u.flying)]
        b = _pick(g, name, "optional second champion", second + [None])
        affected = [t] + ([b] if b else [])
        if syn and any(_has(u, "marked") for u in affected):
            c = _pick(g, name, "adjacent 1 HP", (u for l in _adj(lane)
                      for u in g.board(1-i, l) if u.hp <= 1 and not _has(u, "hidden")))
            if c:
                affected.append(c)
                synergy("Marked volley: +1 adjacent target")
        for u in affected:
            hit(u, 1)
    elif name == "Oath of the Hearth":
        g.buffhp(a, 2)
        a.temp["no_core"] = True
        guardian = _pick(g, name, "Guardian", (u for u in team if _tag(u, "Guardian")))
        if syn and guardian:
            a.temp["fx_oath"] = guardian.uid
            synergy("One hit shield; Guardian counters for 1 on break")
    elif name == "Whiteout Roar":
        t.temp.update(frozen=True, no_move=True)
        t.temp["fx_whiteout_bonus"] = True
        g.flag(i, name, "Freeze denies advance and next bonus Damage/Charge, not printed Attack; runner owns bonus provenance.")
        if syn and (has("Frost") or any(u.name == "Kragas Fourfist" for u in team)):
            for u in g.board(1-i):
                if u.temp.get("atk", 0) < 0:
                    u.temp["fx_howl"] = i
                    synergy(f"Reduced attacker {u.uid}: next melee hit +1")
        affected = [t]
    elif name == "Scrap Trap":
        affected = [u for u in foes if _small(u)]
        for u in affected:
            hit(u, 1)
        if any(u.hp <= 0 and "Swarm" in u.roles for u in affected):
            _token(g, i, name, lane, "F", "Scrapling", 1)
            if syn and has("Distraction(Bait)"):
                g.flag(i, name, "Junk Trigger: 1 Damage has no recipient; stop Speed charge only, never all Speed attacks.")
                if hasattr(g, "fx_pick"):
                    v = _pick(g, name, "judge: Junk Trigger recipient", [None] + _board(g, 1-i, lane))
                    if v:
                        hit(v, 1)
                        synergy("One judge-assigned Junk Trigger hit")
                for u in g.board(1-i, lane):
                    if _tag(u, "Speed"):
                        u.temp["fx_stop_charge"] = True
                        synergy(f"Stop Speed charge on {u.uid}; not its ordinary attack")
    elif name == "War Cry of HagZur":
        outnumbered = len(friends) < sum(_body(u) for u in foes)
        for u in friends:
            if u.pos == "F":
                boosted = syn and outnumbered and "Fighter" in u.roles
                _add(u, "atk", 2 if boosted else 1)
                u.temp["no_move"] = True
                if boosted:
                    _add(u, "fx_blood", 1)
                    g.flag(i, name, "Outnumbered counts same-lane bodies; +2 replaces +1. Duplicated HP wording costs 1 after the attack.")
                    synergy(f"Outnumbered Fighter {u.uid}: +2 total; lose 1 after attack")
    elif name == "Gravecall":
        for _ in range(2):
            _token(g, i, name, lane, "F", "Hollow", 1)
        if syn and any(d.seat == i and _tag(d, "Undead") for d in g.deaths):
            dead = [d for d in g.deaths if d.seat == i and d.lane == lane and _small(d) and d.hp <= 0]
            body = _pick(g, name, "Bone Return", dead)
            g.flag(i, name, "Bone Return proposal: same-lane small ally, half max HP rounded up; Curse is a marker, no invented damage or expiry.")
            if body and hasattr(g, "resurrect"):
                killer = body.status.get("_killer")
                revived = g.resurrect(body, (body.maxhp + 1)//2)
                if revived:
                    synergy(f"Returned {revived.uid} at {revived.hp} HP")
                    for seat in (0, 1):
                        for x in g.board(seat):
                            if x.uid == killer:
                                x.status["curse"] = True
    elif name == "Night Veil":
        covered = any(_has(u, "hidden") for u in team if _body(u))
        a.status.update(hidden=True, fx_veil=True)
        if syn and covered:
            a.status["fx_cover"] = True
            synergy("Pre-existing Hidden ally: cancel first ranged target")
            g.flag(i, name, "Shadow Cover +1 requires a counterstrike from darkness, not a generic attack.")
    elif name == "Sun Edict":
        for flags in (a.temp, a.status):
            for key in ("slow", "poison"):
                flags.pop(key, None)
        if "Order" in a.lands:
            _add(a, "atk", 1)
        if syn and a.hp < 2 and any(_tag(u, "Protector") and
                (u.faction == "Solar" or _tag(u, "Sun")) for u in team):
            a.temp["fx_sunshield"] = True
            synergy("Shield on ally below 2 HP")
            g.flag(i, name, "One hit Shield proposed; unhealable retaliation cannot prohibit all other healing.")
    elif name == "Stonebolt Volley":
        support = syn and any(_building(u) or "Siege" in u.roles for u in team)
        affected = [t] if t else [next(u for u in foes if u.pos == p)
                                  for p in ("F", "B") if any(u.pos == p for u in foes)]
        f = next((u for u in foes if _body(u) and u.pos == "F"), None)
        for u in affected:
            bonus = int(support and _building(u))
            hit(u, (2 if t else 1) + bonus)
            if bonus:
                synergy("Building takes +1 damage")
        if support and f and f.hp > 0 and _move(g, f, lane, "B"):
            synergy("Push Front to Back after volley")
    elif name == "Ancient Rootwall":
        wall = _token(g, i, name, lane, "F", "Rootwall", 2)
        wall.status["fx_wall"] = True
        if syn and any("Tank" in u.roles and _tag(u, "Troll") for u in team):
            for u in friends:
                if u.pos == "B":
                    g.buffhp(u, 1)
            wall.status["fx_range_guard"] = True
            synergy("Back allies +1 HP; ranged hit against wall reduced by 1")
    elif name == "Coral Surge":
        g.buffhp(a, 1)
        if t and _move(g, t, lane, "B"):
            affected = [t]
        if syn and has("Tide"):
            healable = [u for u in team if _body(u) and u.hp < u.maxhp and not _has(u, "no_heal")]
            for _ in range(min(2, len(healable))):
                u = _pick(g, name, "heal 1", healable)
                if hasattr(g, "heal"):
                    g.heal(u, 1)
                elif not _has(u, "unhealable"):
                    u.hp += 1
                healable = [v for v in healable if v is not u]
            for u in team:
                u.temp["fx_tide_hit"] = True
            synergy("Heal up to two distinct allies; next allied hit is Poison")
            g.flag(i, name, "Poison conversion adds no damage or unprinted duration.")
    _observe_spell(g, i, name, affected)
    return True


def _observe_spell(g, i, name, affected):
    light = name in {SPELLS[j] for j in (0, 1, 2, 3, 4, 6, 7, 8, 9, 11, 12)}
    for u in g.board(1-i):
        if (light and u.name == "Scrap Mortar Yard" and g.gate(u.seat, u.name, S)
                and any(v.faction == "Gobmire" and "Swarm" in v.roles for v in affected)):
            u.status["fx_battery"] = True
            g.mark(u.seat, u.name, S, "Next shell +1, not every shell")
    if name in ("Stonebolt Volley", "Scrap Trap", "Overclock Spark"):
        for u in g.board(i):
            u.temp["fx_tech_spell"] = True
            if u.name == "Stormcoil Reactor" and "fx_coil_src" in u.temp:
                _zap(g, u, u.temp["fx_coil_src"])


def _zap(g, u, first):
    if u.temp.get("fx_zapped") or not g.gate(u.seat, u.name, S):
        return
    v = _pick(g, u.name, "second Zap", (x for x in g.board(1-u.seat, u.lane)
              if x.uid != first and not _has(x, "hidden")))
    if v:
        u.temp["fx_zapped"] = True
        _effect_hit(g, u, v, 1, "Overclock Grid: Zap")
        g.mark(u.seat, u.name, S, f"Zap 1 to {v.uid}")


def apply_struct(g, u, event, **k):
    """Dispatch once per structure, including the dying structure on death."""
    name, i = u.name, u.seat
    if u.kind != "structure" or name not in STRUCTURES:
        return
    src, dst, v = k.get("src"), k.get("dst"), k.get("unit")
    if u.hp <= 0 and not (event == "death" and v is u or event == "after_hit" and dst is u):
        return
    allies = [x for x in g.board(i, u.lane) if x is not u]
    foes = [x for x in g.board(1-i, u.lane) if not _has(x, "hidden")]
    ab, sy = g.gate(i, name, A), g.gate(i, name, S)

    def mark(field, detail):
        g.mark(i, name, field, detail)

    def once(key, permanent=False):
        state = u.status if permanent else u.temp
        if state.get(key):
            return False
        state[key] = True
        return True

    def shootable():
        return not any(_has(u, key) for key in ("spent_attack", "frozen", "stun"))

    if name == "Sea Bastion":
        if (event == "enter" and v and v.seat != i and v.lane == u.lane and _body(v)
                and v.roles & {"Wincondition", "Pressure"} and ab and once("fx_guard_claim")):
            v.temp["fx_must_hit"] = u.uid
            mark(A, f"First entrant {v.uid} must hit Bastion first")
        if event == "start" and sy and u.pos == "F":
            b = _pick(g, name, "Harbor Formation", (x for x in allies if x.pos == "B"
                      and x.faction == "Aegeon" and _body(x)))
            if b and once("fx_harbor"):
                g.buffhp(b, 1)
                mark(S, f"Back ally {b.uid}: +1 HP")
    elif name == "Rootwatch Grove":
        if (event == "after_hit" and dst is u and src and src.seat != i and not src.ranged
                and k["dealt"] > 0 and ab and once("fx_living_roots", True)):
            r = _token(g, i, name, u.lane, "F", "Root", 1)
            r.status["root_ally"] = True
            mark(A, "First melee damage: one Root, 1 HP")
            if sy and any(_tag(x, "Beast") or x.flying for x in allies):
                r.status["fx_forest_net"] = True
                mark(S, "Live Root prevents 1 from first enemy Core packet in lane")
    elif name == "Stormcoil Reactor":
        if event == "enter" and v is u:
            if (any(x.temp.get("fx_tech_spell") for x in g.board(i)) or
                    any(s == i and n in ("Stonebolt Volley", "Scrap Trap", "Overclock Spark")
                        for s, n, _ in getattr(g, "casts", ()))):
                u.temp["fx_tech_spell"] = True
        if event == "start" and not u.status.get("fx_active"):
            u.temp["spent_attack"] = True
            u.temp["fx_inactive"] = True
        if event == "targeted" and dst is u and ab and once("fx_active", True):
            if u.temp.pop("fx_inactive", False):
                u.temp.pop("spent_attack", None)
            mark(A, "Coil activated")
            if src and src.seat != i:
                u.temp["fx_coil_src"] = src.uid
                for flags in (src.status, src.temp):
                    for key in ("ramp", "ramp_up", "fx_beam_history"):
                        flags.pop(key, None)
                _effect_hit(g, u, src, 1, "Reactive Coil: Electric")
                if u.temp.get("fx_tech_spell"):
                    _zap(g, u, src.uid)
            else:
                g.flag(i, name, "Targeted with no enemy source unit: no legal Electric recipient.")
    elif name == "Imperial War Gate":
        if event == "death" and v is u and ab and once("fx_gate_broken", True):
            guard = _token(g, i, name, u.lane, "F", "Guard", 2, 1)
            guard.status["fx_gate_guard"] = True
            mark(A, "Destroyed: Front Guard 1/2")
    elif name == "Ember Dojo":
        if (event == "before_hit" and ab and src and dst and src.seat == i and dst.seat != i
                and src.lane == dst.lane == u.lane and _body(src) and not src.ranged
                and once("fx_kata_bell")):
            options = [x for x in foes if x.hp < x.maxhp and
                       (not x.flying or src.flying)]
            killers = [x for x in options if "Tankkiller" in x.roles]
            if sy and killers and any(x.faction == "Drakonia" and _tag(x, "Duelist") for x in allies):
                options = [x for x in options if "Swarm" not in x.roles]
                mark(S, "Wounded Tankkiller present: exclude Swarm from Rapid Single")
            chosen = _pick(g, name, "already wounded", options)
            if chosen:
                u.temp["fx_bell_hit"] = (src.uid, chosen.uid)
        if event == "after_hit" and src and u.temp.get("fx_bell_hit", (None,))[0] == src.uid:
            _, uid = u.temp.pop("fx_bell_hit")
            chosen = next((x for x in foes if x.uid == uid), None)
            if chosen:
                _effect_hit(g, src, chosen, 1, "Kata Bell: Rapid Single")
                mark(A, f"Extra hit 1 to {uid}")
    elif name == "Astral Aegis Spire":
        if event == "after_hit" and ab and src is u and dst and dst.pos == "F" and dst.seat != i:
            b = _pick(g, name, "Starline Back", (x for x in g.board(1-i, dst.lane)
                      if x.pos == "B" and not _has(x, "hidden")))
            if b and "Tank" not in dst.roles:
                _effect_hit(g, u, b, 1, "Starline Shot: Pierce")
                mark(A, f"Pierced to {b.uid}")
    elif name == "Lionheart Keep":
        if event == "start" and ab and u.pos == "F":
            b = next((x for x in allies if _body(x) and x.pos == "B" and x.hp <= 2), None)
            if b and once("fx_oathwall"):
                g.buffhp(b, 1)
                mark(A, f"First low-HP Back ally {b.uid}: +1 HP")
        if event == "end" and sy and any(x.faction == "Evgar" and
                x.roles & {"Tank", "MiniTank"} for x in allies):
            f = next((x for x in foes if x.pos == "F"), None)
            if f and once("fx_stand"):
                _effect_hit(g, u, f, 1, "Royal Stand: Normal")
                mark(S, f"Surviving Tank/MiniTank: 1 to {f.uid}")
    elif name == "Frostfang Lodge":
        if event in ("enter", "start") and ab:
            entrants = foes if event == "start" or v is u else [v]
            p = next((x for x in entrants if x and x.seat != i and x.lane == u.lane
                      and _body(x) and "Pressure" in x.roles), None)
            if p and once("fx_snare"):
                _core_down(p)
                mark(A, f"First Pressure {p.uid}: -1 Core this round")
        if (event == "before_hit" and sy and dst and src and src.seat != i and
                dst in allies and dst.faction == "Frostulf" and dst.roles & {"MiniTank", "Swarm"}
                and _damage_type(g, src, k) == "Splash Damage" and k["packet"]["n"] > 0
                and once("fx_shelter")):
            k["packet"]["n"] -= 1
            mark(S, "Prevented 1 Splash")
    elif name == "Scrap Mortar Yard":
        if event == "start" and shootable():
            u.temp["spent_attack"] = True  # never fall through to a same-lane Front attack
            if ab:
                x = _pick(g, name, "adjacent Back/Building", (x for l in _adj(u.lane)
                          for x in g.board(1-i, l) if (x.pos == "B" or _building(x))
                          and not _has(x, "hidden")))
                if x:
                    n = 2 + int(bool(u.status.pop("fx_battery", False)))
                    _effect_hit(g, u, x, n, "Crooked Shell: Splash", "Splash Damage")
                    mark(A, f"Adjacent shot {n} to {x.uid}")
    elif name == "Bloodtusk War Totem":
        count = u.temp.get("fx_drum", 0)
        if (event == "death" and ab and v and _body(v) and v.seat == i and v.lane == u.lane
                and "Swarm" in v.roles and count < 2):
            fighter = next((x for x in allies if x.faction == "HagZur" and "Fighter" in x.roles), None)
            if sy and any(x.pos == "F" and (_tag(x, "Warband") or "Tank" in x.roles) for x in allies):
                killers = [x for x in allies if x.faction == "HagZur" and "Tankkiller" in x.roles]
                if killers:
                    g.flag(i, name, "Raid Banner says 'instead of Swarm', but War Drum grants Fighter. Propose alternative HagZur Tankkiller.")
                    alt = _pick(g, name, "optional Raid Banner", killers + [None])
                    if alt:
                        fighter = alt
                        mark(S, f"Alternative recipient {alt.uid}")
            if fighter:
                g.flag(i, name, "War Drum grants +1 Attack (cap +2); no duration is printed. The conditional run clears it at round end; the strict run stops here.")
                _add(fighter, "atk", 1)
                _add(u, "fx_drum", 1)
                mark(A, f"Drum {count+1}/2 to {fighter.uid}")
    elif name == "Bonewake Crypt":
        if event == "death" and ab and v and _body(v) and v.lane == u.lane and once("fx_wake"):
            back = sy and any(x.faction == "Necroth" and "Mage" in x.roles for x in allies)
            pos = _pick(g, name, "Hollow position", ["B", "F"]) if back else "F"
            _token(g, i, name, u.lane, pos, "Hollow", 1)
            mark(A, "One Hollow this round")
            if pos == "B":
                mark(S, "Mage permits Back placement")
    elif name == "Veil Obelisk":
        if event == "enter" and v is u and ab:
            u.status["hidden"] = True
            u.status["fx_claim"] = True
        if (event == "enter" and v and v.seat != i and v.lane == u.lane and ab
                and u.status.pop("fx_claim", False)):
            u.status.pop("hidden", None)
            _effect_hit(g, u, v, 1, "Shadow Claim: Magic")
            v.temp["fx_lose_bonus"] = True
            mark(A, f"Revealed to {v.uid}; cancel first bonus Attack")
        if event == "start" and sy and any(x.lane != u.lane and x.faction == "Noctyra"
                and "Pressure" in x.roles for x in g.board(i)):
            g.flag(i, name, "Night Passage permits one free precombat lane swap; participants not specified. Judge choice before start.")
            if hasattr(g, "fx_pick") and not u.temp.get("fx_swapped"):
                mobile = [x for x in g.board(i) if _body(x)]
                pairs = [(x,y) for x in mobile if x.lane != u.lane and
                         x.faction == "Noctyra" and "Pressure" in x.roles
                         for y in mobile if y.lane == u.lane and _can_move(g,x,y.lane,x.pos)
                         and _can_move(g,y,x.lane,y.pos)]
                pair = _pick(g, name, "judge: free lane swap", [None] + pairs)
                if pair:
                    x,y = pair
                    x.lane,y.lane = y.lane,x.lane
                    u.temp["fx_swapped"] = True
                    mark(S, f"Judge-approved swap {x.uid}/{y.uid}, ranks unchanged")
    elif name == "Sunforge Pyramid":
        if event == "before_hit" and src is u and dst and dst.seat != i and ab:
            if dst.roles & {"Tank", "Wincondition"}:
                if u.status.get("fx_beam_history") == (g.turn - 1, dst.uid):
                    k["packet"]["n"] = 3
                    mark(A, f"Consecutive combat against {dst.uid}: 3 Inferno Beam")
        if event == "after_hit" and src is u and dst and dst.seat != i:
            u.status["fx_beam_history"] = (g.turn, dst.uid)
    elif name == "Ironbore Foundry":
        if event == "start":
            if sy and any(x is not u and x.faction == "Stonebarrow" and "Siege" in x.roles
                          for x in g.board(i)) and once("fx_emplaced"):
                g.buffhp(u, 1)
                u.temp["fx_pull_proof"] = True
                mark(S, "+1 HP; Pull cannot cost Foundry its attack")
            if ab and shootable():
                buildings = [x for x in foes if _building(x)]
                first = _pick(g, name, "Anvil Shell primary", foes if len(foes) >= 2 else buildings)
                if first:
                    rest = [x for x in foes if x is not first]
                    second = _pick(g, name, "Anvil Shell second", ([None] if _building(first) else []) + rest)
                    u.temp["spent_attack"] = True
                    for x in (first, second):
                        if x:
                            _effect_hit(g, u, x, 2, "Anvil Shell: Splash", "Splash Damage")
                    mark(A, "2 each to one Building or two distinct enemies")
    elif name == "Rootwall Bastion":
        if event == "before_hit" and ab and dst is u and src and src.seat != i and src.ranged:
            if k["packet"]["n"] > 0 and once("fx_living_wall"):
                k["packet"]["n"] -= 1
                mark(A, "Prevented first ranged damage: 1")
        if event == "after_hit" and sy and dst is u and 0 < u.hp < 3 <= u.hp + k["dealt"]:
            _root_guard(g, u)
    elif name == "Coral Tidegate":
        if event == "start" and ab and not u.temp.get("fx_pull"):
            options = [(x, l, p) for x in g.board(1-i) if not _building(x) and not _has(x, "hidden")
                       for l, p in ((("C", x.pos),) if x.lane != "C" else ()) +
                       (((x.lane, "F"),) if x.pos == "B" else ()) if _can_move(g, x, l, p)]
            choice = _pick(g, name, "Tide Pull", options)
            if choice:
                x, lane, pos = choice
                if not _move(g, x, lane, pos):
                    return
                u.temp["fx_pull"] = True
                mark(A, f"Moved {x.uid} to {x.lane}-{x.pos}")
                if sy and any(v is not u and v.faction == "Vaelora" and
                              (v.flying or "Marksman" in v.roles) for v in g.board(i)):
                    _effect_hit(g, u, x, 1, "Reef Crossfire: Split")
                    mark(S, f"1 Split to moved target {x.uid}")


def _damage_type(g, src, k):
    if "damage_type" in k:
        return k["damage_type"]
    if src.kind == "token":
        return ""
    return (g.card(src.name) or {}).get("Damage Type", "")


def _root_guard(g, u):
    _token(g, u.seat, u.name, u.lane, "F", "Root Guard", 2)
    g.mark(u.seat, u.name, S, "Crossed below 3 HP: one Front Root Guard")


def attack_target(g, src, normal):
    """Call before ordinary attack declaration, including when normal is None (Core)."""
    foes = _board(g, 1-src.seat, src.lane)
    forced = src.temp.get("fx_must_hit")
    for v in foes:
        if v.uid == forced and not _has(v, "hidden"):
            return v
    if src.pos == "F":
        wall = next((x for x in foes if x.status.get("fx_wall") and not x.temp.get("_wall_reserved")), None)
        if wall:
            return wall
        if (normal and src.temp.get("fx_perfect") and not src.temp.get("fx_decoy_passed")
                and _body(normal) and _tag(normal, "Distraction(Bait)")):
            others = [x for x in foes if x is not normal and _body(x) and x.pos == "F"
                      and not _has(x, "hidden") and (src.ranged or src.flying or not x.flying)
                      and getattr(g, "reach", lambda *_: True)(src, x)]
            if others:
                src.temp["fx_decoy_passed"] = True
                g.mark(src.seat, "Dragon Kata", S, "Bypassed one decoy for a legal Front duel")
                return others[0]
    if src.name == "Astral Aegis Spire" and g.gate(src.seat, src.name, S):
        if any(x is not src and x.faction == "Elvenon" and "Marksman" in x.roles and
               x.pos == "B" for x in g.board(src.seat)):
            lanes = {x.lane for x in g.board(1-src.seat) if x.hp < x.maxhp and not _has(x, "hidden")}
            options = []
            for l in LANES:
                line = [x for x in g.board(1-src.seat, l) if not _has(x, "hidden")]
                if l in lanes and line:
                    options.append(next((x for x in line if x.pos == "F"), line[0]))
            if options:
                v = _pick(g, src.name, "Astral Sight lane", options + [normal])
                if v is not normal:
                    g.mark(src.seat, src.name, S, f"Wounded lane {v.lane}; retain Front priority")
                return v
    if (src.name == "Sunforge Pyramid" and normal and "Distraction(Bait)" in normal.roles
            and _small(normal) and not src.temp.get("fx_lock") and g.gate(src.seat, src.name, S)
            and any(x is not src and x.faction == "Solar" and x.pos == "F" and _tag(x, "Protector")
                    for x in g.board(src.seat, src.lane))):
        hist = src.status.get("fx_beam_history")
        old = next((x for x in foes if hist == (g.turn-1, x.uid) and not _has(x, "hidden")), None)
        if old and old is not normal:
            src.temp["fx_lock"] = True
            g.mark(src.seat, src.name, S, "Ignored one small bait; kept previous target")
            return old
    return normal


def combat_event(g, event, **k):
    """Once per game event, NOT once per structure. Needed even on an empty structure board."""
    src, dst = k.get("src"), k.get("dst")
    if event == "start":
        for i in (0, 1):
            for a in g.board(i):
                if a.temp.pop("fx_kata_pending", False):
                    if _kata_duel(g, a):
                        a.temp["first_strike"] = True
                    else:
                        a.temp.pop("first_strike", None)
    elif event == "targeted" and src and dst and src.seat != dst.seat and src.ranged:
        if dst.status.get("fx_cover") and "choice" in k:
            k["choice"]["dst"] = None
            dst.status.pop("fx_cover")
            dst.status["fx_countershade"] = True
            g.mark(dst.seat, "Night Veil", S, "Cancelled first ranged target")
    elif event == "before_hit" and src and dst:
        p = k["packet"]
        if (src.status.get("fx_countershade") and k.get("counterstrike")
                and _has(src, "hidden")):
            p["n"] += 1
            src.status.pop("fx_countershade")
            g.mark(src.seat, "Night Veil", S, "Counterstrike from darkness +1")
        # A supplied provenance value is the still-included portion, not printed Attack.
        charge = min(p["n"], max(0, p.get("charge_bonus", 0)))
        pressure = min(p["n"]-charge, max(0, p.get("pressure_bonus", 0)))
        if src.temp.get("fx_root_bonuses") or src.temp.get("fx_stop_charge"):
            p["n"] -= charge
            if src.temp.get("fx_root_bonuses"):
                p["n"] -= pressure
        elif charge and src.temp.pop("fx_whiteout_bonus", False):
            p["n"] -= charge
        if src.temp.get("fx_perfect") and src.pos == dst.pos == "F" and _body(dst):
            if k.get("clean_duel", not _tag(dst, "Distraction(Bait)")):
                p["n"] += 1
                src.temp.pop("fx_perfect")
                g.mark(src.seat, "Dragon Kata", S, "First clean duel hit +1")
        if dst.temp.get("fx_rootlock") == src.seat and src.pos == "B" and "Support" in src.roles:
            p["n"] += 1
            dst.temp.pop("fx_rootlock")
            g.mark(src.seat, "Rootsnare Grove", S, "Back Support hit +1")
        if dst.temp.get("fx_howl") == src.seat and not src.ranged:
            p["n"] += 1
            dst.temp.pop("fx_howl")
        if src.temp.get("fx_lose_bonus") and src.temp.get("atk", 0) > 0:
            amount = k.get("first_bonus_attack")
            if amount is not None or src.temp["atk"] == 1:
                p["n"] = max(0, p["n"] - (1 if amount is None else amount))
                src.temp.pop("fx_lose_bonus")
            else:
                g.flag(1-src.seat, "Veil Obelisk", "Aggregate bonuses: judge identifies amount of first bonus; never remove every bonus.")
        if dst.status.get("fx_wall") and dst.status.get("fx_range_guard") and src.ranged:
            p["n"] = max(0, p["n"] - 1)
        if src.temp.get("fx_tide_hit"):
            p["damage_type"] = "Poison Damage"
            for x in g.board(src.seat):
                x.temp.pop("fx_tide_hit", None)
        if p["n"] > 0 and "fx_oath" in dst.temp:
            guard = next((x for x in g.board(dst.seat) if x.uid == dst.temp["fx_oath"]), None)
            dst.temp.pop("fx_oath")
            p["n"] = 0
            if guard:
                _effect_hit(g, guard, src, 1, "Hearthbond counter")
        if p["n"] > 0 and dst.temp.pop("fx_sunshield", False):
            p["n"] = 0
            _effect_hit(g, None, src, 1, "Solar Crown Law: unhealable")
    elif event == "after_hit" and src and dst:
        if src.temp.get("fx_must_hit") == dst.uid:
            src.temp.pop("fx_must_hit")
        if dst.status.get("fx_wall") and src.pos == "F":
            # This effect expires, not a damage packet. Do not invent a death trigger.
            dst.status.pop("fx_wall")
            if dst.hp > 0 and not dst.temp.get("_wall_reserved"):
                g.flag(dst.seat, "Ancient Rootwall", "One Front attack spent: retire surviving wall before next targeting (runner owns board removal).")
        if src.temp.get("fx_spark"):
            src.temp["fx_spark_attacked"] = True
        if src.temp.get("fx_blood"):
            g.hit(None, src, src.temp.pop("fx_blood"), "Blood Push: lose Health")
        if src.status.pop("fx_veil", False):
            src.status.pop("hidden", None)
            src.status.pop("fx_countershade", None)
        for guard in (src, dst):
            if guard.status.get("fx_gate_guard") and not guard.temp.get("fx_corridor") and g.gate(guard.seat, "Imperial War Gate", S):
                f = next((x for x in g.board(guard.seat, guard.lane) if x.faction == "Doryn"
                          and "Fighter" in x.roles), None)
                if f:
                    _add(f, "atk", 1)
                    guard.temp["fx_corridor"] = True
                    g.mark(guard.seat, "Imperial War Gate", S, f"Guard fought alongside {f.uid}: +1 Attack")
    elif event == "before_core" and src:
        for r in g.board(1-src.seat, src.lane):
            if r.status.get("fx_forest_net") and k["packet"]["n"] > 0:
                k["packet"]["n"] -= 1
                r.status.pop("fx_forest_net")
                break
    elif event == "end":
        for i in (0, 1):
            for x in _board(g, i):
                if x.temp.get("fx_spark") and (x.temp.pop("fx_spark_attacked", False) or x.temp.get("attacked")):
                    g.hit(None, x, x.temp.pop("fx_spark"), "Overclock Spark: after combat")
