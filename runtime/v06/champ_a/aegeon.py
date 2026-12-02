from .common import A, S, back, big, card, dtype, first, front, has, role, small, visible


@card("Ayemon")
def ayemon(c):
    u, v, s = c.u, c.v, c.src
    if c.strike and front(u) and front(v) and not v.ranged and not v.flying and not has(u, "root", "frozen"):
        if not u.temp.get("a_duel") and c.set_n(c.n + 1):
            u.temp["a_duel"] = True
    if c.e == "before_hit" and c.incoming and c.basic and not s.ranged:
        c.p["a_riposte"] = not u.temp.get("attacked")
    if c.e == "after_hit" and c.incoming and c.dealt and c.p.get("a_riposte"):
        c.hit(s, 1)
    if (c.e == "before_hit" and c.basic and c.n and s and s.seat == c.j and not s.ranged
            and front(u) and v in c.allies and back(v) and not u.temp.get("a_phalanx")
            and any(x.name == "Hoplites team" or (x.faction == "Aegeon" and front(x)) for x in c.allies)
            and c.set_n(0, S, "protected back ally")):
        u.temp["a_phalanx"] = True


@card("Hoplites team")
def hoplites(c):
    u, v, s = c.u, c.v, c.src
    if c.self_enter and c.can():
        u.status["bodies"] = 3
    if (c.e == "before_hit" and c.n and s and s.seat == c.j and front(u) and v in c.allies
            and back(v) and c.single() and not u.temp.get("a_wall") and c.set_n(0)):
        u.temp["a_wall"] = True
        lose_hp(c, 1)
    if (c.e == "after_hit" and c.incoming and c.dealt and not u.temp.get("a_net") and front(u)
            and any(back(x) and x.faction == "Aegeon" and role(x, "Fighter") for x in c.allies) and c.can(S)):
        u.temp["a_net"] = True
        c.state(s, "snare", field=S)
        c.flag(S, "loss of target priority is not defined by the board rules")


def lose_hp(c, n):
    # A printed health cost is not damage (and cannot be prevented by a shield).
    u = c.u
    u.hp = max(0, u.hp - n)
    if not u.hp:
        c.g.kill(u, None, "printed health loss")


@card("Iole Starwing")
def iole(c):
    u, v = c.u, c.v
    if c.e == "targeted" and c.src is u and small(v) and c.can() and c.can(S):
        prior = first(x for x in c.targets if x.uid == u.status.get("a_beam_uid"))
        if prior and u.status.get("a_beam_turn") == c.g.turn-1 and has(prior, "slow", "root", "stun") and any(
                dtype(c.g, x) == "Zap Damage" or has(x, "slow_control") for x in c.allies):
            c.redirect(prior, S)
    if c.strike and c.can() and not has(u, "reset", "frozen"):
        step = 0
        if u.status.get("a_beam_uid") == v.uid and u.status.get("a_beam_turn") == c.g.turn-1:
            step = u.status.get("a_beam_step", 0) + 2
            c.set_n(max(c.n, min(10, c.n + step)))
        c.p["a_beam_step"] = step
    if c.landed and "a_beam_step" in c.p:
        u.status.update(a_beam_uid=v.uid, a_beam_turn=c.g.turn, a_beam_step=c.p["a_beam_step"])


def pulled(v):
    return has(v, "pulled", "tide_pull")


@card("Kyanthea Waveborn")
def kyanthea(c):
    if c.e == "start":
        v = max(c.foes, key=lambda x: (x.atk+x.temp.get("atk", 0), -x.uid), default=None)
        if v and v.atk + v.temp.get("atk", 0) > 0:
            c.buff(v, "atk", -1)
        for v in c.foes:
            if front(v) and pulled(v) and v.atk + v.temp.get("atk", 0) > 0:
                c.buff(v, "atk", -1, S)


@card("Kyron the One-Eyed")
def kyron(c):
    if c.strike and front(c.v) and len(c.foes) >= 2 and any(pulled(x) for x in c.foes):
        c.set_n(c.n+1, S)
    if c.landed and front(c.v):
        for x in c.foes:
            if back(x) and not x.flying:
                c.hit(x, 1, why="Rolling Boulder splash")


def bypass(c, condition):
    if (c.e == "targeted" and c.src is c.u and small(c.v) and not big(c.v)
            and condition and not c.u.temp.get("a_distraction")):
        if c.redirect(first(v for v in c.targets if big(v)), S):
            c.u.temp["a_distraction"] = True


@card("MINI TALOS")
def mini(c):
    if c.strike:
        c.set_n(c.n + 2*big(c.v) - role(c.v, "Swarm"))
    if c.e == "targeted":
        bypass(c, any(dtype(c.g, x) == "Zap Damage" or has(x, "reset_ally") for x in c.allies))


@card("TALOS")
def talos(c):
    if c.strike:
        if c.u.temp.get("a_armor_uid", c.v.uid) != c.v.uid:
            c.set_n(0, detail="one body per combat")
        else:
            c.u.temp["a_armor_uid"] = c.v.uid
            if c.v.kind == "unit" or role(c.v, "Tank"):
                c.set_n(c.n+2)
    if c.e == "targeted":
        bypass(c, any(x.ranged or dtype(c.g, x) == "Zap Damage" for x in c.allies))


@card("Thalios Hookbearer")
def thalios(c):
    if c.e == "start" and c.can():
        v = first(x for x in c.g.board(c.j) if x.lane != c.u.lane and visible(x)
                  and (front(x) or role(x, "Tank")) and not has(x, "root", "no_move", "frozen"))
        if v and c.move(v, c.u.lane, v.pos):
            v.temp["pulled"] = True
            c.hit(v, 1)
            if v.hp > 0 and c.u.lane == "C" and front(v) and v.core > 0:
                c.flag(S, "mode does not specify a special activation square or King activation procedure")
