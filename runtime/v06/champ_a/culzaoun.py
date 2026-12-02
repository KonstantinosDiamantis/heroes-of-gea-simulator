from .common import (A, S, adjacent, attack, back, big, building, card, dtype, first,
                     front, has, lowest, machine, role, speed, wounded)


@card("AXIOM-9")
def axiom(c):
    x, u = c.actor, c.u
    if c.e != "enter" or x.seat != c.j or x.lane != u.lane or not c.can():
        return
    n = u.temp.get("a_entries", 0)
    u.temp["a_entries"] = n+1
    field = A if n == 0 else S
    if n > 1 or (n == 1 and not any(building(v) for v in c.allies)):
        return
    if role(x, "Swarm"):
        c.flag(field, "Matrix locks only the leading body; aggregate swarm Attack must not be reduced")
    elif attack(x) > 0:
        c.buff(x, "atk", -1, field)


@card("Captain Elara Voss")
def captain(c):
    u = c.u
    if c.e == "start" and c.can():
        eligible = [v for v in c.g.board(c.i) if v is not u and adjacent(u, v)]
        x = first(v for v in eligible if role(v, "Marksman")) or first(eligible)
        if x and c.buff(x, "atk" if x.hp > 1 else "hp"):
            u.temp["a_command"] = x.uid
    if (c.e == "targeted" and c.src.uid == u.temp.get("a_command") and role(c.src, "Marksman")
            and front(c.v) and not u.temp.get("a_crossfire")):
        x = wounded(v for v in c.g.board(c.j, c.src.lane) if back(v) and not has(v, "hidden"))
        if c.redirect(x, S):
            u.temp["a_crossfire"] = True


@card("Doctor Veyron Flask")
def flask(c):
    if c.landed and c.v.hp > 0 and c.can():
        v = c.v
        c.state(v, "poison", 1, persistent=True)
        c.flag(A, "first heal cannot remove this poison; no tick timing or first-heal callback is printed")
        if any(machine(x) for x in c.allies) or any("Tech" in c.g.card(n).get("Land", "") for n in c.casts(c.i)):
            other = first(x for x in c.g.board(c.j) if x.hp == 1 and adjacent(v, x) and not has(x, "hidden"))
            c.state(other, "poison", 1, S, persistent=True)


@card("Doctor Yapes")
def yapes(c):
    if c.e == "end":
        c.heal(c.u)
    if (c.e == "before_hit" and c.n and c.incoming and not c.u.temp.get("a_chemical")
            and any(has(x, "poison", "tech_marker") for x in [c.u, *c.allies, *c.foes])
            and c.set_n(c.n-1, S)):
        c.u.temp["a_chemical"] = True


@card("Law Squad")
def law(c):
    u, s, v = c.u, c.src, c.v
    if (c.e == "before_hit" and c.incoming and c.n and c.basic and not s.ranged
            and not u.temp.get("a_barricade") and c.set_n(c.n-1)):
        u.temp["a_barricade"] = True
        if speed(s):
            if back(s):
                c.move(s, s.lane, "F")
            if front(s):
                c.state(s, "no_move")
                if role(s, "Pressure") and (any(x.name == "AXIOM-9" for x in c.allies) or has(u, "tower_defense")):
                    c.state(s, "a_warrant", u.uid, S)
    if (c.e == "before_hit" and c.n and v and v.temp.get("a_warrant") == u.uid
            and s and s.seat == c.i and "Tech" in s.lands and c.set_n(c.n+1, S)):
        del v.temp["a_warrant"]


@card("Pipwick Geargrin")
def pipwick(c):
    if c.strike and c.can():
        amounts = c.k.get("zap_packets", getattr(c.g, "zap_packets", None))
        if amounts is None:
            c.flag(A, "three small Zap hits are printed, but no packet sizes; ordinary attack only")
        elif len(amounts) == 3 and all(isinstance(n, int) and n >= 0 for n in amounts):
            c.set_n(amounts[0], detail="first of three Zap hits")
            c.p["a_zaps"] = tuple(amounts)
    if c.e == "after_hit" and c.swing and c.p.get("a_zaps"):
        other = first(v for v in c.targets if v is not c.v)
        for x in (c.v, other):
            if x:
                for key in ("charge_bonus", "ramp_bonus", "a_beam_step"):
                    for d in (x.temp, x.status):
                        if d.get(key, 0) > 0:
                            c.flag(A, "Zap may reduce Ramp/Charge on up to two units; magnitude not specified")
        second = other or c.v
        c.hit(second, c.p["a_zaps"][1], why="Triple Stun Zap 2")
        c.hit(c.v if c.v.hp > 0 else second, c.p["a_zaps"][2], why="Triple Stun Zap 3")
    if (c.e == "spell" and c.k["seat"] == c.j and c.k["choice"][0] != c.u.lane and any(
            building(v) or v.name in ("The Guard of Seven", "Pogo Crookedwing") for v in c.allies)):
        c.flag(S, "lane lock and +1 defensive value do not specify a stat or duration")


@card("Silas Brasshot")
def silas(c):
    u = c.u
    if c.e not in ("targeted", "before_hit") or c.src is not u or not back(u):
        return
    guards = [v for v in c.allies if front(v)]
    if not guards:
        return
    if c.e == "targeted":
        if not (c.v.flying or back(c.v)):
            c.redirect(first(v for v in c.targets if v.flying or back(v)))
    elif c.strike:
        if c.v.flying or back(c.v):
            c.set_n(c.n+1)
        if any(role(v, "Tank") or v.name == "Jazanar ,The Mighty Giant" for v in guards):
            if c.v is max(c.targets, key=lambda x: (attack(x), x.core, -x.uid), default=None):
                c.set_n(c.n+1, S)


@card("Skrat Foul-Tail")
def skrat(c):
    if c.landed and front(c.v) and c.can():
        c.u.temp["a_recoil"] = True
        for x in c.targets:
            if x is not c.v and front(x):
                c.hit(x, attack(c.u), why="Recoil Spark splash")
    if (c.e == "before_hit" and c.basic and c.incoming and c.n and not c.src.ranged
            and c.u.temp.get("a_recoil") and c.set_n(c.n-1)):
        del c.u.temp["a_recoil"]
    if c.e == "core" and c.actor in c.allies and role(c.actor, "Wincondition") and speed(c.actor):
        if not c.casts(c.j, c.u.lane):
            c.flag(S, "+1 Core tempo does not say to add tower damage")


@card("Tink Cloudgear")
def tink(c):
    u = c.u
    if c.e == "targeted" and c.v is u and c.src.seat == c.j and c.can():
        if c.choice is None:
            c.flag(A, "Decoy requires a mutable targeted choice")
            return
        decoy = c.token("Decoy", 0, 1)
        if decoy:
            decoy.status["a_tink"] = u.uid
            c.redirect(decoy)
    if c.e == "death" and c.actor.status.get("a_tink") == u.uid and c.can():
        u.status["a_decoy_bonus"] = u.status.get("a_decoy_bonus", 0)+1
        c.mark(A, "Decoy fell: stored +1 Attack for next hit")
        machines = [v for v in c.g.board(c.i) if machine(v) and adjacent(c.actor, v)]
        if machines and not c.heal(wounded(machines), field=S):
            c.flag(S, "repair alternative needs an identified spent once-per-round small skill")
    if c.strike and u.status.get("a_decoy_bonus") and c.can():
        c.set_n(c.n+u.status.pop("a_decoy_bonus"))
