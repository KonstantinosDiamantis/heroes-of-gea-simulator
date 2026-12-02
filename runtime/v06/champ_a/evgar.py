from .common import (A, S, LANES, attack, back, building, card, first, front, guardian,
                     has, lowest, role, small, visible)


@card("Alderyx, Guardian of the Hearth")
def alderyx(c):
    u, v, s = c.u, c.v, c.src
    if (c.e == "before_hit" and c.n and v in c.allies and back(v) and v.hp < 2 and front(u)
            and not u.temp.get(("a_guarded", v.uid)) and (s is None or s.seat == c.j) and c.can()):
        u.temp["a_guarded", v.uid] = True
        c.p["dst"], c.p["a_guardian"] = u, u.uid
        c.mark(A, f"took next hit instead of {v.name}")
    if c.e == "after_hit" and c.p.get("a_guardian") == u.uid and c.dealt and u.hp > 0:
        c.heal(u)
        if c.i != c.g.active and c.can(S):
            for x in c.allies:
                if x.faction == "Evgar":
                    x.status["a_counterpush"] = c.g.turn+1
                    c.mark(S, f"{x.name}: +1 Attack reserved for counterpush")


@card("Aldric Crownwall")
def aldric(c):
    if c.e == "start" and c.u.atk == 0 and any(building(x) for x in c.foes):
        c.flag(A, "Building priority does not grant a unit attack to printed Attack 0")
    if c.e == "targeted" and c.src is c.u:
        c.redirect(first(x for x in c.targets if building(x)))
    if c.self_core and not any(building(x) for x in c.foes) and (back(c.u) or c.front_open):
        c.set_n(c.n+1)
    if c.e == "start" and any(role(x, "Tankkiller") for x in c.foes) and (
            any(x.name == "Thalios Hookbearer" for x in c.allies) or any(
                "Heavy Spell" in c.g.card(n).get("Role", "") or n == "Tide of Aegeon" for n in c.casts(c.i, c.u.lane))):
        c.flag(S, "removal has no specified damage, displacement destination, or banish procedure")


@card("Graven Stonewing")
def graven(c):
    if c.strike and (c.v.flying or (role(c.v, "Support") and attack(c.v) >= 3)):
        c.set_n(c.n+1)
    if (c.e == "before_hit" and c.n and c.v in c.allies and c.v.name in (
            "Ashmaw", "Blimzo Skybomb", "Pogo Crookedwing") and c.src and c.src.seat == c.j
            and (c.k.get("counter") or "counter" in c.why) and not c.u.temp.get("a_airguard")):
        if c.set_n(0, S):
            c.u.temp["a_airguard"] = True


@card("Merovan the Grey")
def merovan(c):
    if c.strike and c.can():
        u, v = c.u, c.v
        bonus = (not u.temp.get("a_firestorm") and back(u) and c.can(S) and any(
            front(x) and (role(x, "Tank") or guardian(x)) for x in c.allies))
        if role(v, "Swarm"):
            targets = []
            n = 2
        else:
            targets = [x for x in c.targets if x is not v][:1]
            n = 1
        c.set_n(n, detail="Firestorm Shot")
        if bonus:
            c.set_n(n+1, S)
        u.temp["a_firestorm"] = True
        c.p["a_firestorm"] = targets, int(bonus)
    if c.e == "after_hit" and c.swing and "a_firestorm" in c.p:
        others, boost = c.p["a_firestorm"]
        for x in others:
            c.hit(x, 1+boost, why="Firestorm splash")


@card("Princess Elowen Brightcrown")
def princess(c):
    u = c.u
    if c.e == "start" and back(u) and c.can() and not has(u, "spent_attack", "stun"):
        x = first(x for x in c.targets if back(x) or (small(x) and role(x, "Swarm")))
        if x:
            u.temp["spent_attack"] = True
            c.hit(x, 1, why="Royal Longshot splash")
    if c.e == "spell" and c.k["seat"] == c.j and c.k["choice"][0] != u.lane and (
            "Light Spell" in c.g.card(c.k["name"]).get("Role", "") and any(
                role(x, "Distraction(Bait)") for x in c.allies)):
        c.flag(S, "Core chip window has no specified recipient or tower-hit timing")


@card("Ser Garan Vale")
def garan(c):
    u = c.u
    if c.e == "before_hit" and c.v is u and c.n and front(u) and any(back(x) for x in c.allies):
        if not u.temp.get("a_reliable") and c.set_n(c.n-1):
            u.temp["a_reliable"] = True
    if c.e == "start" and front(u):
        x = first(x for x in c.allies if back(x) and (x.name in (
            "Princess Elowen Brightcrown", "Silas Brasshot") or role(x, "Siege")))
        c.buff(x, "hp", field=S)


@card("Ser Meegan Ight")
def meegan(c):
    u = c.u
    if c.self_enter and len(c.foes) >= 2 and c.can():
        cleared = False
        for x in c.foes:
            if c.hit(x, 2, why="Mega Drop splash") and x.hp <= 0 and role(x, "Swarm"):
                cleared = True
        if cleared and u.hp > 0 and c.can(S):
            u.status["a_jump"] = True
    if c.self_core and c.front_open and u.status.get("a_jump") and c.set_n(c.n+1, S):
        del u.status["a_jump"]


@card("The Guard of Seven")
def guard(c):
    u = c.u
    if c.self_enter:
        c.flag(A, "optional multi-lane deployment has seven named recruits but only 3 aggregate HP/ATK; no per-recruit split")
    if (c.e == "before_hit" and c.v is u and c.n and u.lane not in u.status.get("a_guard_lanes", ())
            and c.set_n(c.n-1)):
        u.status.setdefault("a_guard_lanes", []).append(u.lane)
    if c.e == "start":
        pressure = first(v for v in c.allies if role(v, "Pressure"))
        if pressure and any(role(x, "Wincondition") and has(x, "split", "split_wincondition") for x in c.g.board(c.i)):
            c.buff(pressure, "hp", field=S)
