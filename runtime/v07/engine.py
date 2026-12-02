"""v07 adjudications over the v06 tabletop engine. No writes to upstream files."""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v06'))
import table as base
from faction import fx
from champ_a import effects as a
from champ_b import effects as b

BOOK = HERE / 'Cards V7 Playtest.md'
RULEBOOK = HERE / 'Rulebook V7 Playtest.md'
CAT, STATS, LANES, LANDS = base.CAT, base.STATS, base.LANES, base.LANDS
COURT = 'The Court of Lightwings'
PACK = 'The Frostfang Pack'
PIP = 'Pipwick Geargrin'
HILDER = 'Hilder Ironshot'
HOG = 'Moria Hogs'
TOTEM = 'Bloodtusk War Totem'
REWRITTEN = frozenset((COURT, PACK, PIP, HILDER, HOG, TOTEM))

if BOOK.exists():
    for row in base.records(BOOK):
        if row['name'] in REWRITTEN:
            CAT[row['name']] = row


def former_a(u, event, g, **k):
    if u.name not in (COURT, PACK, PIP):
        a.on(u, event, g, **k)


def former_b(u, event, g, **k):
    if u.name not in (HILDER, HOG):
        b.on(u, event, g, **k)


class Faction:
    def __getattr__(self, attr):
        return getattr(fx, attr)

    def apply_struct(self, g, u, event, **k):
        if u.name != TOTEM:
            return fx.apply_struct(g, u, event, **k)


FACTION = Faction()


def body(u):
    return u.kind in ('unit', 'token')


def ordinary_damage(g, src, why):
    if why in ('basic', 'tactical basic'):
        return g.card(src.name).get('Damage Type', '') if src else ''
    return g.card(why).get('Damage Type', why)


