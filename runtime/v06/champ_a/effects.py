"""Printed Unit effects. The registry deliberately excludes spells and structures."""

from .common import Context, HANDLERS
from .common import S, front
from . import aegeon, althyr, culzaoun, doryn, drakonia, elvenon, evgar, frostulf

COVERED = frozenset(HANDLERS)


def on(u, event, g, **k):
    handler = HANDLERS.get(getattr(u, "name", None))
    if handler is not None and getattr(u, "kind", "unit") == "unit":
        handler(Context(u, event, g, k))


def table_event(g, event, **k):
    """Resolve already-earned effects even when their recipient has no champion hook."""
    if event == "round":
        g._a_spent = [{}, {}]
        for seat in (0, 1):
            for v in g.board(seat):
                if v.status.get("a_eagle"):
                    v.core = 0
                if v.status.pop("a_counterpush", None) == g.turn and seat == g.active:
                    v.temp["atk"] = v.temp.get("atk", 0)+1
                for due, key in v.status.pop("a_theft_carry", []):
                    if due == g.turn:
                        if key == "hp":
                            g.buffhp(v, 1)
                        else:
                            v.temp[key] = v.temp.get(key, 0)+1
                v.temp["a_last_lane"] = v.lane
    elif event == "start":
        for seat in (0, 1):
            board = g.board(seat)
            for v in board:
                if not v.status.get("a_eagle") or not g.gate(seat, "The Three Eagles", S):
                    continue
                if v.temp.get("a_answered") == {v.status["a_other_lane"]}:
                    if any(x.name == "Force Collector" or doryn.cheap_defender(g, x) for x in board):
                        # The table skips a Core-0 token before its contact hook.
                        v.core = 1
                        v.temp["a_split_core"] = True
    elif event == "core":
        v = k["unit"]
        if v.temp.get("a_split_core") and k["packet"]["n"] > 0:
            g.mark(v.seat, "The Three Eagles", S, "unanswered split lane gained 1 Core")
    elif event == "enter":
        v = k["unit"]
        v.temp["a_last_lane"] = v.lane
        waiting = getattr(g, "_a_lantern", {})
        if v.faction == "Althyr" and v.kind == "unit" and (v.seat, v.lane) in waiting:
            waiting.pop((v.seat, v.lane))
            v.status["shield"] = v.status.get("shield", 0)+1
            v.status["shield_from_ally"] = "The Court of Lightwings"
            g.mark(v.seat, "The Court of Lightwings", S, "next Althyr entrant gained one shield")
    elif event == "spell":
        if k["name"] == "Tide of Aegeon":
            target = k["choice"][1]
            if target and target.temp.get("a_last_lane", target.lane) != target.lane:
                target.temp["pulled"] = True
        for seat in (0, 1):
            for v in g.board(seat):
                v.temp["a_last_lane"] = v.lane
    elif event == "before_hit":
        src, p = k.get("src"), k["packet"]
        dst = p.get("dst", k.get("dst"))
        if src and dst and k.get("basic", p.get("basic", True)) and front(src) and front(dst):
            if src.status.get("a_next_duel") and not src.ranged and not dst.ranged:
                p["n"] += src.status.pop("a_next_duel")
                g.mark(src.seat, "Master Shenzai, the Thousandfold Blade", S, "spent Cutting Lesson in Front duel")
    elif event == "after_hit":
        dst = k.get("dst")
        if (dst and dst.hp <= 0 and k["dealt"] and dst.name == "The Court of Lightwings"
                and (g.card(k.get("why", "")) or {}).get("kind") == "spell"
                and (1-dst.seat, k["why"], dst.lane) in getattr(g, "casts", ())
                and g.gate(dst.seat, dst.name, S)):
            if not hasattr(g, "_a_lantern"):
                g._a_lantern = {}
            g._a_lantern[dst.seat, dst.lane] = True
    if event in ("enter", "spell") and getattr(g, "phase", None) in ("attack", "defend", "reaction"):
        if event == "enter":
            actor = k["unit"]
            if actor.kind == "token" or actor.status.get("_generated"):
                return
            seat, name, lane = actor.seat, actor.name, actor.lane
        else:
            seat, name, lane = k["seat"], k["name"], k["choice"][0]
        cost = (g.card(name) or {}).get("Force")
        if cost is not None and str(cost).isdecimal():
            if not hasattr(g, "_a_spent"):
                g._a_spent = [{}, {}]
            row = g._a_spent[seat]
            row[lane] = row.get(lane, 0)+int(cost)
        for u in g.board(1-seat):
            if (u.name == "The Three Eagles" or u.status.get("a_eagle")) and "a_other_lane" in u.status and lane in (u.lane, u.status["a_other_lane"]):
                u.temp.setdefault("a_answered", set()).add(lane)
