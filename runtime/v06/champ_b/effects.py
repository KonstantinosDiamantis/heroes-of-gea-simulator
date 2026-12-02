"""v06 engine entry point. Import as champ_b.effects or a package equivalent."""

from . import gob_hag, nec_noct, sol_stone, troll_vael
from .common import Ctx, HANDLERS
from .common import A, S, damage_type, first, has, wounded

COVERED = frozenset(HANDLERS)


def on(u, event, g, **k):
    if event not in ("death", "after_hit") and getattr(u, "hp", 0) <= 0:
        return
    fn = HANDLERS.get(u.name)
    if fn and (u.kind == "unit" or u.status.get("cb_printed_summon")):
        fn(Ctx(u, event, g, k))
    elif u.name == "Ash Egg" and u.status.get("cb_azura"):
        troll_vael.egg(Ctx(u, event, g, k))


def table_event(g, event, **k):
    """Once per event, including an empty board. Effects already paid by a source."""
    if event == "round":
        future = []
        for due, recipient, seat, name in getattr(g, "_cb_force_due", ()):
            if due > g.turn:
                future.append((due, recipient, seat, name))
            elif due == g.turn and g.force[recipient] < 10:
                g.force[recipient] += 1
                g.mark(seat, name, A, "opponent collected +1 Force after next round resources")
        g._cb_force_due = future
    elif event == "start":
        for seat in (0,1):
            for v in g.board(seat):
                if v.status.pop("cb_last_rage", None) == g.turn:
                    v.temp["atk"] = v.temp.get("atk", 0) + 1
                    v.temp.update(speed=True, ignore_front=True)
                if v.status.pop("cb_counterpush", None) == g.turn and seat == g.active:
                    v.temp["atk"] = v.temp.get("atk", 0) + 1
    elif event == "core":
        actor, p = k["unit"], k["packet"]
        if p["n"] > 0:
            for guard in g.board(1-actor.seat, actor.lane):
                who = guard.temp.get("cb_sun_guard")
                if who and has(guard, "shield"):
                    del guard.temp["cb_sun_guard"]
                    p["n"] -= 1
                    g.mark(*who, S, "Edict shield prevented 1 tower damage")
                    break
    elif event == "before_hit":
        p = k["packet"]
        src, dst = k.get("src"), p.get("dst", k["dst"])
        if dst is None or p["n"] <= 0:
            return
        if src and k.get("basic", p.get("basic", True)) and src.status.get("cb_march_shot"):
            seat, name = src.status.pop("cb_march_shot")
            p["n"] += 1
            g.mark(seat, name, S, "support spent surviving giant bonus on a hit")
        bound = dst.temp.get("cb_bound")
        if bound and src and src.seat == bound[0] and sol_stone.sun(src):
            p["n"] += 1
            g.mark(bound[0], bound[1], A, "bound target took +1 from Sun ally")
        spell = g.card(k.get("why", "")) if not k.get("basic", p.get("basic", True)) else None
        gaze = dst.temp.get("cb_gaze")
        if gaze and spell and spell.get("kind") == "spell":
            del dst.temp["cb_gaze"]
            p["n"] += 1
            g.mark(*gaze, S, "first spell against Eye Mark")
        if dst.status.get("cb_tide_charges", 0) and p["n"] == 1:
            p["cb_poison_hit"] = dst.uid
    elif event == "after_hit":
        dst = k["dst"]
        if k["dealt"] <= 0:
            return
        why = k.get("why", "")
        dtype = damage_type(g, k.get("src")) if k.get("basic", False) else (
            g.card(why).get("Damage Type", "") + " " + why).lower()
        if "splash" in dtype:
            dst.temp["splashed"] = True
        if "zap" in dtype:
            dst.temp["cb_zap"] = True
            dst.status.pop("cb_charge_round", None)
            dst.status.pop("cb_ramp", None)
        if k["packet"].get("cb_poison_hit") == dst.uid and dst.status.get("cb_tide_charges", 0):
            seat, name, caster = dst.status["cb_tide_source"]
            dst.status["cb_tide_charges"] -= 1
            dst.status["poison"] = dst.status.get("poison", 0) + k["dealt"]
            dst.status["cb_unhealable_loss"] = dst.status.get("cb_unhealable_loss", 0) + k["dealt"]
            dst.temp["heal_cap"] = min(dst.temp.get("heal_cap", dst.maxhp),
                                       max(0, dst.maxhp-dst.status["cb_unhealable_loss"]))
            g.mark(seat, name, A, "small hit converted to poison/unhealable")
            if not dst.status["cb_tide_charges"]:
                dst.status.pop("tide_mark", None)
                if g.gate(seat, name, S):
                    v = first(sorted((x for x in g.board(seat) if x.uid != caster and x.faction == "Vaelora"),
                                     key=lambda x: (not wounded(x), x.hp, x.uid)))
                    if v:
                        g.heal(v, 1)
                        v.temp["atk"] = v.temp.get("atk", 0)+1
                        g.mark(seat, name, S, "third poison hit: heal and +1 Attack for " + v.name)
    if event in ("round", "enter", "spell", "start", "end"):
        for seat in (0, 1):
            for v in g.board(seat):
                if v.temp.get("eye_mark"):
                    v.status.pop("hidden", None)
                    v.temp.pop("hidden", None)
                if v.status.get("cb_unhealable_loss"):
                    v.temp["heal_cap"] = min(v.temp.get("heal_cap", v.maxhp),
                                             max(0, v.maxhp-v.status["cb_unhealable_loss"]))