def hook(u, event, g, k):
    s, v = k.get('src'), k.get('dst')
    p = k.get('packet', {})
    if event == 'before_hit':
        v = p.get('dst', v)
    basic = k.get('basic', False)
    dealt = k.get('dealt', 0)
    hostile = s is not None and s.seat != u.seat
    name, i = u.name, u.seat
    if name == COURT:
        if event == 'before_hit' and basic and p['n'] > 0 and s is not u and s.seat == i and s.lane == u.lane:
            if u.status.get('v7_choir', 0):
                p['n'] += 1
                u.status['v7_choir'] -= 1
                g.mark(i, name, 'Ability', 'Surviving Lightwing gave +1 to first ally attack')
        elif event == 'after_hit' and v is u and dealt and u.hp > 0:
            losses = min(dealt, max(0, 3-u.status.get('v7_lightwings_lost', 0)-1))
            if losses:
                u.status['v7_lightwings_lost'] = u.status.get('v7_lightwings_lost', 0)+losses
                u.status['v7_choir'] = u.status.get('v7_choir', 0)+losses
    elif name == PACK:
        if event == 'after_hit' and v is u and dealt > 0 and u.hp > 0:
            damage = ordinary_damage(g, s, k.get('why', ''))
            single = k.get('why') != 'tower shot' and not any(x in damage for x in ('Splash', 'Split', 'Pierce'))
            consumed = u.status.get('v7_pack_wall', 0)
            if single and consumed < 2:
                u.status['v7_pack_wall'] = consumed+1
                g.mark(i, name, 'Ability', 'Wall: lost Health but retained Attack')
            elif u.atk + u.status.get('atk', 0) > 0:
                u.status['atk'] = u.status.get('atk', 0)-1
                g.mark(i, name, 'Ability', 'A surviving Pack lost 1 Attack after a hit')
        elif event == 'enter' and k['unit'] is u and g.gate(i, name, 'Synergy'):
            target = next((x for x in g.board(1-i, u.lane) if body(x) and x.roles & {'Tank','Wincondition'}), None)
            if target:
                u.temp['atk'] = u.temp.get('atk', 0)+1
                if target.core + target.temp.get('core', 0) + target.status.get('core', 0) > 0:
                    target.temp['core'] = target.temp.get('core', 0)-1
                g.mark(i, name, 'Synergy', f'Anti-Tank Surround vs {target.uid}')
    elif name == PIP:
        if event == 'spell' and k['seat'] != i and k['choice'][0] != u.lane and g.gate(i, name, 'Synergy'):
            if any(x is not u and (x.kind == 'structure' or 'Building' in x.roles or x.name in ('The Guard of Seven','Pogo Crookedwing')) for x in g.board(i, u.lane)):
                u.temp['v7_grid'] = True
        elif event == 'before_hit' and v is u and p['n'] > 0 and u.temp.get('v7_grid') and (hostile or g.card(k.get('why', '')).get('kind') == 'spell'):
            del u.temp['v7_grid']
            p['n'] -= 1
            g.mark(i, name, 'Synergy', 'Grid prevented 1 incoming damage')
        if event == 'before_hit' and basic and s is u and v is not None and p['n'] > 0 and g.gate(i, name):
            p['n'] = max(0, p['n'] + 1-u.atk)
            p['v7_zaps'] = True
        elif event == 'after_hit' and basic and s is u and p.get('v7_zaps'):
            others = [x for x in g.board(1-i, u.lane) if x is not v and g.can_target(u, x) and g.reach(u, x)]
            secondary = min(others, key=lambda x:(x.pos != 'F', x.uid), default=None)
            affected = [v] if dealt else []
            g.mark(i, name, 'Ability', 'Triple Stun Zap started (1 damage per packet)')
            for idx, order in enumerate(((secondary, v), (v, secondary)), 2):
                x = next((x for x in order if x is not None and x.hp > 0 and x in g.units), None)
                if x is not None and g.hit(u, x, 1, f'Triple Stun Zap packet {idx}') and x not in affected:
                    affected.append(x)
            for x in affected:
                count = 0
                for d in (x.temp, x.status):
                    for key in ('charge_bonus', 'ramp_bonus', 'a_beam_step'):
                        if d.get(key, 0) > 0:
                            d[key] -= 1
                            count += 1
                if (ramp := x.status.get('cb_ramp')) and ramp[2] > 0:
                    x.status['cb_ramp'] = (*ramp[:2], ramp[2]-1)
                    count += 1
                if x.status.pop('cb_charge_round', None) is not None:
                    count += 1
                if count:
                    g.mark(i, name, 'Ability', f'Weakened Ramp/Charge on target {x.uid}')
    elif name == HILDER:
        if event == 'before_hit' and basic and s is u and v is not None and p['n'] > 0 and g.gate(i, name):
            prev, count = u.status.get('v7_ironshot', (None, 0))
            if prev != v.uid and count:
                cover = any(x is not u and x.pos == 'F' and (x.roles & {'Guardian','Tank'} or x.name == 'Alderyx, Guardian of the Hearth') for x in g.board(i,u.lane))
                if cover and 0 < v.hp < v.maxhp and g.gate(i, name, 'Synergy'):
                    g.mark(i, name, 'Synergy', 'Rail Cover kept stacks on wounded target switch')
                else:
                    count = 0
            p['n'] += count
            p['v7_ironshot'] = count+1
            p['v7_ironshot_stamp'] = u.status.get('v7_ironshot_resets',0)
        elif event == 'after_hit':
            if basic and s is u and 'v7_ironshot' in p and p['v7_ironshot_stamp'] == u.status.get('v7_ironshot_resets',0):
                u.status['v7_ironshot'] = (v.uid, p['v7_ironshot'])
                g.mark(i, name, 'Ability', f"Shot earned next stack {p['v7_ironshot']}")
            if v is u and hostile and not s.ranged and body(s) and basic and dealt > 0:
                u.status['v7_ironshot_resets'] = u.status.get('v7_ironshot_resets',0)+1
                if u.status.pop('v7_ironshot', None):
                    g.mark(i, name, 'Interaction', 'Melee damage reset Ironshot')
    elif name == TOTEM and event in ('death','v7_swarm_loss') and g.gate(i, name):
        v = k['unit']
        if not body(v) or v.seat != i or v.lane != u.lane or 'Swarm' not in v.roles or v is u:
            return
        count = u.temp.get('v7_drum_count', 0)
        if count >= 2:
            return
        allies = g.board(i, u.lane)
        fighter = next((x for x in allies if x is not v and x.faction == 'HagZur' and 'Fighter' in x.roles), None)
        alternative = None
        if g.gate(i, name, 'Synergy') and any(x.pos == 'F' and ('Tank' in x.roles or fx._tag(x,'Warband')) for x in allies):
            eligible = [x for x in allies if x is not v and x.faction == 'HagZur' and 'Tankkiller' in x.roles and x.status.get('v7_drum',0) < 2]
            if eligible:
                alternative = fx._pick(g, name, 'optional Raid Banner', eligible+[None])
        target = alternative or fighter
        if target and target.status.get('v7_drum', 0) < 2:
            target.status['v7_drum'] = target.status.get('v7_drum', 0)+1
            u.temp['v7_drum_count'] = count+1
            g.mark(i, name, 'Ability', f'Stored +1 Attack on {target.uid} until next attack')
            if alternative:
                g.mark(i, name, 'Synergy', f'Raid Banner routed Drum to Tankkiller {alternative.uid}')


