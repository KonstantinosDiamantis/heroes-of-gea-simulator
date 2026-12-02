"""Shared vocabulary; no generic ability inferred from a champion's rarity or role."""

from contextvars import ContextVar

A, S = "Ability", "Synergy"
HANDLERS = {}
LANES = "LCR"
_INDIRECT = ContextVar("champ_a_indirect", default=False)


def card(name):
    def register(func):
        if name in HANDLERS:
            raise ValueError(name)
        HANDLERS[name] = func
        return func
    return register


def first(items):
    return next(iter(items), None)


def role(v, *names):
    return v is not None and not v.roles.isdisjoint(names)


def has(v, *keys):
    return v is not None and any(v.temp.get(k) or v.status.get(k) for k in keys)


def front(v):
    return v.pos == "F"


def back(v):
    return v.pos == "B"


def visible(v):
    return v.hp > 0 and not has(v, "hidden")


def small(v):
    return v.kind != "structure" and (role(v, "Swarm") or v.maxhp <= 3)


def building(v):
    return v.kind == "structure" or role(v, "Building")


def adjacent(a, b):
    if a.lane == b.lane:
        return a.pos != b.pos
    return a.pos == b.pos and abs(LANES.index(a.lane) - LANES.index(b.lane)) == 1


def can_reach(src, dst):
    return visible(dst) and (not dst.flying or src.flying or src.ranged)


def attack(v):
    return max(0, v.atk + v.temp.get("atk", 0) + v.status.get("atk", 0))


def lowest(items):
    return min(items, key=lambda x: (x.hp, x.uid), default=None)


def wounded(items):
    return max((v for v in items if 0 < v.hp < v.maxhp),
               key=lambda v: (v.maxhp - v.hp, -v.uid), default=None)


def big(v):
    return role(v, "Tank", "Wincondition")


def guardian(v):
    return role(v, "Guardian", "Protector") or has(v, "guardian", "protector") or v.name in (
        "Alderyx, Guardian of the Hearth", "Thrum Stonehand", "Guardian")


def beastroot(v):
    return role(v, "Beast", "Root") or has(v, "beast", "root_trait", "root_ally") or v.name in (
        "Elder Oakheart", "Thalanor Wildroot", "Eirik Runebinder", "Brangar Warcrimer", "Rootwatch Grove")


def machine(v):
    return role(v, "Machine") or has(v, "machine") or v.name == "AXIOM-9"


def speed(v):
    return role(v, "Speed") or has(v, "speed", "charge")


def dtype(g, v):
    return (g.card(v.name) or {}).get("Damage Type", "") if v else ""


