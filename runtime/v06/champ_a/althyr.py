from .common import A, S, back, beastroot, card, first, front, has, role, wounded


@card("Aelira Stormfeather")
def aelira(c):
    if c.self_enter and c.can():
        # Choose ground against anti-air; the alternative is the printed flying form.
        ground = any(v.ranged or v.flying for v in c.foes)
        c.u.flying = not ground
        c.state(c.u, "form", "Empress/Order" if ground else "Spirit/Magic", persistent=True)
        if any(has(v, "scout", "split") for v in c.g.board(c.i) if v is not c.u) and c.foes:
            c.flag(S, "lane tempo +1 has no defined counter or play window")


@card("Elder Oakheart")
def elder(c):
    u, v, s = c.u, c.v, c.src
    if c.e == "start" and c.can():
        x = first(c.foes)
        if x:
            x.temp["root"] = True
            c.state(x, "a_root_mark", u.uid)
    if (c.e == "before_hit" and c.n and v and v.temp.get("a_root_mark") == u.uid
            and s and s.seat == c.i and s is not u):
        if c.set_n(c.n+1):
            v.temp.pop("a_root_mark")
            c.p["a_grove"] = u.uid
    if c.e == "after_hit" and c.dealt and c.p.get("a_grove") == u.uid and beastroot(s):
        c.heal(wounded(x for x in c.g.board(c.i) if x is not u and x.faction == "Althyr"), field=S)


@card("Kalvira")
def kalvira(c):
    u = c.u
    if c.e == "after_hit" and c.v is u and c.dealt and u.hp > 0 and not u.temp.get("a_thorn"):
        if c.buff(u, "atk", 2 if c.src and c.src.hp > u.hp else 1):
            u.temp["a_thorn"] = True
    if c.e == "death" and c.actor.seat == c.j and any(beastroot(x) for x in c.allies) and c.can(S):
        u.status["a_predator"] = u.status.get("a_predator", 0) + 1
        c.mark(S, "stored +1 Attack for next hit")
    if c.strike and u.status.get("a_predator") and c.can(S):
        c.set_n(c.n+u.status.pop("a_predator"), S)


@card("Sylwen Greeneye")
def sylwen(c):
    u, v, s = c.u, c.v, c.src
    if c.strike and v.hp == v.maxhp and not u.temp.get("a_snared") and c.can():
        c.p["a_greeneye"] = True
    if c.landed and c.p.get("a_greeneye") and v.hp > 0:
        u.temp["a_snared"] = True
        v.temp["snare"] = True
        c.state(v, "a_greeneye_mark", u.uid)
    if c.e == "before_hit" and c.n and s and s.seat == c.i and s is not u and v and v.seat == c.j:
        if v.temp.get("a_greeneye_mark") == u.uid and beastroot(s) and c.set_n(c.n+1):
            v.temp.pop("a_greeneye_mark")
    if (c.e == "after_hit" and c.dealt and s and s.seat == c.i and role(s, "Marksman")
            and v and v.seat == c.j and has(v, "snare")):
        c.state(v, "no_heal", field=S)


@card("Thalanor Wildroot")
def thalanor(c):
    u, v, s = c.u, c.v, c.src
    if c.e in ("start", "after_hit") and 0 < u.hp <= 2 and not u.temp.get("a_bulwark"):
        if c.buff(u, "hp"):
            u.temp["a_bulwark"] = True
    if (c.e == "before_hit" and c.n and s and s.seat == c.j and s.ranged and c.basic
            and v in c.allies and front(u) and back(v) and 0 < u.hp-u.temp.get("_buffer", 0) <= 2
            and not u.temp.get("a_cover") and c.set_n(0)):
        u.temp["a_cover"] = True
        if role(v, "Support") and c.can(S):
            c.buff(v, "hp", field=S)
            u.temp["a_cancel_charge"] = True
    if (c.e == "before_hit" and u.temp.get("a_cancel_charge") and s and s.seat == c.j
            and s.lane == u.lane and role(s, "Pressure") and s.temp.get("charge_bonus", 0) > 0):
        if c.set_n(c.n-s.temp["charge_bonus"], S):
            del u.temp["a_cancel_charge"]


@card("The Court of Lightwings")
def court(c):
    u = c.u
    if c.e == "body_death" and c.actor is u and u.hp > 0 and c.can():
        u.temp["a_choir"] = u.temp.get("a_choir", 0)+1
    if c.e == "before_hit" and c.basic and c.src in c.allies and u.temp.get("a_choir"):
        c.set_n(c.n+u.temp.pop("a_choir"))
    if c.e == "after_hit" and c.v is u and c.dealt and u.hp > 0:
        c.flag(A, "swarm body loss is not inferable from aggregate HP; requires body_death")


@card("The Three Thornbound")
def thornbound(c):
    u, s = c.u, c.src
    if c.e == "before_hit" and c.v is u and c.n > 0 and c.can():
        body = c.k.get("body", c.p.get("body"))
        if body is None:
            # The first contact with a fresh card necessarily encounters an intact shield.
            if not u.status.get("a_first_shield"):
                u.status["a_first_shield"] = True
                c.set_n(c.n-1)
            else:
                c.flag(A, "subsequent contacts require the identity of the struck body")
        else:
            broken = u.status.setdefault("a_broken", set())
            if body not in broken:
                broken.add(body)
                c.set_n(c.n-1)
    if (c.e == "before_hit" and c.basic and front(u) and s in c.allies and back(s)
            and role(s, "Marksman", "Siege") and c.v and c.v.lane == u.lane):
        c.set_n(c.n+1, S)
