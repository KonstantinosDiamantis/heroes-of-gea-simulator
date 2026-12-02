from .common import (
    A, S, back, bait, card, change_target, damage_type, first, first_target,
    flying_counter, front, has, is_unit, protect, role, single, small, speed,
    spell_seen, swarm, tank, win, wounded,
)


def undead(v):
    return role(v, "Undead") or has(v, "undead")


def hollow(v):
    return v.name in ("Hollow", "Hollow body", "The Hollow Legion", "Morostra, the Hollow Reaper")


def air_partner(v):
    return v.name == "Blimzo Skybomb" or (v.flying and win(v))


@card("Ashmaw")
def ashmaw(c):
    if c.died:
        c.symbolic("Ashmaw Spawn", 1, "Flying Swarm has no printed HP/Attack/core",
                   flying=True, role="Swarm")
    if c.e == "after_hit" and c.inc and c.dealt and flying_counter(c.src) and front(c.u):
        v = first(x for x in c.allies if back(x) and air_partner(x))
        if not c.u.temp.get("cb_drew_fire") and c.buff(v, "core", field=S):
            c.u.temp["cb_drew_fire"] = True


@card("Azan and Izkan")
def azan(c):
    if c.e == "after_hit" and c.basic and c.out and front(c.dst) and c.can():
        for v in c.targets:
            if v is not c.dst and front(v):
                c.hit(v, c.p["n"], why="Twin Bone Breath front Splash")
        extra = first_target(v for v in c.targets if small(v) and v is not c.dst)
        c.hit(extra, 1, why="Twin Bone Breath second small body")
    if c.e == "death" and c.src is c.u and swarm(c.actor) and flying_counter(c.actor):
        c.buff(first(v for v in c.allies if air_partner(v) or v.name == "Ashmaw"), "hp", field=S)


@card("Azrak Worldrender")
def azrak(c):
    if c.strike and wounded(c.dst) and c.packet(2, detail="Worldrender Claim"):
        c.p["cb_claim"] = c.u.uid
    if c.e == "after_hit" and c.out and c.p.get("cb_claim") == c.u.uid and c.dst.hp <= 0:
        c.dst.status["cb_claim_killer"] = c.u.uid
    if c.e == "death" and c.src is c.u and c.actor.status.pop("cb_claim_killer", None) == c.u.uid:
        total = sum(c.hit(v, 1, why="Worldrender deathshock") for v in list(c.g.board(c.j, c.actor.lane)))
        if total and any(undead(v) for v in c.allies):
            eligible = (v for v in c.g.board(c.i) if v.faction == "Necroth" and wounded(v))
            c.heal(max(eligible, key=lambda x: (x.maxhp-x.hp, -x.uid), default=None), 1, S)
        elif total and any(v.faction == "Necroth" for v in c.allies):
            c.flag(S, "Necroth alone is not a printed Undead classification")


@card("beholder")
def eye(c):
    if c.e == "start" and c.can():
        v = first_target(v for v in c.g.board(c.j) if not has(v, "hidden"))
        if v:
            c.status(v, "eye_mark")
            v.temp["heal_cap"] = min(v.temp.get("heal_cap", v.maxhp), max(0, v.maxhp-1))
            if any(has(x, "curse", "curse_marker") for x in c.allies) and c.can(S):
                v.temp["cb_gaze"] = (c.i, c.u.name)


@card("Lord Vaedric Bloodveil")
def vaedric(c):
    if c.e == "death" and not c.died and c.actor.seat == c.i and c.actor.lane == c.u.lane and c.can(S):
        c.u.temp["cb_tithe"] = True
    if c.strike and c.dst.kind == "unit" and c.can():
        if c.u.temp.get("cb_tithe") and c.packet(1, S, "Crimson Tithe instead of heal"):
            del c.u.temp["cb_tithe"]
        else:
            c.heal(c.u, 1)
        c.p["cb_drain"] = c.u.uid
    if c.landed and c.dst.hp <= 0 and c.p.get("cb_drain") == c.u.uid:
        c.buff(c.u, "atk")


