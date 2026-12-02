from .common import (A, S, LANES, adjacent, attack, back, card, first, front, guardian,
                     has, lowest, role, small, speed, wounded)
from .aegeon import lose_hp, pulled


@card("Aquila Skyguard")
def aquila(c):
    u, v, s = c.u, c.v, c.src
    if (c.e == "targeted" and v in c.allies and back(v) and s.seat == c.j
            and (s.flying or s.ranged) and c.can()):
        if back(u) and not c.move(u, u.lane, "F"):
            return
        if c.redirect(u):
            u.temp["a_intercept"] = (s.uid, v.uid)
    if c.e == "before_hit" and c.incoming and u.temp.get("a_intercept", (None,))[0] == s.uid:
        if c.buff(u, "hp"):
            c.p["a_skyguard"] = True
            u.temp["a_escort"] = u.temp.pop("a_intercept")[1]
    if (c.e == "after_hit" and c.v is u and c.p.get("a_skyguard") and not c.dealt
            and u.hp > 0 and u.temp.get("_buffer", 0)):
        u.hp -= 1
        u.temp["_buffer"] -= 1
    if (c.e == "before_hit" and s and s.uid == u.temp.get("a_escort") and s.faction == "Doryn"
            and s.ranged and (c.k.get("overwatch") or c.why == "overwatch") and c.set_n(c.n+1, S)):
        del u.temp["a_escort"]


@card("Constantin Adamantguard")
def constantin(c):
    u = c.u
    if c.e == "start":
        if front(u):
            for x in c.allies:
                if back(x):
                    c.buff(x, "hp")
        if any(v.faction == "Doryn" for v in c.allies) and c.foes:
            c.buff(wounded(v for v in [u, *c.allies] if v.faction == "Doryn"), "hp", field=S)


@card("Darios Fenn")
def darios(c):
    u = c.u
    if c.strike and not u.temp.get("a_first_burst"):
        u.temp["a_first_burst"] = True
        if front(u) and role(c.v, "Tank"):
            c.set_n(c.n+2)
    if c.landed and pulled(c.v) and c.can(S):
        if c.v.core+c.v.temp.get("core", 0) > 0:
            c.buff(c.v, "core", -1, S)
        if not (front(u) and role(c.v, "Tank")):
            c.flag(S, "full burst value on pulled non-Tank has no printed numeric override")


