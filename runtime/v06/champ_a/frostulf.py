from .common import (A, S, LANES, attack, back, big, card, first, front, guardian,
                     has, lowest, role, visible, wounded)


@card("Bjorn and Sten")
def bjorn(c):
    if c.self_core and c.front_open:
        c.set_n(c.n+1)
    if c.strike and any(role(x, "Swarm") for x in c.foes):
        c.set_n(c.n-1)
    if c.self_enter:
        spent = getattr(c.g, "spent_by_lane", getattr(c.g, "_a_spent", None))
        if spent is None:
            c.flag(S, "requires enemy Force spent by lane this round; +1 tempo has no defined procedure")
        elif any(spent[c.j].get(l, 0) >= 5 for l in LANES if l != c.u.lane):
            c.flag(S, "+1 tempo has no defined procedure")


@card("Eiralyth, the Aurora Dragon")
def eiralyth(c):
    if c.e != "start" or not c.can() or has(c.u, "stun", "spent_attack"):
        return
    lanes = sorted(LANES, key=lambda l: (l != c.u.lane, LANES.index(l)))
    targets = [lowest(x for x in c.g.board(c.j, l) if visible(x)) for l in lanes]
    targets = [x for x in targets if x is not None][:2]
    if not targets:
        return
    c.u.temp["spent_attack"] = True
    hit_lanes = []
    for x in targets:
        lane = x.lane
        if c.hit(x, 1, why="Aurora Breath magic"):
            hit_lanes.append(lane)
        for a in c.g.board(c.i, lane):
            if a is not c.u and not a.flying:
                c.buff(a, "hp")
    if len(hit_lanes) == 2:
        for lane in hit_lanes:
            v = first(x for x in c.g.board(c.i, lane) if x is not c.u and guardian(x))
            if v and not has(v, "shield"):
                if c.state(v, "shield", 1, S, persistent=True):
                    v.status["shield_from_ally"] = c.u.uid


@card("Eirik Runebinder")
def eirik(c):
    if c.e == "start" and c.can():
        v = first(v for v in c.foes if front(v) and v.kind != "structure")
        if v:
            c.state(v, "root")
            if v.core+v.temp.get("core", 0) > 0:
                c.buff(v, "core", -1)
    if c.e == "end" and c.casts(c.i):
        x = first(x for x in c.allies if back(x))
        if x:
            dest = min((l for l in LANES if abs(LANES.index(x.lane)-LANES.index(l)) == 1),
                       key=lambda l: len(c.g.board(c.j, l)))
            c.move(x, dest, x.pos, S)


@card("Hroth the White")
def hroth(c):
    if c.e == "death" and c.actor is c.u:
        v = first(x for x in c.foes if front(x) and attack(x) > 0)
        c.buff(v, "atk", -1)
    if c.e == "start" and c.can(S):
        ally = first(x for x in c.allies if x.ranged)
        if ally:
            x = first(x for x in c.g.board(c.j) if x.lane != c.u.lane and visible(x) and role(x, "Pressure"))
            if x and c.move(x, c.u.lane, x.pos, S):
                x.temp["pulled"] = True
                c.buff(ally, "hp", field=S)


@card("Ragna Frostspear")
def ragna(c):
    u, v, s = c.u, c.v, c.src
    if c.e == "start" and not u.atk and any(role(x, "Wincondition") for x in c.foes):
        c.flag(A, "printed Attack 0: contact alone is not a hit; no free Snare")
    if c.landed and role(v, "Wincondition") and c.can():
        c.state(v, "snare")
        if v.hp > 0 and v.core+v.temp.get("core", 0) > 0:
            c.buff(v, "core", -1)
    if c.self_core and c.front_open:
        c.set_n(c.n+1)
    if c.e == "targeted" and s.seat == c.j and v is u and front(s) and any(
            x.ranged and back(x) for x in c.allies) and c.can(S):
        c.state(s, "no_move", field=S)
        s.temp["a_snare_push"] = u.uid
    if (c.e == "before_hit" and s in c.allies and s.ranged and back(s) and v
            and v.temp.get("a_snare_push") == u.uid and front(v)):
        c.set_n(c.n+1, S)


@card("Sigrun Stormshield")
def sigrun(c):
    u = c.u
    if c.e == "start":
        u.temp["a_had_foes"] = bool(c.foes)
    # First contact is already after lane combat but before committing its Core packet.
    # With no contacts, the ordinary end event resolves the heal instead.
    if c.e in ("postcombat", "core", "end") and not u.temp.get("a_marshalled") and c.can():
        u.temp["a_marshalled"] = True
        x = wounded(c.allies) or first(c.allies)
        if x:
            c.heal(x)
            if not c.foes and u.temp.get("a_had_foes") and any(
                    front(a) and role(a, "Tank", "Swarm") for a in c.allies):
                if c.buff(x, "core", field=S) and c.e == "core" and x is c.actor:
                    c.p["n"] += 1


@card("The Frostfang Pack")
def pack(c):
    if c.e == "before_hit" and c.v is c.u and c.n and c.single() and c.can():
        count = c.u.status.get("a_pack_hits", 0)
        if count < 2:
            c.u.status["a_pack_hits"] = count+1
            # Print protects Attack, not HP. A body-aware engine can report attrition.
            if c.p.get("attack_loss", 0) > 0:
                c.p["attack_loss"] = 0
                c.mark(A, "body absorbed Attack attrition")
            else:
                c.flag(A, "two contacts protect aggregate Attack; per-body attrition is not specified")
    if c.self_enter:
        x = first(v for v in c.foes if big(v))
        if x:
            c.buff(c.u, "atk", field=S)
            if x.core + x.temp.get("core", 0) > 0:
                c.buff(x, "core", -1, S)
