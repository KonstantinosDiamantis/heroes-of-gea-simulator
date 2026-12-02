from .common import (
    A, S, back, card, change_target, damage_type, first, first_target,
    flying_counter, front, has, is_unit, partner, protect, reset, role,
    small, spell_seen, swarm, tank, win, wounded,
)


def sun(v):
    return role(v, "Sun") or has(v, "sun") or v.name in (
        "Azahar, the Sun Sovereign", "Azram, Colossus of the Sun", "Kaelith Sunbow", "Setkar the Bound")


@card("Azahar, the Sun Sovereign")
def azahar(c):
    if c.e == "round" and c.can():
        v = first_target(v for v in c.g.board(c.i) if v is not c.u and is_unit(v) and v.hp < 2)
        if v:
            c.status(v, "shield", value=1)
            if front(v):
                c.buff(v, "atk")
            if any(sun(x) for x in c.allies) and c.can(S):
                v.temp["cb_sun_guard"] = (c.i, c.u.name)


@card("Azram, Colossus of the Sun")
def azram(c):
    if c.core:
        c.packet(1, detail="reached open Front before exit")
        allied = any(v.name in ("Velmora Gravewhisper", "The Coral Trinity") for v in c.allies)
        if allied or spell_seen(c, c.i, roles=("Heavy Spell",)):
            if any(x.seat == c.j and x.lane == c.u.lane and role(x, "Tankkiller") for x in c.g.deaths):
                c.packet(1, S, "anti-tank removed")
    if c.died:
        c.symbolic("stone body", 2, "two smaller stone bodies have no printed HP/Attack/core allocation")


@card("Azyyz")
def azyyz(c):
    if c.e != "start" or not c.can():
        return
    allies = [v for v in c.allies if is_unit(v) and sun(v)]
    if not allies:
        return
    for v in allies:
        c.buff(v, "atk")
    # Sacrifice is a cost, not incoming damage: shields must not pay it.
    c.u.hp -= 1
    if c.u.hp <= 0:
        c.g.kill(c.u, c.u, "Burning Offering sacrifice")
        c.heal(min(allies, key=lambda x: (x.hp, x.uid)), 1, S)


@card("Jazanar ,The Mighty Giant")
def jazanar(c):
    u = c.u
    if c.e == "start" and c.can():
        building = first_target(v for v in c.targets if v.kind == "structure")
        if building:
            skips = {v.uid for v in c.targets if back(v) and small(v) and role(v, "Distraction(Bait)")}
            u.temp["cb_march_target"] = building.uid
            u.temp["cb_march_skips"] = skips
            c.mark(A, "Tower March chose Building before Core: " + building.name)
            c.flag(A, "Building priority is not a basic attack: printed Attack 0, no Building damage value")
    if c.e in ("after_hit", "enter", "death", "start") and "cb_march_target" in u.temp:
        # A rank-wide engine flag is equivalent only if EVERY remaining Back blocker
        # is one of the original bypassed distractions. Never bypass the Building.
        backs = [v for v in c.foes if back(v) and not has(v, "hidden")]
        clear = not any(v.kind == "structure" for v in c.foes)
        may_skip = clear and backs and all(v.uid in u.temp["cb_march_skips"] for v in backs)
        if may_skip and not u.temp.get("ignore_back"):
            u.temp.update(ignore_back=True, cb_march_bypass=True)
        elif not may_skip and u.temp.pop("cb_march_bypass", False):
            u.temp.pop("ignore_back", None)
    if c.core and "cb_march_target" in u.temp:
        if any(v.kind == "structure" for v in c.foes):
            c.status(u, "no_core")
            return
        if u.temp.get("cb_march_bypass"):
            c.mark(A, "Building removed; passed only the small Back distraction")
    if c.e in ("end", "core") and (c.e != "core" or c.core) and not c.u.temp.get("cb_support"):
        v = first(v for v in c.allies if back(v) and v.ranged)
        if v and c.can(S):
            v.status["cb_march_shot"] = (c.i,u.name)
            c.mark(S, "surviving giant: +1 on ranged support's next hit")
            c.u.temp["cb_support"] = True
            if c.core:
                c.packet(1, S, "surviving giant")
            else:
                u.status["cb_march_core"] = True
            c.flag(S, "duration not printed: use next support hit and next core window, no unlimited stacking")
    if c.core and u.status.pop("cb_march_core", False) and not u.temp.get("cb_support"):
        c.packet(1, S, "previously earned surviving giant bonus")