class Context:
    def __init__(self, u, event, g, k):
        self.u, self.e, self.g, self.k = u, event, g, k
        self.i, self.j = u.seat, 1 - u.seat
        self.p = k.get("packet", {})
        self.src, self.v = k.get("src"), k.get("dst")
        if event == "before_hit":
            self.v = self.p.get("dst", self.v)
        self.choice = k.get("choice")
        if event == "targeted":
            if self.choice is None and "packet" in k:
                self.choice = self.p
            if self.choice is not None:
                self.v = self.choice.get("dst", self.v)
        self.actor = k.get("unit")
        self.self_enter = event == "enter" and self.actor is u
        self.self_core = event == "core" and self.actor is u
        self.dealt = k.get("dealt", 0)
        self.why = str(k.get("why", self.p.get("why", ""))).lower()
        self.basic = k.get("basic", self.p.get("basic", not _INDIRECT.get() and
                           self.why in ("", "basic", "attack", "overwatch", "counter")))
        self.swing = self.basic and self.src is u and self.v is not None and self.v.seat != self.i
        self.strike = event == "before_hit" and self.swing
        self.landed = event == "after_hit" and self.swing and self.dealt > 0
        self.incoming = self.v is u and self.src is not None and self.src.seat != self.i

    @property
    def allies(self):
        return [v for v in self.g.board(self.i, self.u.lane) if v is not self.u]

    @property
    def foes(self):
        return [v for v in self.g.board(self.j, self.u.lane) if visible(v)]

    @property
    def targets(self):
        legal = getattr(self.g, "can_target", can_reach)
        return [v for v in self.foes if legal(self.u, v)]

    @property
    def front_open(self):
        return not any(front(v) for v in self.g.board(self.j, self.u.lane))

    @property
    def n(self):
        return self.p.get("n", 0)

    def casts(self, seat, lane=None):
        return [n for i, n, l in getattr(self.g, "casts", ()) if i == seat and (lane is None or lane == l)]

    def can(self, field=A):
        return self.g.gate(self.i, self.u.name, field)

    def mark(self, field, detail):
        self.g.mark(self.i, self.u.name, field, detail)

    def flag(self, field, reason):
        key = "a_flag:" + field + ":" + reason
        if self.can(field) and not self.u.temp.get(key):
            self.u.temp[key] = True
            self.g.flag(self.i, self.u.name, field + ": " + reason)

    def set_n(self, n, field=A, detail="damage"):
        n = max(0, n)
        if self.e == "before_hit" and self.n <= 0 and n > 0:
            return False
        if self.can(field) and n != self.n:
            old, self.p["n"] = self.n, n
            self.mark(field, f"{detail} {old}->{n}")
            return True
        return False

    def hit(self, dst, n, field=A, why=None):
        if dst is None or dst.hp <= 0 or n <= 0 or not self.can(field):
            return 0
        guard = _INDIRECT.set(True)
        try:
            dealt = self.g.hit(self.u, dst, n, why or self.u.name)
        finally:
            _INDIRECT.reset(guard)
        if dealt:
            self.mark(field, f"{dst.name}: {dealt} damage")
        return dealt

    def heal(self, dst, n=1, field=A):
        if dst is not None and 0 < dst.hp < dst.maxhp and self.can(field):
            old = dst.hp
            self.g.heal(dst, n)
            if dst.hp > old:
                self.mark(field, f"{dst.name}: healed {dst.hp-old}")
                return True
        return False

    def buff(self, dst, key, n=1, field=A):
        if dst is not None and dst.hp > 0 and n and self.can(field):
            if key == "hp":
                self.g.buffhp(dst, n)
            else:
                dst.temp[key] = dst.temp.get(key, 0) + n
            self.mark(field, f"{dst.name}: {key} {n:+d}")
            return True
        return False

    def state(self, dst, key, value=True, field=A, persistent=False):
        if dst is not None and dst.hp > 0 and self.can(field):
            store = dst.status if persistent else dst.temp
            if store.get(key) != value:
                store[key] = value
                self.mark(field, f"{dst.name}: {key}={value}")
                return True
        return False

    def move(self, dst, lane, pos, field=A):
        if dst is None or not self.can(field):
            return False
        before = dst.lane, dst.pos
        self.g.move(dst, lane, pos)
        if before != (dst.lane, dst.pos):
            self.mark(field, f"{dst.name}: moved {before} to {lane}{pos}")
            return True
        return False

    def redirect(self, dst, field=A):
        if not self.can(field) or dst is None or dst is self.v or not visible(dst):
            return False
        if self.choice is None:
            self.flag(field, "requires mutable targeted choice before commitment")
            return False
        self.choice["dst"] = dst
        self.mark(field, f"redirected to {dst.name}")
        return True

    def token(self, name, atk, hp, core=0, pos="F", lane=None, field=A):
        if self.can(field):
            v = self.g.token(self.i, lane or self.u.lane, pos, name, atk, hp, core)
            if v is not None:
                self.mark(field, f"summoned {name}")
            return v
        return None

    def single(self):
        return self.k.get("single", self.basic and dtype(self.g, self.src) not in (
            "Splash Damage", "Pierce Damage", "Split Damage"))
