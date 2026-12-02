from .common import (
    A, S, back, card, change_target, damage_type, first, first_target,
    flying_counter, front, has, is_unit, partner, protect, role, single,
    small, spell_seen, swarm, tank, wounded,
)


@card("Borik Rootdelver")
def borik(c):
    if c.enter and c.can():
        v = first_target(v for v in c.targets if back(v))
        if v:
            c.u.temp["cb_burrow_back"] = v.uid
            c.hit(v, 1, why="Burrow Deploy Normal")
        elif not c.foes:
            c.u.temp["cb_burrow_pressure"] = True
    if c.core:
        if c.u.temp.pop("cb_burrow_pressure", False):
            c.packet(1, detail="Burrow Deploy pressure chip")
        if spell_seen(c, c.i, damage=("Poison",), names=("Tide of Aegeon", "Rootsnare Grove"), lane=c.u.lane):
            if any(back(v) and v.uid == c.u.temp.get("cb_burrow_back") for v in c.foes):
                c.packet(1, S, "poison/control and Backline remains")


@card("Brangar Warcrimer")
def brangar(c):
    if c.strike and sum(is_unit(v) for v in c.foes) > 1+sum(is_unit(v) for v in c.allies):
        if c.packet(2, detail="outnumbered Warcrime Roar"):
            c.p["cb_roar"] = c.u.uid
    if c.e == "after_hit" and c.out and c.p.get("cb_roar") == c.u.uid:
        if c.dealt and not c.u.temp.get("cb_first_wound") and c.can(S):
            c.u.temp["cb_first_wound"] = True
            if any(role(v, "Root", "Troll") or has(v, "root_ally") or v.name in (
                    "Elder Oakheart", "Thalanor Wildroot", "Eirik Runebinder", "Brangar Warcrimer") for v in c.allies):
                c.status(c.dst, "root", S)
        c.hit(c.u, 1, why="Warcrime Roar recoil")


@card("King Grondar")
def grondar(c):
    if c.e == "after_hit" and c.inc and c.basic and c.dealt and not c.src.ranged:
        c.hit(c.src, 1, why="Reactive Zap Field")
    if c.e == "before_hit" and c.basic and c.src and c.src.seat == c.j and c.src.lane == c.u.lane and swarm(c.src):
        if any(back(v) and role(v, "Healer", "Support") for v in c.allies):
            c.packet(-1, S, "swarm output before hit")


@card("Nhalgor, the Frostbound Wyrm")
def nhalgor(c):
    if c.e == "after_hit" and c.dst is c.u and c.dealt:
        why = c.k.get("why", "")
        if (c.basic and "magic" in damage_type(c.g, c.src)) or "magic" in why.lower() or "magic" in damage_type_for_spell(c, why):
            c.u.status["cb_skip_growth"] = True
    if c.e == "round":
        if c.u.status.pop("cb_skip_growth", False):
            return
        if c.can():
            c.u.atk += 1
            c.u.hp += 1
            c.u.maxhp += 1
            c.mark(A, "permanent +1 Attack and +1 Health")
            if any(v.faction in ("Trollenheim", "Frostulf") and
                   (role(v, "Control") or any(w in c.g.card(v.name).get("Ability","").lower()
                                               for w in ("root", "stun", "freeze", "reset"))) for v in c.allies):
                c.buff(first_target(v for v in c.targets if v.atk > 0), "atk", -1, S)


def damage_type_for_spell(c, why):
    data = c.g.card(why)
    return data.get("Damage Type", "").lower() if data and data.get("kind") == "spell" else ""


@card("The Moss Ambushers")
def moss(c):
    if c.enter:
        c.status(c.u, "hidden", persistent=True)
    if ((c.e == "targeted" and c.inc) or (c.e in ("start", "core", "end") and not any(front(v) for v in c.foes))
            or (c.e == "spell" and c.u in c.k["choice"][1:])):
        if not c.u.status.get("cb_revealed") and c.can():
            c.u.status["cb_revealed"] = True
            c.u.status.pop("hidden", None)
            c.mark(A, "ambush revealed")
            if has(c.u, "eye_mark"):
                return
            v = c.src if c.inc else first_target(c.targets)
            if v:
                c.hit(v, 1, why="Hidden Ambush surprise")
            elif c.core:
                c.packet(1, detail="surprise on open tower")
            else:
                c.u.temp["cb_ambush_open"] = True
            c.flag(A, "reveal names Klink and Krank but does not print summon or replace instructions")
    if c.core and c.u.temp.pop("cb_ambush_open", False):
        c.packet(1, detail="surprise on open tower")
    if c.core and any(partner(v) for v in c.allies) and any(
            seat == c.j and lane != c.u.lane for seat, _, lane in getattr(c.g, "casts", ())):
        c.packet(1, S, "spell answered other lane")


