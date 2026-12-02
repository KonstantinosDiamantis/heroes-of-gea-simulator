from .common import (
    A, S, back, bait, card, change_target, damage_type, first, first_target,
    flying_counter, front, has, heavy, is_unit, partner, printed_force,
    protect, reset, role, single, small, speed, spell_seen, swarm, tank, win,
)


@card("Blimzo Skybomb")
def blimzo(c):
    if c.died:
        c.hit(first_target(v for v in c.targets if front(v)), 1)
    if c.core:
        if not any(flying_counter(v) for v in c.foes):
            c.packet(2, detail="unopposed death drop core")
        if c.k["dest"] != "K" and (speed(c.u) or any(has(v, "frozen") for v in c.foes)
                                   or any(front(v) and tank(v) for v in c.allies)):
            c.packet(1, S, "side tower push")


@card("Fizzik Boomgear")
def fizzik(c):
    if c.e == "after_hit" and c.basic and c.out:
        for v, n, b in c.p.pop("cb_lob_hits", ()):
            if c.hit(v, n + b, why="Bomb Lob Splash") > n and b:
                c.mark(S, "first splash +1 to " + v.name)
    if not c.strike or not front(c.dst) or not c.can():
        return
    victims = [v for v in c.targets if front(v) and small(v)]
    if not victims:
        return
    boosted = (not c.u.temp.get("cb_lob") and back(c.u)
               and any(front(v) and protect(v) for v in c.allies) and c.can(S))
    c.u.temp["cb_lob"] = True
    n = c.p["n"]
    if boosted and swarm(c.dst):
        c.packet(1, S, "first splash vs swarm")
    c.p["cb_lob_hits"] = [(v, n, int(boosted and swarm(v))) for v in victims if v is not c.dst]


@card("Glumbo Miremaw")
def glumbo(c):
    if c.e != "before_hit" or c.dst is None or c.dst.lane != c.u.lane or c.dst.seat != c.i:
        return
    if (getattr(c.g, "phase", "combat") == "combat" and small(c.dst)
            and c.dst is not c.u and not c.u.temp.get("cb_save")):
        if c.packet(-c.p["n"], detail="Belly Save"):
            c.u.temp["cb_save"] = True
    if (c.basic and c.src is not None and c.src.seat == c.j and single(c.g, c.src)
            and not c.u.temp.get("cb_swallow") and any(swarm(v) or bait(v) for v in c.allies)):
        if c.packet(-1, S, "Swallow Counter"):
            c.u.temp["cb_swallow"] = True


@card("Grumbo Ironbelly")
def grumbo(c):
    u = c.u
    if c.e == "after_hit" and c.inc and c.dealt and "zap" in damage_type(c.g, c.src):
        u.status.pop("cb_charge_round", None)
        u.temp["cb_zap"] = True
    if (c.e == "after_hit" and c.inc and c.dealt and "cb_charge_round" in u.status
            and small(c.src) and swarm(c.src) and c.basic):
        if (any(front(x) and tank(x) for x in c.allies) or has(u, "reset_protection")) and c.can(S):
            c.mark(S, "prevented interruption by small swarm hit")
        else:
            u.status.pop("cb_charge_round")
    if c.e != "start" or not c.can():
        return
    if reset(u):
        u.status.pop("cb_charge_round", None)
        return
    v = first_target(v for v in c.targets if front(v) or v.kind == "structure")
    if v is None:
        return
    if u.status.get("cb_charge_round") != c.g.turn - 1:
        u.status["cb_charge_round"] = c.g.turn
        c.mark(A, "began charge round")
        return
    u.status.pop("cb_charge_round", None)
    c.hit(v, 4, why="Overcharge Shot Burst")


@card("Klink and Krank")
def klink(c):
    if c.enter and c.i != c.g.active:
        v = first_target(v for v in c.foes if single(c.g, v) and v.core + v.temp.get("core", 0) > 0)
        c.buff(v, "core", -1)
    if c.e == "targeted" and c.inc and any(partner(v) for v in c.allies):
        c.flag(S, "second bait layer has no printed mechanical timing change")