@card("Morostra, the Hollow Reaper")
def morostra(c):
    if c.e == "death" and c.actor.lane == c.u.lane and c.actor.seat == c.i and hollow(c.actor):
        v = first_target(v for v in c.targets if front(v))
        n = c.hit(v, 1, why="Hollow Harvest Poison")
        if n and v.hp > 0:
            v.status["poison"] = v.status.get("poison", 0) + n
            v.status["cb_unhealable_loss"] = v.status.get("cb_unhealable_loss", 0) + n
            v.temp["heal_cap"] = min(v.temp.get("heal_cap", v.maxhp),
                                     max(0, v.maxhp-v.status["cb_unhealable_loss"]))
        supporter = first(v for v in c.allies if undead(v) and back(v))
        if not supporter and any(v.faction == "Necroth" and back(v) for v in c.allies):
            c.flag(S, "Necroth Back ally lacks a printed Undead tag")
        if supporter and front(c.u):
            if wounded(supporter):
                c.buff(supporter, "atk", field=S)
            else:
                c.status(supporter, "shield", S, value=1)
    if c.e == "after_hit" and c.dst is c.u and c.dealt and c.u.hp > 0:
        c.flag(A, "no individual Hollow body health/death sequence printed within aggregate unit")


@card("Noxvir, the Living Dread")
def noxvir(c):
    if c.e == "before_hit" and c.basic and c.out and front(c.dst):
        extra = [v for v in c.targets if v is not c.dst and front(v) and
                 (c.g.reach(c.u, v) if hasattr(c.g, "reach") else (not v.flying or flying_counter(c.u)))]
        if extra:
            c.p["cb_ghost_splash"] = (tuple(extra), max(0, c.u.atk+c.u.temp.get("atk", 0)+c.u.status.get("atk", 0)))
            c.flag(A, "R24 hand ruling: unspecified Splash footprint is other legal Front cards in this lane, same committed hit")
    if c.e == "after_hit" and c.basic and c.out and "cb_ghost_splash" in c.p:
        others, n = c.p.pop("cb_ghost_splash")
        for v in others:
            c.hit(v, n, why="Noxvir same-Front Splash (R24)")
    if c.enter and not any(front(v) for v in c.foes):
        c.status(c.u, "hidden", persistent=True)
    if (c.e in ("start", "enter") and c.u.status.get("hidden") and any(front(v) for v in c.foes)):
        del c.u.status["hidden"]
        c.mark(A, "revealed in Front combat")
    if c.e == "targeted" and c.dst and c.src and c.src.seat == c.j and c.dst in c.allies:
        if role(c.dst, "Bridge Pressure") and not c.u.temp.get("cb_silent") and c.buff(c.u, "core", field=S):
            c.u.temp["cb_silent"] = True
        elif role(c.dst, "Pressure") and not role(c.dst, "Bridge Pressure"):
            c.flag(S, "Pressure is not by itself a printed Bridge Pressure classification")


@card("Ossivar, King of Ashen Bones")
def ossivar(c):
    if c.e not in ("enter", "death") or (c.e == "enter" and not c.enter) or c.died or not c.can():
        return
    souls = [v for v in c.g.deaths if v.seat == c.i and small(v)]
    while c.u.temp.get("cb_souls", 0) < min(2, len(souls)):
        c.u.temp["cb_souls"] = c.u.temp.get("cb_souls", 0) + 1
        t = c.token("Skit Lizardrider", 3, 3, 1)
        if t:
            t.faction = "Gobmire"
            t.roles.update(("Swarm", "Distraction(Bait)"))
            t.status["cb_printed_summon"] = True
    if c.u.temp.get("cb_souls") == 2 and not c.u.temp.get("cb_king_granted") and c.can(S):
        # A deck criterion; inspecting just current allies would miss a valid Legion still in hand.
        decks = getattr(c.g, "lists", None)
        if decks and any("Swarm" in c.g.card(n).get("Role", "") or "Distraction(Bait)" in c.g.card(n).get("Role", "")
                         for n in decks[c.i]):
            c.u.temp["cb_king_granted"] = True
            queues = getattr(c.g, "_cb_legion", {})
            queues[c.i] = (c.u.lane, c.u.name)
            c.g._cb_legion = queues