@card("Hierophant Neocritus")
def hierophant(c):
    u, v = c.u, c.actor
    if c.self_enter or c.e == "start":
        v = first(x for x in reversed(getattr(c.g, "history_deaths", c.g.deaths))
                  if x.seat == c.i and x.lane == u.lane and x.kind == "unit" and x.hp <= 0
                  and x is not u and (not hasattr(c.g, "bin") or x.name in c.g.bin[c.i]))
    elif c.e != "death":
        return
    if v is None or v is u or v.seat != c.i or v.lane != u.lane or v.kind != "unit" or not c.can():
        return
    if u.hp <= 0 or v.hp > 0 or v.maxhp//2 <= 0 or v.name == u.name:
        return
    if not hasattr(c.g, "resurrect") or not hasattr(c.g, "kill"):
        c.flag(A, "requires sacrifice and resurrection into the correct deck zone")
        return
    if hasattr(c.g, "bin") and v.name not in c.g.bin[c.i]:
        return
    c.g.kill(u, None, "Last Rite sacrifice")
    if c.g.resurrect(v, v.maxhp//2):
        c.mark(A, f"sacrificed to resurrect {v.name} at {v.hp}")
        if (guardian(v) or role(v, "Fighter")) and c.can(S):
            v.temp["spent_attack"] = True
            c.state(v, "shield", 1, S, persistent=True)


@card("Leontius Shieldbearer")
def leontius(c):
    u, v = c.u, c.v
    if c.e == "before_hit" and c.n and v and v.seat == c.i and v is not u and v.hp <= 2 and front(u):
        local = back(v) and v.lane == u.lane
        extended = abs(LANES.index(v.lane)-LANES.index(u.lane)) == 1 and any(
            back(x) and (role(x, "Marksman", "Healer") or has(x, "healer")) for x in c.allies)
        if (local or (extended and c.can(S))) and not has(v, "shield") and c.can():
            if c.state(v, "shield", 1):
                c.p["a_leontius"] = u.uid
                if not local:
                    c.mark(S, "cover extended to adjacent lane")
    if c.e == "after_hit" and c.p.get("a_leontius") == u.uid and not v.temp.get("shield") and u.hp > 0:
        lose_hp(c, 1)
        c.mark(A, "lost 1 Health when cover broke")


@card("Maximian Bloodwarden")
def maximian(c):
    u = c.u
    if (c.e == "death" and c.actor is not u and c.actor.seat == c.i and c.actor.lane == u.lane
            and not u.temp.get("a_oath") and c.buff(u, "atk")):
        u.temp["a_oath"] = True
        c.heal(u)
        x = first(x for x in c.allies if x.faction == "Doryn")
        if c.i != c.g.active and x and c.can(S):
            x.status["a_counterpush"] = c.g.turn+1
            c.mark(S, f"{x.name}: +1 Attack reserved for next counterpush")


@card("Morvos the Jester")
def morvos(c):
    u = c.u
    if c.self_enter and u.lane == "C":
        lane = min("LR", key=lambda l: len(c.g.board(c.j, l)))
        c.move(u, lane, u.pos)
    if c.landed and c.v.hp <= 0 and not u.temp.get("a_dashkill"):
        x = first(x for x in c.targets if x is not c.v)
        if x and c.can():
            u.temp["a_dashkill"] = True
            c.hit(x, attack(u))
    if c.self_core and c.front_open and any(speed(x) or has(x, "stun_ally", "pull_ally")
            or x.name in ("Thalios Hookbearer", "Pipwick Geargrin") for x in c.allies):
        c.set_n(c.n+1, S)


@card("The Three Eagles")
def eagles(c):
    u = c.u
    if c.self_enter and c.can() and u.maxhp >= 3 and u.hp >= 2 and u.atk >= 2:
        c.flag(A, "elective 2/1 split: per-body stats unspecified; conserve printed 3/3, keep Core on main card")
        lane = min((l for l in LANES if l != u.lane), key=lambda l: len(c.g.board(c.j, l)))
        x = c.token("Eagle (split)", 1, 1, lane=lane, pos=u.pos)
        if x:
            u.atk -= 1
            u.hp -= 1
            u.maxhp -= 1
            x.ranged, x.faction = True, u.faction
            x.roles = u.roles.copy()
            x.status["a_eagle"] = u.uid
            x.status["a_other_lane"] = u.lane
            u.status["a_other_lane"] = lane
    if c.self_core and u.status.get("a_other_lane") and c.front_open:
        if any(x.name == "Force Collector" for x in c.g.board(c.i)) or any(
                cheap_defender(c.g, x) for x in c.allies):
            if u.temp.get("a_answered", set()) == {u.status["a_other_lane"]}:
                c.set_n(c.n+1, S)
        elif any(x.kind == "unit" for x in c.allies) and u.temp.get("a_answered"):
            c.flag(S, "cheap defender has no printed Force threshold")


def cheap_defender(g, x):
    if x.kind != "unit":
        return False
    cost = (g.card(x.name) or {}).get("Force")
    if cost is None or not str(cost).isdecimal():
        return False
    return has(x, "cheap_defender") or role(x, "Cheap Defender")


@card("Ursos the Bulwark")
def ursos(c):
    u = c.u
    if c.e == "after_hit" and c.v is u and c.dealt and u.hp*2 <= u.maxhp and not u.status.get("a_cart"):
        if u.hp <= 0:
            c.flag(A, "lethal crossing prints no replacement Building Health")
        elif c.can():
            u.status["a_cart"] = True
            c.state(u, "no_move", persistent=True)
            c.state(u, "no_core", persistent=True)
    if c.e == "end" and u.status.get("a_cart") and c.i != c.g.active and u.hp > 0 and front(u):
        x = first(v for v in c.allies if v.ranged and back(v))
        if x and c.can(S):
            x.status["a_counterpush"] = c.g.turn+1
            c.mark(S, f"{x.name}: +1 damage for counterpush")


@card("Valeria Stormfire")
def valeria(c):
    if c.strike and back(c.u) and c.can():
        bodies = [x for x in c.targets if small(x)]
        if small(c.v) and (len(bodies) > 1 or not front(c.v)):
            bonus = not c.u.temp.get("a_firework") and c.can(S) and (
                any(front(x) and role(x, "Tank") for x in c.allies) or any(
                    front(x) and has(x, "stun", "root") for x in c.foes))
            c.set_n(1, detail="small-body splash mode")
            if bonus:
                c.set_n(c.n+1, S)
                c.u.temp["a_firework"] = True
            c.p["a_firework_targets"] = (bodies, int(bonus))
        elif front(c.v):
            c.set_n(2, detail="Front mode")
    if c.e == "after_hit" and c.swing and "a_firework_targets" in c.p:
        bodies, bonus = c.p["a_firework_targets"]
        for x in bodies:
            if x is not c.v:
                c.hit(x, 1+bonus, why="Firework splash")