@card("Nahara and Zahri")
def nahara(c):
    if c.strike and back(c.u) and c.can():
        if c.dst.flying:
            c.packet(1, detail="flying target volley")
        else:
            v = first_target(v for v in c.targets if v is not c.dst)
            n = c.p["n"] // 2
            if v and n:
                c.p["n"] -= n
                c.p["cb_second_share"] = (v, n)
    if c.e == "after_hit" and c.basic and c.out and "cb_second_share" in c.p:
        v, n = c.p.pop("cb_second_share")
        c.hit(v, n, why="Split Volley second share")
    if c.e == "core" and c.actor is not c.u and c.actor.seat == c.i and c.actor.lane == c.u.lane:
        if back(c.u) and any(front(v) and (tank(v) or win(v)) for v in c.allies) and not c.u.temp.get("cb_cover"):
            if c.packet(1, S, "first allied core window"):
                c.u.temp["cb_cover"] = True


@card("Sarek Sunscale")
def sarek(c):
    if c.e == "after_hit" and c.basic and c.out and front(c.dst) and c.can():
        for v in c.targets:
            if v is not c.dst and small(v) and front(v) and not v.flying:
                c.hit(v, c.p["n"], why="Whirl Guard ground Splash")
    if c.e == "death" and c.src is c.u and swarm(c.actor) and front(c.u):
        c.buff(first(v for v in c.allies if back(v) and (v.ranged or v.kind == "structure")), "hp", field=S)