@card("Thrum Stonehand")
def thrum(c):
    if c.enter and c.can():
        # Printed 3 ATK/3 HP over exactly three bodies; conserve both totals.
        if c.u.hp < 3 or c.u.atk < 3:
            c.flag(A, "aggregate stats too low to assign three living bodies")
            return
        c.g.move(c.u, c.u.lane, "F")
        c.u.hp -= 2
        c.u.maxhp -= 2
        c.u.atk -= 2
        c.u.roles.add("Protector")
        c.flag(A, "body-allocation ruling: 3 Attack/3 Health divided 1 per body; Core stays on Front")
        for _ in range(2):
            t = c.token("Thrum shooter", 1, 1, pos="B")
            if t:
                t.ranged = True
                t.status["cb_thrum"] = c.u.uid
    if c.e == "end" and front(c.u) and c.i != c.g.active and c.can(S):
        for v in c.allies:
            if v.status.get("cb_thrum") == c.u.uid:
                v.status["cb_counterpush"] = c.g.turn+1
                c.mark(S, "surviving Front: next counterpush for shooter")


@card("Yrsa Ironbolt")
def yrsa(c):
    if c.e == "start" and c.can():
        c.status(c.u, "cb_cloak")
    if c.e == "before_hit" and c.inc and back(c.src) and c.u.temp.get("cb_cloak") and not c.u.temp.get("cb_veil_used"):
        if c.packet(-c.p["n"], detail="first Backline damage"):
            c.u.temp["cb_veil_used"] = True
    if c.strike and c.u.temp.get("cb_cloak") and c.dst.lane == c.u.lane:
        c.packet(1, detail="Cloak Volley")
    if c.e == "targeted" and c.out and not c.u.temp.get("attacked") and back(c.u):
        if any(front(v) and protect(v) for v in c.allies):
            change_target(c, first_target(v for v in c.targets if v.flying or back(v)), S)


def tide(v):
    return has(v, "tide", "tide_mark") or role(v, "Tide") or v.name in (
        "Auleris", "Nymaras Tidecaller", "Saelira Reefstalker")


@card("Auleris")
def auleris(c):
    if c.e != "start" or not c.can():
        return
    allies = [v for v in c.g.board(c.i) if v is not c.u and is_unit(v) and wounded(v)]
    allies.sort(key=lambda x: (x.hp-x.maxhp, x.uid))
    v = first(allies)
    if not v:
        return
    extended = has(v, "shield", "tide", "tide_mark")
    healed = []
    if c.heal(v, 2):
        healed.append(v)
    if healed and extended:
        other = first(x for x in allies if x is not v)
        if c.heal(other, 1):
            healed.append(other)
    for patient in healed:
        if not tide(patient) or not c.can(S):
            continue
        enemy = first_target(v for v in c.g.board(c.j, patient.lane) if front(v) and not has(v, "hidden"))
        if not enemy:
            continue
        for key in ("poison", "unhealable"):
            if patient.status.get(key):
                patient.status[key] -= 1
                enemy.status[key] = enemy.status.get(key, 0) + 1
                c.mark(S, f"{key} from {patient.name} to {enemy.name}")
                return


@card("Azura Blueflame")
def azura(c):
    if c.died and not c.u.status.get("cb_reborn") and c.can():
        t = c.token("Ash Egg", 0, 2)
        if t:
            t.status["cb_azura"] = c.u
            if any(tank(v) or role(v, "Healer") or "heal" in c.g.card(v.name).get("Ability","").lower()
                   for v in c.allies) or any(has(v, "frozen") for v in c.foes):
                if c.can(S):
                    t.maxhp += 1
                    t.hp += 1
                    c.mark(S, "egg gained +1 Health")


