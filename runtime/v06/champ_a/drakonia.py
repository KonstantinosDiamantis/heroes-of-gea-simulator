from .common import (A, S, LANES, adjacent, attack, back, card, dtype, first, front,
                     guardian, has, lowest, role, speed)
from .aegeon import lose_hp


@card("Akari, Aori and Kinri")
def sky_flood(c):
    u = c.u
    if c.e == "after_hit" and c.v is u and c.dealt and (
            dtype(c.g, c.src) in ("Zap Damage", "Splash Damage") or "zap" in c.why or "splash" in c.why):
        u.temp["a_splashed"] = True
    if c.strike and role(c.v, "Tank") and not u.temp.get("a_splashed"):
        c.set_n(c.n+2)
    if c.e == "spell" and c.k["seat"] == c.j and c.k["choice"][0] == u.lane:
        if any(x.name in ("Ashmaw", "Blimzo Skybomb") for x in c.allies):
            spell = c.g.card(c.k["name"])
            if u in c.k["choice"][1:] and "Flying" in spell.get("Ability", ""):
                c.buff(first(x for x in c.allies if role(x, "Wincondition")), "core", field=S)
            else:
                c.flag(S, "requires confirmed flying-counter spell spent on the air swarm")


@card("Akio Masamori")
def akio(c):
    u = c.u
    if c.strike and c.n and not u.temp.get("a_draw") and c.set_n(2*c.n):
        u.temp["a_draw"] = c.p["a_draw"] = True
    if c.e == "after_hit" and c.swing and c.p.get("a_draw"):
        if c.v.hp > 0 and u.hp > 0:
            lose_hp(c, 1)
            c.mark(A, "target survived: lost 1 Health")
        elif c.v.hp <= 0 and ("Dragon Kata" in c.casts(c.i, u.lane) or any(
                x.faction == "Drakonia" and (role(x, "Duelist") or has(x, "duelist")) for x in c.allies)):
            c.flag(S, "Duelist Tempo repeats First Draw's existing no-loss-on-kill condition")


@card("Daigo Tetsuyama, the Living Mountain")
def daigo(c):
    u = c.u
    if c.e == "round" or c.self_enter:
        u.temp["a_origin"] = (u.lane, u.pos)
    if c.e == "before_hit" and c.v is u and c.n and (
            c.src and ((c.basic and c.src.ranged) or dtype(c.g, c.src) == "Splash Damage") or "splash" in c.why):
        c.set_n(c.n-1)
    if c.e == "end" and u.temp.get("a_origin") == (u.lane, u.pos) and not u.temp.get("moved"):
        if "moved" not in u.temp and not getattr(c.g, "tracks_moves", False):
            c.flag(A, "same final square does not prove a stationary round without movement history")
        elif c.can():
            u.maxhp += 1
            u.hp += 1
            c.mark(A, "held position for the round: gained 1 Health")
    if c.e == "start" and front(u) and any(x.faction == "Drakonia" and adjacent(u, x)
            for x in c.g.board(c.i) if x is not u):
        for x in c.allies:
            if back(x):
                c.buff(x, "hp", field=S)


@card("Jin Bao")
def jin(c):
    u, s = c.u, c.src
    if c.e == "before_hit" and c.basic and c.incoming and not s.ranged:
        c.p["a_bamboo"] = 2 if s.hp < s.maxhp else 1
        c.p["a_waited"] = not u.temp.get("attacked")
    if c.e == "after_hit" and c.incoming and c.dealt and c.p.get("a_bamboo"):
        if c.hit(s, c.p["a_bamboo"]) and c.p.get("a_waited"):
            c.state(s, "stun", field=S)


@card("Koyosi")
def koyosi(c):
    if c.e in ("enter", "start") and (c.self_enter or c.e == "start"):
        if not any(front(x) for x in c.g.board(c.i, c.u.lane)):
            x = c.token("Guardian", 0, 2)
            if x:
                x.roles.add("Guardian")
    if (c.e == "targeted" and c.src.seat == c.j and front(c.src) and back(c.v)
            and c.v.seat == c.i and c.v.lane == c.u.lane and c.src.lane == c.u.lane
            and any(role(x, "Tank") or guardian(x) for x in c.allies)):
        c.hit(c.src, 1, S)