@card("Nib and Nob")
def nib(c):
    if c.e == "start" and not c.u.temp.get("cb_fired"):
        v = first_target(v for v in c.targets if back(v) or v.kind == "structure")
        if v and c.can():
            c.u.temp["cb_fired"] = True
            c.hit(v, 2, why="Scrap Heavy Spell")
    if c.e == "spell" and c.k["seat"] == c.j and any(swarm(v) or bait(v) for v in c.allies):
        if any(v in c.k["choice"][1:] for v in c.allies if swarm(v)):
            c.flag(S, "no printed spell-output reduction to cancel unless one is applied")


@card("Pogo Crookedwing")
def pogo(c):
    if c.e == "targeted" and c.out and (back(c.u) or c.u.flying) and front(c.dst) and small(c.dst) and not c.dst.flying:
        change_target(c, first_target(v for v in c.targets if v.flying or back(v)))
    if c.strike and any(swarm(v) or v.name in ("Pipwick Geargrin", "The Guard of Seven") for v in c.allies):
        if any(seat == c.j and lane != c.u.lane for seat, _, lane in getattr(c.g, "casts", ())):
            c.packet(1, S, "spell answered elsewhere")


@card("Raz Grinsword")
def raz(c):
    if not c.died:
        return
    for v in c.allies:
        if is_unit(v) and c.can():
            before_combat = getattr(c.g, "phase", None) in ("attack", "defend", "reaction", "resources")
            v.status["cb_last_rage"] = c.g.turn + (0 if before_combat else 1)
            c.mark(A, "next combat rage queued for " + v.name)
    prior = [x for x in c.g.deaths if x is not c.u and x.seat == c.i and x.lane == c.u.lane]
    if not prior:
        v = first(x for x in c.allies if win(x) and (x.flying or tank(x)))
        c.buff(v, "core", field=S)


@card("Skit Lizardrider")
def skit(c):
    if (c.e == "before_hit" and c.basic and c.src and c.src.seat == c.j and c.dst and c.dst.seat == c.i
            and c.dst.lane == c.u.lane and single(c.g, c.src) and not c.u.temp.get("cb_trip")):
        can_intercept = c.dst is c.u or (front(c.u) and back(c.dst) and
                                         (not hasattr(c.g, "reach") or c.g.reach(c.src, c.u)))
        if can_intercept and c.can() and c.p.get("n", 0) > 0:
            c.u.temp["cb_trip"] = True
            if c.dst is not c.u:
                c.p["dst"] = c.u
                c.mark(A, "absorbed single hit intended for " + c.dst.name)
            if c.src.core+c.src.temp.get("core", 0) > 0:
                c.buff(c.src, "core", -1)
            if any(win(v) for v in c.allies):
                c.flag(S, "no printed duration or size for the additional timing gap")


@card("Zik Quickdart")
def zik(c):
    if c.e == "targeted" and c.out and back(c.u) and front(c.dst) and not c.dst.flying:
        change_target(c, first_target(v for v in c.targets if v.flying or back(v)))
    if c.core and any(bait(v) or v.name == "Princess Elowen Brightcrown" for v in c.allies):
        if spell_seen(c, c.j, roles=("Light Spell",)):
            c.packet(1, S, "light spell spent")


@card("Drogath Ironjaw")
def drogath(c):
    u = c.u
    if c.e == "start" and u.status.pop("cb_rend_next", False):
        c.buff(u, "atk")
    if c.strike and (tank(c.dst) or has(c.dst, "shield")):
        if c.packet(1, detail="Ironjaw Rend"):
            u.temp["cb_rend"] = (c.dst.uid, bool(has(c.dst, "shield")))
    if c.e == "after_hit" and c.out and u.temp.get("cb_rend", (None,))[0] == c.dst.uid:
        _, shield = u.temp.pop("cb_rend")
        if c.dst.hp <= 0:
            u.status["cb_rend_next"] = True
        if shield and not has(c.dst, "shield") and c.can(S):
            u.temp["cb_breakthrough"] = True
    if c.e == "targeted" and u.temp.get("cb_breakthrough") and c.src and c.dst:
        if c.src.seat == c.i and c.src.faction == "HagZur" and role(c.src, "Fighter") and bait(c.dst):
            old = c.k.get("choice", {}).get("dst", c.dst)
            legal = [v for v in c.g.board(c.j, c.src.lane) if v is not c.dst and not has(v, "hidden")
                     and (not v.flying or flying_counter(c.src))]
            change_target(c, first_target(legal), S)
            if c.k.get("choice", {}).get("dst", old) is not old:
                del u.temp["cb_breakthrough"]