class Table(base.Table):
    def __init__(self, *args, **kwargs):
        self._hog_parts = {}
        self._hog_option = None
        super().__init__(*args, **kwargs)
        self.handlers = (former_a, former_b)
        self.fx = FACTION
        self.global_hooks = (a.table_event, self._b_hook)

    def _b_hook(self, g, event, **k):
        if event == 'after_hit' and (k['packet'].get('v7_zaps') or k.get('why','').startswith('Triple Stun Zap packet ')):
            # Do not let the generic Zap hook fully reset these special packets.
            k.update(basic=False, why='Triple Stun')
        b.table_event(g, event, **k)

    def play(self,i,n,lane='L',pos='F',choice=None):
        if n == HOG and choice is not None:
            assert isinstance(choice, tuple) and len(choice) == 2 and choice[0] == 'split'
            assert pos == 'F' and lane in 'LR' and choice[1] in 'LR' and choice[1] != lane
            self._hog_option = choice[1]
        try:
            return super().play(i,n,lane,pos,choice)
        finally:
            self._hog_option = None

    def deploy(self, i, name, lane, pos):
        if name != HOG or self._hog_option is None:
            return super().deploy(i, name, lane, pos)
        assert i not in self._hog_parts
        self._hog_parts[i] = []
        for l,h,c in ((lane,2,1),(self._hog_option,1,0)):
            self.seq += 1
            u = base.Unit(self.seq,name,i,l,'F',h,h,0,c,'unit',{'Wincondition','Pressure'},{'Tech','Order'},'Stonebarrow',False,False,
                          {'_entered':self.turn,'_generated':True,'v7_hog':True})
            self._hog_parts[i].append(u)
            self.units.append(u)
            self.note('placement',uid=u.uid,card=name,seat=i,lane=l,pos='F',split=True,hp=h,core=c)
            self.dispatch('enter',unit=u)
        self.mark(i,name,'Ability','Four-Hog Split: deployed 2 HP / Core 1 and 1 HP / Core 0')
        return self._hog_parts[i][0]

    def resurrect(self,u,hp=None):
        if u.status.get('v7_hog'):
            return None
        return super().resurrect(u,hp)

    def _close_hogs(self):
        for i,parts in tuple(self._hog_parts.items()):
            if len(parts) == 2 and not any(x in self.units for x in parts):
                del self._hog_parts[i]
                self.bin[i].append(HOG)
                self.note('split_discard',seat=i,card=HOG)

    def kill(self,u,src=None,why='effect'):
        super().kill(u,src,why)
        if u.status.get('v7_hog'):
            self._close_hogs()

    def contacts(self):
        super().contacts()
        if self._hog_parts:
            self._close_hogs()

    def valid(self):
        # Add each physical split card to its discard only for the zone invariant.
        seats = tuple(self._hog_parts)
        for i in seats:
            self.bin[i].append(HOG)
        try:
            super().valid()
        finally:
            for i in seats:
                self.bin[i].pop()

    def dispatch(self, event, **k):
        p = k.get('packet')
        s = k.get('src')
        v = k.get('dst')
        if event == 'after_hit' and v is not None and v.name == COURT and v.hp > 0 and k['dealt']:
            prev = v.status.get('v7_lightwings_lost', 0)
        else:
            prev = None
        if event == 'before_hit' and k.get('basic') and p['n'] > 0 and s.status.get('v7_drum'):
            p['n'] += s.status['v7_drum']
            p['v7_drum_spent'] = s.status['v7_drum']
        super().dispatch(event, **k)
        if event in ('before_hit','after_hit','enter','death','spell','v7_swarm_loss'):
            dead = k.get('unit') if event == 'death' else None
            subjects = [u for u in self.units if u.name in REWRITTEN and (u.hp>0 or u is v or u is s)]
            # The entire final Court body emits only one normal death, not a second closure event.
            for u in subjects:
                if u is dead or u not in self.units:
                    continue
                hook(u,event,self,k)
        if prev is not None:
            for _ in range(v.status.get('v7_lightwings_lost',0)-prev):
                self.dispatch('v7_swarm_loss',unit=v)
        if event == 'after_hit' and p.get('v7_drum_spent') and s.status.get('v7_drum'):
            n = s.status.pop('v7_drum')
            self.mark(s.seat,TOTEM,'Ability',f'Spent +{n} on next attack by {s.uid}')
        if event == 'start' and self._hog_parts:
            for i,parts in self._hog_parts.items():
                defended = {u.lane for u in parts if self.blocked(u,u.lane) or any(seat == 1-i and lane == u.lane for seat,_,lane in self.casts)}
                for u in parts:
                    if u not in self.units:
                        continue
                    swarm = any(x is not u and (x.name == 'The Guard of Seven' or 'Swarm' in x.roles) for x in self.board(i,u.lane))
                    u.temp['v7_hog_support'] = u.core == 0 and swarm and self.gate(i,HOG,'Synergy')
                    u.temp['v7_hog_open'] = len(defended)==1 and u.lane not in defended
                    if not (u.core or u.temp['v7_hog_open'] or u.temp['v7_hog_support']):
                        u.temp['no_core'] = True
        if event == 'core' and k['unit'].status.get('v7_hog'):
            u = k['unit']; n = k['packet']
            if u.temp.get('v7_hog_open'):
                n['n'] += 1
                self.mark(u.seat,HOG,'Ability','Unanswered half gained +1 Core Damage')
            if u.temp.get('v7_hog_support'):
                n['n'] += 1
                self.mark(u.seat,HOG,'Synergy','Guard/Swarm escort gave the second half +1 Core Damage')