@card("Master Shenzai, the Thousandfold Blade")
def shenzai(c):
    u, v = c.u, c.v
    if c.landed:
        x = lowest(x for x in c.targets if x is not v)
        if x and c.hit(x, max(int(x.hp == 1), attack(u)-1), why="Thousandfold Blade second hit") and x.hp <= 0:
            ally = first(a for a in c.allies if a.faction == "Drakonia")
            c.state(ally, "a_next_duel", 1, S, persistent=True)


@card("Po")
def po(c):
    u, s, v = c.u, c.src, c.v
    if c.e != "before_hit" or not c.n or not v or v is u or v.seat != c.i or v.lane != u.lane:
        return
    spell_name = c.k.get("why", "")
    spell = c.k.get("spell") or (s is None and (c.g.card(spell_name) or {}).get("kind") == "spell"
                                 and spell_name in c.casts(c.j, v.lane))
    if not ((s and s.seat == c.j and c.basic and s.ranged) or spell):
        return
    if c.set_n(c.n-2):
        if s and s.hp > 0:
            c.hit(s, 1, why="Deflect Palm return")
        elif spell:
            c.flag(A, "spell has no attacker unit to receive the return damage")
    if spell and any(back(x) and role(x, "Wincondition") for x in c.allies):
        c.flag(S, "making a spell response worse by 1 value has no specified unit")


@card("Renji Kurobane")
def renji(c):
    u, v = c.u, c.v
    if c.strike:
        c.p["a_theft"] = ("atk" if v.temp.get("atk", 0) > 0 or v.status.get("atk", 0) > 0 else
                          "hp" if v.temp.get("_buffer", 0) > 0 else None)
    if c.landed and v.hp <= 0 and c.p.get("a_theft") and c.can():
        ally = first(v for v in c.allies if has(v, "hidden") or speed(v)) if c.can(S) else None
        x = ally or u
        key = c.p["a_theft"]
        c.buff(x, key)
        x.status.setdefault("a_theft_carry", []).append((c.g.turn+1, key))
        if ally:
            c.mark(S, "transferred stolen bonus to " + x.name)


@card("Ryuzan Arashimori, Rider of the Crimson Flame")
def ryuzan(c):
    u = c.u
    if c.strike and front(u) and not has(u, "root", "frozen", "reset") and not u.temp.get("a_charge"):
        if c.set_n(c.n+1):
            c.p["a_crimson"] = u.temp["a_charge"] = True
    if c.landed and c.p.get("a_crimson"):
        c.hit(first(x for x in c.targets if back(x) and x is not c.v), 1, why="Crimson Flame splash")
        if c.v.hp <= 0:
            has_dragon = any(v.flying or role(v, "Dragon") for v in c.allies)
            origin = u.lane
            lane = min((l for l in LANES if abs(LANES.index(l)-LANES.index(origin)) == 1),
                       key=lambda l: len(c.g.board(c.j, l)))
            if c.move(u, lane, u.pos) and has_dragon and c.can(S):
                markers = getattr(c.g, "lane_markers", None)
                if markers is None:
                    c.g.lane_markers = markers = {}
                markers[(c.i, origin, "Burning")] = markers.get((c.i, origin, "Burning"), 0)+1
                c.mark(S, f"left Burning marker in {origin}; no damage tick printed")


@card("Shuren Kaori")
def shuren(c):
    u = c.u
    if c.e == "before_hit" and c.incoming and c.basic and c.n > c.src.atk and c.can():
        c.p["a_mirror"] = True
        if has(u, "shield") and has(u, "ally_shield", "shield_from_ally"):
            if c.hit(c.src, c.n//2, S, why="Calm Form pre-shield mirror"):
                c.p["a_mirror"] = False
        elif has(u, "shield"):
            c.flag(S, "requires shield provenance (granted by another ally)")
    if c.e == "after_hit" and c.incoming and c.dealt and c.p.get("a_mirror"):
        c.hit(c.src, c.dealt//2, why="Kaori Mirror")


@card("Wukong")
def wukong(c):
    u, v = c.u, c.v
    if c.e == "start" and not c.allies:
        c.buff(u, "hp")
    if c.strike and not u.temp.get("a_staff"):
        u.temp["a_staff"] = True
        c.p["a_staff"] = front(v)
    if c.landed and c.p.get("a_staff"):
        x = first(x for x in c.targets if x is not v and adjacent(v, x))
        if c.can(S) and any(role(x, "Swarm") or x.name == "Decoy" for x in c.allies):
            support = first(x for x in c.targets if back(x) and role(x, "Support"))
            if support and support is not x and c.hit(support, 1, S):
                return
        c.hit(x, 1)