def egg(c):
    if c.e == "end" and c.u.hp > 0:
        dead = c.u.status["cb_azura"]
        if c.g.gate(c.i, dead.name, A):
            revived = c.g.resurrect(dead, 2)
            if revived:
                revived.status["cb_reborn"] = True
                c.g.mark(c.i, dead.name, A, "egg survived End Phase; returned with 2 Health")
            else:
                c.g.flag(c.i, dead.name, "Ability: source not available for resurrection in discard")
            # Hatching is not a combat death; the token must not pay death triggers.
            if hasattr(c.g, "units") and c.u in c.g.units:
                c.g.units.remove(c.u)


@card("Eytukan")
def eytukan(c):
    if c.e == "start" and c.can():
        v = first_target(v for v in c.targets if v.kind == "structure")
        if v:
            if c.hit(v, 2, why="Demolition Toss building") and v.hp <= 0:
                if any(partner(x) or role(x, "Pressure") for x in c.allies):
                    c.buff(c.u, "core", field=S)
        else:
            for v in c.targets:
                if front(v):
                    c.hit(v, 1, why="Demolition Toss Splash")


@card("Kaelis Sharkrider")
def kaelis(c):
    if c.e == "targeted" and c.out and any(has(v, "tide", "tide_mark") for v in c.foes+c.allies):
        change_target(c, first_target(v for v in c.targets if back(v) and wounded(v)
                                      and (not v.flying or flying_counter(c.u))), S)
    if c.strike and wounded(c.dst) and c.packet(c.p["n"], detail="Blood in the Water doubled hit"):
        c.p["cb_blood"] = True
    if c.landed and c.p.get("cb_blood") and c.dst.hp <= 0:
        c.heal(c.u, 1)
        v = min((v for v in c.g.board(c.j) if wounded(v) and not has(v, "hidden")),
                key=lambda x: (abs("LCR".index(c.u.lane)-"LCR".index(x.lane)), x.uid), default=None)
        if v and c.g.move(c.u, v.lane, c.u.pos):
            c.mark(A, "moved to nearest wounded enemy lane")


@card("Karkals")
def karkals(c):
    if c.strike and back(c.u) and (c.dst.flying or tank(c.dst)) and not any(
            v is not c.dst and "splash" in damage_type(c.g, v) for v in c.foes):
        c.packet(1, detail="Spear Chip")
    if c.e == "before_hit" and c.basic and c.src in c.allies and c.src.name in (
            "Mogndun War-Elephant", "Klink and Krank", "The Five Irontusks"):
        if not any(i == c.j and lane == c.u.lane for i,_,lane in getattr(c.g, "casts", ())):
            c.packet(1, S, "unanswered supported push")


@card("Nymaras Tidecaller")
def nymaras(c):
    if c.e == "start" and c.can():
        v = first_target(v for v in c.targets if is_unit(v) and not v.status.get("cb_tide_charges"))
        if v:
            v.status["cb_tide_charges"] = 3
            v.status["cb_tide_source"] = (c.i, c.u.name, c.u.uid)
            c.status(v, "tide_mark", persistent=True)


@card("Saelira Reefstalker")
def saelira(c):
    if c.e == "start" and back(c.u) and c.can():
        victims = sorted((v for v in c.targets if small(v)), key=lambda x: (back(x), x.uid))[:3]
        used = False
        for v in victims:
            boost = not used and has(v, "root", "pulled", "tide", "tide_mark") and c.can(S)
            dealt = c.hit(v, 1+int(boost), why="Bullet Rain")
            if boost:
                used = True
                if dealt > 1:
                    c.mark(S, "+1 on first marked target")


@card("The Coral Trinity")
def coral(c):
    if c.strike and (c.dst.flying or back(c.dst)) and not has(c.u, "splashed", "cb_zap", "ramp_reset"):
        if not spell_seen(c, c.j, lane=c.u.lane, damage=("Splash", "Zap")):
            c.packet(1, detail="unanswered Night Peck")
    if c.e == "targeted" and c.inc and any(v.lane != c.u.lane and (
            role(v, "Distraction(Bait)") or v.name in ("Hollow body", "Skit Lizardrider")) for v in c.g.board(c.i)):
        c.flag(S, "baiting a Spell in another lane does not mandate a cast or bonus")