@card("Ser Morkan the Headless")
def morkan(c):
    if c.died:
        v = first_target(v for v in c.targets if front(v))
        c.status(v, "stun")
        b = first_target(v for v in c.targets if back(v))
        c.hit(b, 1)
        if v and any(x.faction == "Necroth" and swarm(x) for x in c.allies):
            c.status(first_target(x for x in c.targets if x is not v), "stun", S)


@card("The Hollow Legion")
def legion(c):
    if c.e == "after_hit" and c.inc and c.dealt and any(w in damage_type(c.g, c.src) for w in ("splash", "zap")):
        c.u.temp["cb_scattered"] = True
    if c.e == "before_hit" and c.inc and c.basic and single(c.g, c.src) and role(c.src, "Tankkiller", "Charger"):
        if not has(c.u, "cb_scattered", "cb_zap", "splashed", "ramp_reset") and not spell_seen(
                c, c.j, lane=c.u.lane, damage=("Zap", "Splash")):
            c.packet(-2, detail="Bone Flood")
    if c.core:
        q = getattr(c.g, "_cb_legion", {})
        if c.i in q and q[c.i][0] == c.u.lane and c.g.gate(c.i, q[c.i][1], S):
            _, name = q.pop(c.i)
            c.p["n"] += 1
            c.g.mark(c.i, name, S, "next Hollow Legion push")
    if c.e == "targeted" and c.inc and (any(v.name in ("Klink and Krank", "The Coral Trinity") for v in c.allies)
                                        or spell_seen(c, c.i, names=("Gravecall",))):
        c.flag(S, "Light Spell pressure is a player choice; no compulsory cast printed")


@card("Vorgka, Mother of Curses")
def vorgka(c):
    if c.e == "end":
        if c.token("Hollow body", 0, 1):
            c.flag(A, "Bonewake Crypt prints 1 HP for Hollow body; no attack/core printed")
    if c.e == "before_hit" and c.dst is c.u and c.basic and single(c.g, c.src) and any(tank(v) and front(v) for v in c.allies):
        v = first(v for v in c.allies if v.name == "Skit Lizardrider")
        if v and c.can(S):
            c.p["dst"] = v
            c.mark(S, "Skit absorbed incoming hit")
            c.flag(S, "no printed Splash target or timing for +1 Splash value")


@card("Cethrax Darkmantis")
def cethrax(c):
    if c.e == "before_hit" and c.dst is c.u and not c.u.status.get("cb_charge_shield"):
        if c.packet(-2, detail="first damage shield"):
            c.u.status["cb_charge_shield"] = True
    if c.strike and swarm(c.dst) and c.can():
        c.packet(1, detail="anti-swarm splash")
    if c.e == "after_hit" and c.basic and c.out and swarm(c.dst) and c.can():
        for v in c.targets:
            if v is not c.dst and v.pos == c.dst.pos and swarm(v):
                c.hit(v, 1, why="Shield Charge Splash")
    if c.e == "targeted" and c.src in c.allies and role(c.src, "Charger", "Tankkiller") and single(c.g, c.src) and swarm(c.dst):
        change_target(c, first_target(v for v in c.targets if not small(v) and
                                      (not v.flying or flying_counter(c.src))), S)


@card("Cyxana Duskeye")
def cyxana(c):
    if c.landed and back(c.u) and front(c.dst) and c.can():
        anchored = any(has(v, "root", "pulled") for v in c.foes)
        if c.dst.hp > 0:
            c.status(c.dst, "root")
            if role(c.dst, "Pressure", "Charger") or speed(c.dst):
                c.status(c.dst, "no_core")
                c.dst.temp["ramp_reset"] = True
        if anchored:
            c.hit(first_target(v for v in c.targets if back(v)), 1, S)