def bind(c, v, field):
    if c.can(field) and v.hp > 0 and not v.temp.get("cb_bound"):
        v.temp["curse"] = True
        v.temp["cb_bound"] = (c.i, c.u.name, c.u.uid)
        v.temp["heal_cap"] = min(v.temp.get("heal_cap", v.maxhp), v.maxhp // 2)
        c.mark(field, "bound target and capped healing: " + v.name)


@card("Setkar the Bound")
def setkar(c):
    if c.e == "start":
        v = first_target(v for v in c.targets if is_unit(v) and not v.temp.get("cb_bound"))
        if v:
            bind(c, v, A)
    if c.e == "death" and c.actor.temp.get("cb_bound", (None,None,None))[2] == c.u.uid:
        if any(role(v, "Protector") for v in c.allies) or spell_seen(c, c.i, names=("Sun Edict",)):
            v = first_target(v for v in c.g.board(c.j) if is_unit(v) and not has(v, "hidden", "cb_bound")
                             and abs("LCR".index(c.actor.lane)-"LCR".index(v.lane)) +
                             int(v.pos != c.actor.pos) == 1)
            if v:
                bind(c, v, S)


@card("Zaphir Dawnwing")
def zaphir(c):
    if c.landed and front(c.dst) and c.can():
        v = first_target(v for v in c.targets if v is not c.dst and is_unit(v))
        c.hit(v, 1, why="Warm Splash")
        if c.dst.hp <= 0 and any(v.flying or tank(v) for v in c.allies):
            c.hit(first_target(x for x in c.targets if back(x) and x is not v and is_unit(x)), 1, S)


@card("Borin Cloudrider")
def borin(c):
    if not c.enter or not c.u.flying or not c.can():
        return
    for pos in ("F", "B"):
        v = first_target(v for v in c.targets if v.pos == pos)
        if v:
            bonus = (v.kind == "structure" and c.can(S) and
                     any(role(x, "Siege") and x.faction == "Stonebarrow" for x in c.allies))
            dealt = c.hit(v, 1 + int(bonus), why="Cloudrider Dive")
            if dealt and v.kind == "structure":
                c.buff(c.u, "hp")
                if dealt > 1 and bonus:
                    c.mark(S, "Sky Anvil +1 building damage")
    if not c.foes and any(role(x, "Siege") and x.faction == "Stonebarrow" for x in c.allies):
        c.flag(S, "no deployment Dive tower target without an actual tower-pressure window")


@card("Brom Boarhelm")
def brom(c):
    if c.core and not any(v.kind == "structure" or front(v) for v in c.foes):
        c.packet(1, detail="open Front Tower Leap")
    if c.e == "start" and c.u.lane in "LR" and spell_seen(c, c.i, names=("Tide of Aegeon", "Stonebolt Volley")):
        f = [v for v in c.foes if front(v)]
        if len(f) == 1 and small(f[0]) and c.can(S):
            c.status(c.u, "ignore_front", S)


@card("Durgan Blackaxe")
def durgan(c):
    if c.landed and front(c.dst) and c.can():
        v = first_target(v for v in c.targets if back(v))
        if v:
            pulled = has(c.dst, "pulled") or has(v, "pulled") or spell_seen(c, c.i, names=("Tide of Aegeon",), lane=c.u.lane)
            bonus = pulled and c.can(S)
            base = c.p["n"]
            n = c.hit(v, base + int(bonus), why="Axe Return Pierce")
            if bonus and n > base:
                c.mark(S, "+1 pierce to gathered second target")


@card("Hilder Ironshot")
def hilder(c):
    u = c.u
    if (c.e == "after_hit" and c.inc and c.dealt and not c.src.ranged
            and not (c.p.get("shot") or c.k.get("shot")) and (c.basic or c.k.get("melee"))):
        u.status.pop("cb_shots", None)
    if c.strike and c.can():
        if not (u.ranged or c.p.get("shot") is True or c.k.get("shot") is True):
            c.flag(A, "Ironshot Overwatch says shot; printed Ground Melee basic hit is not a shot")
            return
        who, n = u.status.get("cb_shots", (None, 0))
        if reset(u):
            n = 0
        if n and who != c.dst.uid:
            if wounded(c.dst) and any(front(v) and (role(v,"Guardian","Tank") or
                                      v.name == "Alderyx, Guardian of the Hearth") for v in c.allies) and c.can(S):
                c.mark(S, "kept overwatch stacks on wounded target switch")
            else:
                n = 0
        if n:
            c.packet(n, detail="Ironshot Overwatch")
        c.p["cb_shot"] = n+1
    if c.e == "after_hit" and c.out and c.basic and "cb_shot" in c.p:
        u.status["cb_shots"] = (c.dst.uid, c.p["cb_shot"])
        c.mark(A, "next shot stack earned")


@card("Kraggi Twins")
def kraggi(c):
    if c.core and not any(front(v) for v in c.foes):
        c.packet(2, detail="Bomb Sprint then live exit")
        if c.u.temp.get("cb_decoy"):
            c.packet(1, S, "defender attacked decoy")
    if c.e == "after_hit" and c.src and c.src.seat == c.j and c.dst in c.allies and c.basic:
        if c.dst.name in ("Borik Rootdelver", "Torvik Deepdelver"):
            c.u.temp["cb_decoy"] = True


@card("Moria Hogs")
def moria(c):
    if c.enter:
        c.flag(A, "two-lane split is optional; no allocation of the 3 Health or single card-level core total printed")
    if c.e in ("enter", "start") and any(v.name == "The Guard of Seven" or swarm(v)
                                          for v in c.g.board(c.i) if v is not c.u and v.lane != c.u.lane):
        c.flag(S, "split defense enables two side lanes but specifies no body/core allocation")


@card("The Iron Fellowship")
def fellowship(c):
    if c.e == "after_hit" and c.dst in c.allies and c.dealt and is_unit(c.dst) and c.can():
        if c.u.status.get("cb_anvil_attack"):
            c.u.atk += 1
            c.mark(A, "Fellowship body gained +1 Attack")
        else:
            c.u.maxhp += 1
            c.u.hp += 1
            c.mark(A, "Fellowship body gained +1 Health")
        c.u.status["cb_anvil_attack"] = not c.u.status.get("cb_anvil_attack")
        v = first(v for v in c.allies if v.faction == "Stonebarrow" and v.hp < 2)
        c.buff(v, "hp", field=S)


@card("Torvik Deepdelver")
def torvik(c):
    u = c.u
    if c.e == "start" and u.lane == "C" and any(swarm(v) for v in c.foes) and not u.status.get("cb_swapped") and c.can(S):
        old = list(c.targets)
        lane = min("LR", key=lambda l: len(c.g.board(c.j, l)))
        if c.g.move(u, lane, u.pos):
            u.status["cb_swapped"] = True
            c.mark(S, "moved Center to " + lane)
            for v in old:
                c.hit(v, 1, S, why="Lane Swap Mine Splash")
    if c.strike and c.can():
        who, turn, bonus = u.status.get("cb_ramp", (None, None, 0))
        if reset(u):
            u.status.pop("cb_ramp", None)
            return
        bonus = min(10, bonus+2) if who == c.dst.uid and turn == c.g.turn-1 else 0
        u.status["cb_ramp"] = (c.dst.uid, c.g.turn, bonus)
        if bonus and c.p["n"] < 10:
            c.packet(min(10-c.p["n"], bonus), detail="consecutive-target ramp")
