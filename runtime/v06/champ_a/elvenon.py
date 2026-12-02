from .common import (A, S, LANES, attack, back, card, dtype, first, front, has,
                     lowest, role, small, visible)


@card("Elysara Dawnhand")
def elysara(c):
    if c.e != "death" or c.actor.seat != c.j or c.actor.lane != c.u.lane:
        return
    if small(c.actor):
        c.token("Cursed Hog", 0, 1)
    if role(c.actor, "Swarm") and any(dtype(c.g, x) in ("Poison Damage", "Splash Damage") for x in c.allies):
        c.token("Cursed Hog", 0, 1, field=S)


@card("Kaelith Sunbow")
def kaelith(c):
    if c.strike and c.can():
        if c.v.hp == c.v.maxhp:
            c.set_n(c.n+1)
        elif c.v.hp < c.v.maxhp:
            c.p["a_wounded"] = True
    if c.landed and c.p.get("a_wounded"):
        elven_spell = any(c.g.card(n).get("Φατρία") == "Elvenon" for n in c.casts(c.i))
        if elven_spell and c.can(S):
            x = first(x for x in c.targets if x is not c.v and x.hp == x.maxhp)
            if x:
                c.hit(x, 1, S)
                return
        c.state(c.v, "stun")


@card("Lerthin and Kalira")
def twins(c):
    u, s, v = c.u, c.src, c.v
    if c.strike and len(c.targets) >= 2 and c.can():
        c.set_n(1, detail="Twin Harmonics first target")
        x = first(x for x in c.targets if x is not v)
        if any(a.faction == "Elvenon" and role(a, "Marksman") for a in c.allies) and c.can(S):
            c.state(x, "a_range_mark", u.uid, S)
        else:
            c.state(x, "a_harmonic", u.uid)
    elif c.e == "before_hit" and s and s is not u and s.seat == c.i and v and v.temp.get("a_harmonic") == u.uid:
        if c.n and c.set_n(c.n+1):
            del v.temp["a_harmonic"]
    if c.e == "targeted" and s is not u and s.seat == c.i and s.ranged:
        x = first(x for x in c.g.board(c.j, s.lane) if x.temp.get("a_range_mark") == u.uid and visible(x))
        if x and c.redirect(x, S):
            del x.temp["a_range_mark"]
        elif x is v:
            del x.temp["a_range_mark"]


@card("Nevran Frosthorn")
def nevran(c):
    u = c.u
    if c.strike and not u.temp.get("a_lance"):
        u.temp["a_lance"] = True
        if has(u, "root", "frozen", "reset"):
            return
        if not any(role(v, "Swarm") for v in c.foes):
            # A witnessed cleanup preserves +1 instead of adding it on top of +2.
            if u.temp.get("a_lance_clear") and c.can(S):
                c.set_n(c.n+1, S)
            else:
                c.set_n(c.n+2)
    if (c.e == "death" and c.actor.seat == c.j and c.actor.lane == u.lane and role(c.actor, "Swarm")
            and c.src in c.allies and (dtype(c.g, c.src) == "Zap Damage" or
                (dtype(c.g, c.src) == "Splash Damage" and has(c.src, "charge")))):
        u.temp["a_lance_clear"] = True


@card("Queen Otulissa")
def queen(c):
    u, v, s = c.u, c.v, c.src
    if c.e not in ("targeted", "before_hit") or u.temp.get("a_decree") or not c.can():
        return
    defense = c.e == "before_hit" and c.basic and c.n and s and s.ranged and s.seat == c.j
    offense = c.e == "targeted" and s and s.seat == c.i
    x = v if defense else s if offense else None
    if not x or x is u or x.seat != c.i or not (x.flying or role(x, "Marksman")):
        return
    far = x.lane != u.lane
    perch = c.can(S) and any(a.flying for a in c.g.board(c.i) if a is not u)
    if far and (not perch or abs(LANES.index(x.lane)-LANES.index(u.lane)) != 1):
        return
    if defense:
        used = c.buff(x, "hp")
    else:
        target = lowest(y for y in c.g.board(c.j) if visible(y) and 0 < y.hp < y.maxhp
                        and (not y.flying or x.flying or x.ranged))
        used = c.redirect(target)
    if used:
        u.temp["a_decree"] = True
        if perch:
            if far:
                c.mark(S, "granted Decree from adjacent lane")
            if sum(not (y.ranged or y.flying) for y in c.g.board(c.j, x.lane)) == 1:
                c.state(x, "bypass_ground", field=S)
            elif any(not (y.ranged or y.flying) for y in c.g.board(c.j, x.lane)):
                c.flag(S, "one ground blocker only; blanket bypass would ignore multiple blockers")


@card("Sylvaris Twinblade")
def sylvaris(c):
    if c.strike and len(c.targets) >= 2 and c.can():
        c.p["a_chain"] = True
        if any(dtype(c.g, x) == "Splash Damage" or x.name == "Thalios Hookbearer"
               or has(x, "pull_ally") for x in c.allies):
            c.set_n(c.n+1, S)
    if c.landed and c.p.get("a_chain"):
        c.hit(first(x for x in c.targets if x is not c.v), max(0, attack(c.u)-1))


@card("Therin Silverbow")
def therin(c):
    u = c.u
    if c.landed and front(c.v):
        x = first(x for x in c.targets if back(x))
        if c.hit(x, attack(u), why="Line Pierce") and any(
                has(y, "pulled", "tide_pull", "ram_aligned") for y in (x, c.v)):
            u.temp["a_geometry"] = True
    if c.self_core and u.temp.get("a_geometry") and c.front_open:
        c.set_n(c.n+1, S)


@card("Vaelorin Starweaver")
def vaelorin(c):
    u = c.u
    if c.e == "start" and c.can():
        x = first(c.foes)
        if x:
            c.state(x, "a_astral_mark", u.uid, persistent=True)
            x.status["marked"] = True
    if c.e == "death" and c.actor.status.get("a_astral_mark") == u.uid and c.can():
        c.flag(A, "requires the fallen unit's last executed small skill, its timing and copy eligibility")
        if any(has(v, "spell_chain") for v in c.allies) or len(c.casts(c.i)) >= 2:
            c.flag(S, "no executable copied small skill to discount by 1 Magic")