@card("Darth Gelumin")
def darth(c):
    if c.died and c.can():
        for _ in range(2):
            c.token("Gelumin split body", 0, 1, pos="F")
        c.flag(A, "split bodies have printed 1 HP, but no attack/core")
        queue = getattr(c.g, "_cb_force_due", [])
        queue.append((c.g.turn + 1, c.j, c.i, c.u.name))
        c.g._cb_force_due = queue
        if any(v.name == "Velmora Gravewhisper" or role(v, "Healer") for v in c.allies):
            for v in c.allies:
                if back(v):
                    c.buff(v, "atk", field=S)


@card("Nyxaca Nightclaw")
def nyxaca(c):
    if len([v for v in c.foes if is_unit(v)]) == 1:
        if c.strike and is_unit(c.dst):
            c.packet(1, detail="Dash duel")
        if c.e == "before_hit" and c.dst is c.u and c.p.get("n") == 1 and not c.u.temp.get("cb_dodge"):
            if c.packet(-1, detail="first small damage"):
                c.u.temp["cb_dodge"] = True
    if c.e == "death" and c.src is c.u and not c.u.temp.get("cb_chain") and c.can(S):
        if any(speed(v) for v in c.allies) or any(has(v, "pulled") for v in [c.actor]+c.foes):
            v = first_target(v for v in c.targets if not v.flying or flying_counter(c.u))
            if v:
                c.u.temp["cb_chain"] = True
                c.hit(v, max(0, c.u.atk+c.u.temp.get("atk", 0)), S)


@card("Ser Vael Noctis")
def vael(c):
    if c.strike and front(c.u) and front(c.dst) and len(c.foes) == 1 and not c.allies:
        if c.packet(1, detail="clean Front duel") and not c.u.temp.get("cb_debuff"):
            if c.u.temp.get("atk") == -1:
                c.packet(1, detail="ignored first -1 Attack debuff in duel")
                c.u.temp["cb_debuff"] = True
            elif any(has(c.u, q) for q in ("slow", "root", "curse")):
                c.flag(A, "small debuff is undefined; do not remove a hard control")
    if c.e == "start" and c.i != c.g.active and front(c.u):
        if any(back(v) for v in c.allies) or any(front(v) and abs("LCR".index(c.u.lane)-"LCR".index(v.lane)) <= 1
                                                  for v in c.g.board(c.i) if v is not c.u):
            c.buff(c.u, "hp", field=S)


@card("The Three Umbra")
def umbra(c):
    if c.strike and not flying_counter(c.dst) and not any(flying_counter(v) for v in c.foes):
        c.packet(1, detail="ground-only defender")
    if c.e == "death" and c.src is c.u and small(c.actor):
        c.buff(first(v for v in c.allies if tank(v) and front(v)), "hp", field=S)


@card("Vargan Moonrender")
def vargan(c):
    if c.e == "start" and any(is_unit(v) and v.hp <= 2 for v in c.foes) and c.can():
        c.status(c.u, "ignore_front")
        c.u.temp["speed"] = True
        c.u.temp["cb_hunt"] = True
    if c.strike and c.u.temp.pop("cb_hunt", False):
        c.packet(1, detail="first Blood Hunt hit")
    if c.e == "targeted" and c.out and any(has(v, "poison", "splashed", "curse") for v in c.foes):
        change_target(c, first_target(v for v in c.targets if back(v) and wounded(v)
                                      and (not v.flying or flying_counter(c.u))), S)


@card("Velmora Gravewhisper")
def velmora(c):
    if c.e == "end":
        c.symbolic("Bat", 1, "Bat has no printed HP/Attack/core; symbolic body does not block or attack")
    if c.e == "start" and any(tank(v) and front(v) for v in c.allies):
        if any(v.name in ("The Coral Trinity", "Bat") for v in c.allies):
            c.flag(S, "text specifies summoned The Coral Trinity, not the Bat produced by Bat Call")


@card("Vesper Kane, the Death-Dealt")
def vesper(c):
    if c.e == "start" and c.can():
        v = first_target(v for v in c.targets if is_unit(v) and not has(v, "stun"))
        if v:
            c.status(v, "stun")
            if any(has(x, "curse", "spell_mark", "curse_marker") for x in c.foes):
                c.status(first_target(x for x in c.targets if x is not v and small(x)), "stun", S)
