"""Shared vocabulary for the second half of the printed cardbook."""

A, S = "Ability", "Synergy"
HANDLERS = {}


def card(name):
    def register(fn):
        if name in HANDLERS:
            raise ValueError(name)
        HANDLERS[name] = fn
        return fn
    return register


def first(items):
    return next(iter(items), None)


def role(u, *names):
    return bool(set(getattr(u, "roles", ())).intersection(names))


def has(u, *keys):
    return u is not None and any(u.temp.get(k) or u.status.get(k) for k in keys)


def is_unit(u):
    return u is not None and u.kind in ("unit", "token")


def small(u):
    return is_unit(u) and (role(u, "Swarm", "Small") or has(u, "small") or
                           (u.kind == "token" and u.maxhp == 1))


def wounded(u):
    return 0 < u.hp < u.maxhp


def front(u):
    return u.pos == "F"


def tank(u):
    return role(u, "Tank")


def protect(u):
    return role(u, "Tank", "Protector", "Guardian")


def back(u):
    return u.pos == "B"


def swarm(u):
    return role(u, "Swarm")


def bait(u):
    return role(u, "Distraction(Bait)")


def win(u):
    return role(u, "Wincondition")


def add(v, key, n=1):
    v.temp[key] = v.temp.get(key, 0) + n


def damage_type(g, u):
    if u is None:
        return ""
    try:
        data = g.card(u.name)
    except (KeyError, LookupError):
        return ""
    if hasattr(data, "get"):
        return str(data.get("Damage Type", data.get("damage_type", ""))).lower()
    return str(getattr(data, "damage_type", "")).lower()


def single(g, u):
    if not is_unit(u):
        return False
    dt = damage_type(g, u)
    return bool(dt) and not any(w in dt for w in ("splash", "split", "pierce"))


def first_target(units):
    return first(sorted(units, key=lambda x: (back(x), x.uid)))


def spell_seen(c, owner, *, names=(), roles=(), damage=(), lane=None, elsewhere=False):
    for seat, name, place in getattr(c.g, "casts", ()):
        if seat != owner or (lane is not None and (place != lane) != elsewhere):
            continue
        data = c.g.card(name)
        if (name in names or set(data.get("Role", "").split(" / ")).intersection(roles)
                or any(d.lower() in data.get("Damage Type", "").lower() for d in damage)):
            return True
    return False


def printed_force(c, v):
    return int(c.g.card(v.name).get("Force", 99))


def heavy(c, v):
    return printed_force(c, v) >= 5


def reset(v):
    return has(v, "zap", "reset", "cb_zap", "ramp_reset")


def speed(v):
    return has(v, "speed", "speed_buff")


def flying_counter(v):
    return v.ranged or v.flying


def partner(v):
    return v.name in ("Borik Rootdelver", "Torvik Deepdelver", "Klink and Krank")


def change_target(c, v, field=A):
    if not v or v is c.dst or not c.can(field):
        return
    if hasattr(c.g, "reach") and not c.g.reach(c.src, v):
        return
    if c.k.get("choice") is not None:
        c.k["choice"]["dst"] = v
        c.mark(field, "selected " + v.name)
    else:
        c.flag(field, "requires a mutable legal basic target before attack commitment")


class Ctx:
    def __init__(self, u, event, g, k):
        self.u, self.e, self.g, self.k = u, event, g, k
        self.i, self.j = u.seat, 1 - u.seat
        self.src, self.dst, self.actor = k.get("src"), k.get("dst"), k.get("unit")
        self.p = k.get("packet", {})
        if event == "before_hit":
            self.dst = self.p.get("dst", self.dst)
        if event == "targeted":
            self.dst = k.get("choice", {}).get("dst", self.dst)
        self.dealt = k.get("dealt", 0)
        self.basic = k.get("basic", self.p.get("basic", not getattr(g, "_cb_indirect", 0)))
        self.out = self.src is u and self.dst is not None and self.dst.seat != self.i
        self.inc = self.dst is u and self.src is not None and self.src.seat != self.i
        self.enter = event == "enter" and self.actor is u
        self.died = event == "death" and self.actor is u
        self.core = event == "core" and self.actor is u
        self.strike = event == "before_hit" and self.out and self.basic and self.p.get("n", 0) > 0
        self.landed = event == "after_hit" and self.out and self.basic and self.dealt > 0

    @property
    def allies(self):
        return [v for v in self.g.board(self.i, self.u.lane) if v is not self.u and v.hp > 0]

    @property
    def foes(self):
        return [v for v in self.g.board(self.j, self.u.lane) if v.hp > 0]

    @property
    def targets(self):
        return [v for v in self.foes if not has(v, "hidden")]

    def can(self, field=A):
        return self.g.gate(self.i, self.u.name, field)

    def mark(self, field, detail):
        self.g.mark(self.i, self.u.name, field, detail)

    def flag(self, field, why):
        key = ("cb_unresolved", field, why)
        if not self.u.temp.get(key) and self.can(field):
            self.u.temp[key] = True
            self.g.flag(self.i, self.u.name, field + ": " + why)

    def packet(self, delta, field=A, detail="damage"):
        old = self.p.get("n", 0)
        if old <= 0 or not self.can(field):
            return False
        new = max(0, old + delta)
        if old == new:
            return False
        self.p["n"] = new
        self.mark(field, f"{detail} {old}->{new}")
        return True

    def hit(self, v, n, field=A, why=None):
        if v is None or v.hp <= 0 or n <= 0 or not self.can(field):
            return 0
        g = self.g
        depth = getattr(g, "_cb_indirect", 0)
        g._cb_indirect = depth + 1
        try:
            dealt = g.hit(self.u, v, n, why or self.u.name + " " + field)
        finally:
            g._cb_indirect = depth
        if dealt:
            self.mark(field, f"{v.name}: {dealt} damage")
        return dealt

    def buff(self, v, key, n=1, field=A):
        if v is None or v.hp <= 0 or not self.can(field):
            return False
        if key == "hp":
            self.g.buffhp(v, n)
        else:
            add(v, key, n)
        self.mark(field, f"{v.name}: {key} {n:+d}")
        return True

    def heal(self, v, n, field=A):
        if v is None or not wounded(v) or not self.can(field):
            return False
        hp = v.hp
        self.g.heal(v, n)
        if v.hp > hp:
            self.mark(field, f"{v.name}: healed {v.hp - hp}")
            return True
        return False

    def token(self, name, atk, hp, core=0, pos=None, field=A):
        if not self.can(field):
            return None
        t = self.g.token(self.i, self.u.lane, pos or self.u.pos, name, atk, hp, core)
        if t is not None:
            self.mark(field, "created " + name)
        return t

    def symbolic(self, name, count, reason, **printed):
        if not self.can():
            return
        ledger = getattr(self.g, "champ_b_symbolic", None)
        if ledger is None:
            ledger = self.g.champ_b_symbolic = []
        ledger.append(dict(turn=self.g.turn, seat=self.i, lane=self.u.lane, source=self.u.name,
                           uid=self.u.uid, name=name, count=count, **printed))
        self.mark(A, f"created {count} {name}: unresolved combat profile")
        self.flag(A, reason)

    def status(self, v, key, field=A, persistent=False, value=True):
        if v is None or v.hp <= 0 or not self.can(field):
            return False
        d = v.status if persistent else v.temp
        if d.get(key) == value:
            return False
        d[key] = value
        self.mark(field, v.name + ": " + key)
        return True