@card("Goruk Tuskboar")
def goruk(c):
    if not c.enter or not c.can():
        return
    allies = [v for v in c.allies if is_unit(v)]
    v = first_target(allies)
    if any(x.ranged or (swarm(x) and printed_force(c, x) <= 3) for x in allies) and c.can(S):
        open_unit = first(x for x in allies if front(x) and x.core > 0 and not c.foes
                          and c.i == c.g.active and not has(x, "no_core"))
        if open_unit is not None and open_unit is not v:
            v = open_unit
            c.mark(S, "routed rune to open core window: " + v.name)
    if v:
        c.buff(v, "atk" if v.atk > 0 else "hp")


@card("Kragas Fourfist")
def kragas(c):
    if c.e == "end" and 0 < c.u.hp <= 2 and c.can():
        c.u.status["cb_fury"] = True
        c.mark(A, "survived at low health; next combat booked")
    if c.e == "start" and c.u.status.pop("cb_fury", False):
        c.buff(c.u, "atk")
    if c.strike and (speed(c.u) or any(printed_force(c, v) <= 2 for v in c.allies)):
        c.flag(S, "forcing a response is a pilot decision, not an additional stat")


@card("Mogndun War-Elephant")
def mogndun(c):
    no_basic_target = c.e == "start" and not any(
        (c.g.reach(c.u, v) if hasattr(c.g, "reach") else not v.flying) for v in c.targets)
    if (c.landed or no_basic_target) and c.u.hp >= 4 and not c.u.temp.get("cb_speargobs"):
        v = first_target(v for v in c.targets if v.flying or back(v))
        if v and c.can():
            c.u.temp["cb_speargobs"] = True
            c.hit(v, 1, why="Carried Speargobs ranged chip")
    if c.e == "start" and front(c.u):
        v = first(x for x in c.allies if back(x) and x.ranged and heavy(c, x))
        if c.buff(v, "atk", field=S) and any(swarm(x) for x in c.foes):
            c.flag(S, "spear-wall protection from cheap swarm has no printed hit amount")


@card("Nazgul")
def nazgul(c):
    if c.enter and c.can():
        for v in sorted((v for v in c.targets if is_unit(v)), key=lambda x: (back(x), x.uid))[:2]:
            c.hit(v, 1, why="Dual Spawn Zap")
            if v.hp > 0:
                v.temp["cb_zap"] = True
                v.temp["ramp_reset"] = True
                v.status.pop("cb_charge_round", None)
                v.status.pop("cb_ramp", None)
                if "ramp" in damage_type(c.g, v) and not v.temp.get("cb_ramp_handled"):
                    c.flag(A, "non-champ_b ramp must honor ramp_reset for this round")
    if c.e == "start" and any(has(v, "cb_zap") and ("ramp" in damage_type(c.g, v)
                               or v.name == "Grumbo Ironbelly") for v in c.foes):
        v = first(v for v in c.allies if role(v, "Tankkiller") or v.kind == "structure")
        c.status(v, "first_strike", S)


@card("The Five Irontusks")
def irontusks(c):
    if c.e == "after_hit" and c.inc and c.dealt and "splash" in damage_type(c.g, c.src):
        c.u.temp["cb_splashed"] = True
    if c.strike and not has(c.u, "cb_splashed", "splashed"):
        c.packet(1, detail="unsplashed Knife and Spear Pack")
    if c.e == "core" and c.actor and c.actor.seat == c.i and bait(c.actor) and c.actor is not c.u:
        if not c.u.temp.get("cb_net") and c.actor.lane == c.u.lane and any(
                v.name in ("Klink and Krank", "Princess Elowen Brightcrown", "Zik Quickdart") for v in c.allies):
            hands = getattr(c.g, "hand", None)
            missing = hands is not None and not any("Light Spell" in c.g.card(n).get("Role","").split(" / ")
                                                   for n in hands[c.j])
            if missing and not spell_seen(c, c.j, roles=("Light Spell",)) and c.packet(1, S, "unanswered bait net"):
                c.u.temp["cb_net"] = True
