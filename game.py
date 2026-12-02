"""Authoritative two-seat match adapter for the pinned Heroes of Gea v07 engine."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import re
import secrets
import sys
from threading import RLock

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'runtime/v07'))
import engine as v07
from roster.rosters import KITS, ROTATIONS
from champ_b.common import Ctx, first_target, partner, role, S

CARDS = v07.CAT
LANDS = v07.LANDS
LANES = ('L','C','R')
PLAYABLE = {n for n,c in CARDS.items() if c['kind'] != 'tower'}
KINGS = tuple(KITS)
PUBLIC_EVENTS = frozenset(('play','placement','hit','trigger','land','start','death','summon','return','heal',
                           'core','live_exit','split_discard','move','ruling','temporary_hp','retire_wall','combat_order'))


class Rejected(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class NeedChoice(Exception):
    def __init__(self, seat, card, clause, options):
        self.public = dict(seat=seat, card=card, clause=clause, options=options)


def visible_option(x):
    if x is None:
        return 'Παράλειψη'
    if isinstance(x, (tuple,list)):
        return ' · '.join(map(visible_option,x))
    if hasattr(x,'uid'):
        return f'{x.name} ({x.lane}/{x.pos}, #{x.uid})'
    return {'F':'Front','B':'Back','L':'Αριστερά','C':'Κέντρο','R':'Δεξιά'}.get(str(x),str(x))


class InteractiveFaction(v07.Faction):
    def __deepcopy__(self, memo):
        return self

    def with_owner(self, game, seat, fn, *args, **kwargs):
        old,game.choice_owner = game.choice_owner,seat
        try:
            return fn(*args,**kwargs)
        finally:
            game.choice_owner=old

    def apply_struct(self,g,u,event,**k):
        return self.with_owner(g,u.seat,super().apply_struct,g,u,event,**k)

    def cast(self,g,i,n,choice):
        return self.with_owner(g,i,v07.fx.cast,g,i,n,choice)

    def attack_target(self,g,u,target):
        return self.with_owner(g,u.seat,v07.fx.attack_target,g,u,target)


def browser_champ_b(u, event, g, **k):
    # Verified v08 conformance cases, limited to the exact affected rules.
    if u.name=='Eytukan' and event=='start':
        c=Ctx(u,event,g,k)
        if c.can():
            v=first_target(x for x in c.targets if x.kind=='structure' or x.status.get('a_cart'))
            if v:
                if c.hit(v,2,why='Demolition Toss building') and v.hp<=0 and any(partner(x) or role(x,'Pressure') for x in c.allies):
                    c.buff(u,'core',field=S)
            else:
                for x in c.targets:
                    if x.pos=='F':c.hit(x,1,why='Demolition Toss Splash')
        return
    freeze=(event=='before_hit' and k.get('basic') and k.get('src') is u and
            u.name=='Torvik Deepdelver' and u.temp.get('fx_whiteout_bonus'))
    old=k['packet']['n'] if freeze else None
    v07.former_b(u,event,g,**k)
    if freeze and k['packet']['n']>old:
        k['packet']['n']=old
        u.temp.pop('fx_whiteout_bonus',None)
        g.note('trigger',seat=1-u.seat,card='Whiteout Roar',field='Ability',detail='Torvik: removed next Ramp Damage bonus')


class Table(v07.Table):
    def __init__(self, decks, kings, seed, first):
        self.choice_owner=None
        self.answers=[]
        self.prompt_index=0
        self.combat_order=LANES
        super().__init__(decks,kings,seed,first,True)
        self.fx=InteractiveFaction()
        self.handlers=(v07.former_a,browser_champ_b)

    def fx_pick(self, name, clause, options):
        if clause.startswith('judge:'):
            return None if None in options else options[0]
        if len(options)==1:
            return options[0]
        seat=self.choice_owner
        if seat is None and name==v07.TOTEM:
            seat=next((x.seat for x in options if hasattr(x,'seat')),self.active)
        if seat is None:
            seat=self.active
        idx=self.prompt_index
        self.prompt_index+=1
        if idx==len(self.answers):
            raise NeedChoice(seat,name,clause,[visible_option(x) for x in options])
        return options[self.answers[idx]]

    def move(self,u,lane,pos):
        # Back Advance also goes through this check for stationary transformed cards.
        if u.status.get('no_move'):
            return False
        return super().move(u,lane,pos)

    def start_with_lands(self, choice):
        assert self.win is None and not self.fallen
        self.turn+=1
        self.active=(self.first+self.turn-1)%2
        self.combat_order=LANES
        self.phase='resources'
        self.round_count=0;self.deaths=[];self.casts=[]
        for i in (0,1):
            if self.turn>1:
                self.force[i]=min(10,self.force[i]+2)
                add,remove=choice[i]
                if remove:self.lands[i][remove]-=1
                if add:self.lands[i][add]+=1
                if add:self.note('land',seat=i,add=add,remove=remove)
            for u in self.board(i):
                u.temp.clear()
                if i==self.active and u.kind!='structure' and not any(u.status.get(k) for k in ('wound','poison','burn','marked','scar','frozen')):
                    u.hp=u.maxhp
        self.note('start',active=self.active,force=self.force[:],lands=[dict(x) for x in self.lands])
        self.dispatch('round')

    def attacks(self):
        # v07 attack timing, with the attacker's explicit lane order.
        self.phase='combat';self.dispatch('start')
        for lane in self.combat_order:
            for rank in ('F','B'):
                for quick in (True,False):
                    pending=[]
                    for i in (self.active,1-self.active):
                        for u in self.board(i,lane):
                            if u.pos!=rank or bool(self.has(u,'first_strike'))!=quick:continue
                            if any(self.has(u,k) for k in ('no_basic','spent_attack','stun')) or u.atk<=0:continue
                            if u.name=='Veil Obelisk' and u.status.get('fx_claim'):continue
                            v=self.fx.attack_target(self,u,self.target(u))
                            if v and v.temp.get('_wall_reserved'):v=self.target(u)
                            if v is None:continue
                            ch={'dst':v}
                            self.dispatch('targeted',src=u,dst=v,choice=ch)
                            v=ch['dst']
                            if not v or v.hp<=0 or u.hp<=0 or self.has(u,'spent_attack') or self.has(u,'stun'):continue
                            n=max(0,u.atk+u.temp.get('atk',0)+u.status.get('atk',0))
                            if self.has(u,'frozen'):n=min(n,u.atk)
                            packet={'n':n,'basic':True,'dst':v}
                            self.dispatch('before_hit',src=u,dst=v,packet=packet,basic=True)
                            v=packet.get('dst',v)
                            if not v or v.hp<=0 or u.hp<=0:continue
                            pending.append((u,v,packet))
                            if v.status.get('fx_wall') and u.pos=='F':v.temp['_wall_reserved']=True
                            u.temp.update(spent_attack=True,attacked=True)
                            u.temp.pop('hidden',None);u.status.pop('hidden',None)
                    done=[]
                    for u,v,packet in pending:
                        if v in self.units:
                            done.append((u,v,packet,self._damage(u,v,packet['n'],'basic')))
                    for u,v,packet,n in done:
                        self.dispatch('after_hit',src=u,dst=v,packet=packet,dealt=n,basic=True)
                        if v.temp.get('_wall_reserved') and v in self.units and v.hp>0:
                            self.units.remove(v);self.note('retire_wall',uid=v.uid)
                    for u,v,_,_ in done:
                        if v in self.units and v.hp<=0:self.kill(v,u,'basic')
                    for u in self.units[:]:
                        if u.hp<=0:self.kill(u,None,'trigger')


def format_catalog():
    import json
    art_path=ROOT/'public/assets/art.json'
    art=json.loads(art_path.read_text(encoding='utf-8')) if art_path.exists() else {}
    cards={}
    for name,c in CARDS.items():
        a,h,k=v07.STATS.get(name,(1,15,0))
        faction=c.get('Φατρία',name)
        design=art.get(name,art.get(faction,{}))
        key=design.get('template')
        frame=f'assets/frame-{key}.webp' if key and (ROOT/f'public/assets/frame-{key}.webp').exists() else None
        cards[name]=dict(name=name,kind=c['kind'],faction=faction,force=int(c.get('Force',0)),attack=a,health=h,core=k,
                         rarity=c.get('Rarity') if c['kind']!='tower' else None,role=c.get('Role',''),type=c.get('Type',''),
                         land=c.get('Land','').split(' / ') if c.get('Land') else [],starting=c.get('Starting Land'),
                         damage=c.get('Damage Type'),ability=c.get('Ability',c.get('Faction Ability','')),
                         synergy=c.get('Synergy',''),interaction=c.get('Interaction',''),frame=frame,
                         image=art.get(name,{}).get('image'))
    presets={t:dict(core=list(KITS[t]),rotation=list(ROTATIONS['R-'+t][1])) for t in KINGS}
    return dict(cards=cards,kings=KINGS,lands=LANDS,presets=presets,version='v07 playtest',
                counts=dict(champions=135,spells=16,structures=16,kings=16))


def is_int(x):
    return type(x) is int


def clean_name(x):
    if not isinstance(x,str):
        return ''
    return ''.join(ch for ch in x if ch.isprintable()).strip()[:26]


class Room:
    def __init__(self,code,name):
        self.code=code
        self.guard=RLock()
        self.keys=[secrets.token_urlsafe(27),None]
        self.names=[clean_name(name) or 'Παίκτης 1','Παίκτης 2']
        self.decks=[None,None]
        self.game=None
        self.stage='lobby'
        self.priority=None
        self.passes=0
        self.rev=0
        self.land_queue={}
        self.pending=None
        self.conceded=None
        self.rematch=set()

    def join(self,name):
        with self.guard:
            if self.keys[1] is not None:
                raise Rejected('Το τραπέζι έχει ήδη δύο παίκτες.',409)
            self.keys[1]=secrets.token_urlsafe(27)
            self.names[1]=clean_name(name) or 'Παίκτης 2'
            self.rev+=1
            return self.credentials(1)

    def credentials(self,i):
        return dict(room=self.code,token=self.keys[i],seat=i)

    def seat(self,token):
        if isinstance(token,str):
            for i,k in enumerate(self.keys):
                if k is not None and secrets.compare_digest(k,token):
                    return i
        raise Rejected('Η θέση δεν είναι διαθέσιμη σε αυτό το παράθυρο.',401)

    def ready(self,i,p):
        names,king=p.get('deck'),p.get('king')
        if (king not in KINGS or not isinstance(names,list) or len(names)!=10
                or any(not isinstance(n,str) or n not in PLAYABLE for n in names) or len(set(names))!=10):
            raise Rejected('Διάλεξε έναν King και 10 διαφορετικές κάρτες.')
        self.decks[i]=(king,tuple(names))
        if all(self.decks):
            self.game=Table([x[1] for x in self.decks],[x[0] for x in self.decks],secrets.randbits(64),secrets.randbelow(2))
            self.game.start_with_lands({})
            self.game.phase='attack'
            self.stage='attack'
            self.priority=self.game.active

    def legal(self,seat):
        g=self.game
        if self.pending or self.stage not in ('attack','defend','reaction') or seat!=self.priority:
            return {}
        legal={}
        for n in g.hand[seat]:
            c=CARDS[n]
            if not g.affordable(seat,n):
                continue
            if c['kind']=='spell':
                if self.stage!='attack' and 'spell/interrupt' not in c['Interaction']:
                    continue
                options=[dict(lane=l,target=t.uid if t else None,ally=a.uid if a else None,
                              targetName=t.name if t else None,allyName=a.name if a else None)
                         for l,t,a in g.fx.spell_targets(g,seat,n)]
                if options:legal[n]=dict(kind='spell',options=options)
            elif self.stage!='reaction':
                legal[n]=dict(kind='deploy',options=[dict(lane=l,pos=p) for l in LANES for p in ('F','B')],split=n==v07.HOG)
        return legal

    def land(self,i,p):
        if i in self.land_queue:
            raise Rejected('Το Land αυτού του γύρου έχει δηλωθεί.')
        add,remove=p.get('add'),p.get('remove')
        lands=self.game.lands[i]
        if sum(lands.values())<5:
            if add not in LANDS or remove is not None:
                raise Rejected('Διάλεξε 1 Land.')
        elif not ((add is None and remove is None) or (add in LANDS and remove in LANDS and add!=remove and lands[remove]>0)):
            raise Rejected('Κράτησε τα 5 Lands ή αντικατάστησε ένα.')
        self.land_queue[i]=(add,remove)
        if len(self.land_queue)==2:
            self.transaction(i,dict(kind='new_round'),[])

    def transaction(self,seat,p,answers):
        g=deepcopy(self.game)
        g.answers=answers
        g.prompt_index=0
        stage,priority,passes=self.stage,self.priority,self.passes
        try:
            kind=p['kind']
            if kind=='new_round':
                g.start_with_lands(self.land_queue)
                stage,priority,passes='attack',g.active,0
            elif kind=='order':
                g.combat_order=tuple(p['order'])
                g.note('combat_order',seat=seat,lanes=list(g.combat_order))
            elif kind=='play':
                n=p['card'];l=p.get('lane','L');pos=p.get('pos','F');choice=None
                if CARDS[n]['kind']=='spell':
                    choice=g.fx.spell_targets(g,seat,n)[p['option']]
                elif p.get('split') is not None:
                    choice=('split',p['split'])
                g.phase=stage
                g.play(seat,n,l,pos,choice)
                if stage=='reaction':priority,passes=1-seat,0
            elif kind=='pass':
                if stage=='attack':stage,priority='defend',1-g.active
                elif stage=='defend':stage,priority,passes='reaction',g.active,0
                elif passes==0:priority,passes=1-seat,1
                else:
                    g.attacks();g.contacts();g.finish()
                    stage,priority,passes='resources',None,0
            if g.win is not None:
                stage,priority='finished',None
            g.phase=stage
            g.valid()
        except NeedChoice as need:
            self.pending=dict(owner=seat,action=p,answers=answers,request=need.public)
            return
        self.pending=None
        self.game=g
        self.stage,self.priority,self.passes=stage,priority,passes
        if p['kind']=='new_round' or stage=='resources':
            self.land_queue={}

    def do(self,seat,p):
        kind=p.get('kind')
        version=p.get('rev')
        # Both players can independently submit Lands (or first ready) concurrently.
        simultaneous=(kind=='land' and self.game and self.stage=='resources' and
                      p.get('round')==self.game.turn+1 and seat not in self.land_queue) or (
                      kind=='ready' and self.stage=='lobby' and self.decks[seat] is None)
        if version!=self.rev and not (simultaneous and is_int(version) and 0<=version<self.rev):
            raise Rejected('Το τραπέζι ενημερώθηκε. Δες την τρέχουσα φάση πριν ξαναπαίξεις.',409)
        if kind=='concede' and self.game and self.stage!='finished':
            self.conceded=seat;self.stage='finished';self.priority=None;self.pending=None
        elif self.pending:
            pending=self.pending
            v=p.get('option')
            if kind!='choose' or pending['request']['seat']!=seat or not is_int(v) or not 0<=v<len(pending['request']['options']):
                raise Rejected('Εκκρεμεί επιλογή στόχου.')
            self.transaction(pending['owner'],pending['action'],pending['answers']+[v])
        elif kind=='ready' and self.stage=='lobby':
            self.ready(seat,p)
        elif kind=='edit' and self.stage=='lobby':
            self.decks[seat]=None
        elif kind=='rematch' and self.stage=='finished':
            self.rematch.add(seat)
            if len(self.rematch)==2:
                self.stage='lobby';self.game=None;self.decks=[None,None];self.rematch=set();self.conceded=None
        elif kind=='land' and self.stage=='resources':
            self.land(seat,p)
        elif kind=='order' and self.stage=='attack' and seat==self.priority:
            order=p.get('order')
            if not isinstance(order,str) or len(order)!=3 or set(order)!=set(LANES):
                raise Rejected('Η σειρά πρέπει να περιέχει και τα τρία lanes.')
            self.transaction(seat,p,[])
        elif kind in ('play','pass') and self.stage in ('attack','defend','reaction') and seat==self.priority:
            if kind=='play':self.validate_play(seat,p)
            self.transaction(seat,p,[])
        else:
            raise Rejected('Δεν είναι δική σου κίνηση σε αυτή τη φάση.',409)
        self.rev+=1

    def validate_play(self,seat,p):
        n=p.get('card')
        entry=self.legal(seat).get(n) if isinstance(n,str) else None
        if not entry:
            raise Rejected('Η κάρτα δεν μπορεί να παιχτεί τώρα.')
        if entry['kind']=='spell':
            idx=p.get('option')
            if not is_int(idx) or not 0<=idx<len(entry['options']):
                raise Rejected('Διάλεξε νόμιμο στόχο.')
        else:
            lane,pos=p.get('lane'),p.get('pos')
            if lane not in LANES or pos not in ('F','B'):
                raise Rejected('Διάλεξε lane και θέση.')
            split=p.get('split')
            if split is not None and not (entry['split'] and pos=='F' and lane in ('L','R') and split in ('L','R') and split!=lane):
                raise Rejected('Το split γίνεται μόνο σε Left και Right Front.')

    def view(self,seat):
        g=self.game
        view=dict(room=self.code,rev=self.rev,seat=seat,stage=self.stage,names=self.names[:],
                  connected=[bool(k) for k in self.keys],ready=[bool(k) for k in self.decks],
                  yourDeck=list(self.decks[seat][1]) if self.decks[seat] else None,
                  yourKing=self.decks[seat][0] if self.decks[seat] else None,
                  priority=self.priority,rematch=sorted(self.rematch))
        if g is None:return view
        current=g.turn+(self.stage=='resources')
        winner=1-self.conceded if self.conceded is not None else g.win
        choosing=self.pending['request'] if self.pending else None
        if choosing and choosing['seat']!=seat:
            choosing={'seat':choosing['seat']}
        players=[dict(king=g.names[i],force=g.force[i],lands=dict(g.lands[i]),towers=g.towers[i].copy(),
                      handCount=len(g.hand[i]),drawCount=len(g.draw[i]),discardCount=len(g.bin[i])) for i in (0,1)]
        status_keys=('hidden','shield','wound','poison','burn','frozen','root','stun','no_move','no_core')
        units=[dict(id=u.uid,name=u.name,seat=u.seat,lane=u.lane,pos=u.pos,hp=u.hp,maxHp=u.maxhp,
                    attack=max(0,u.atk+u.temp.get('atk',0)+u.status.get('atk',0)),core=u.core,kind=u.kind,
                    flags=[k for k in status_keys if g.has(u,k)]) for u in g.units if u.hp>0]
        events=[x.copy() for x in g.log if x['event'] in PUBLIC_EVENTS][-120:]
        view.update(round=current,active=(g.first+current-1)%2,players=players,units=units,
                    hand=g.hand[seat][:],landReady=[i in self.land_queue for i in (0,1)],
                    plays=self.legal(seat),winner=winner,conceded=self.conceded,choosing=choosing,
                    log=events,warningCount=len(g.flags),combatOrder=''.join(g.combat_order))
        return view


class Rooms:
    def __init__(self):
        self.guard=RLock()
        self.data={}

    def create(self,name):
        with self.guard:
            if len(self.data)>=128:
                raise Rejected('Ο τοπικός server έχει ήδη πολλά τραπέζια.',503)
            while True:
                code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(7))
                if code not in self.data:break
            room=Room(code,name)
            self.data[code]=room
            return room

    def get(self,code):
        if not re.fullmatch('[A-Z2-9]{7}',code):
            raise Rejected('Έλεγξε τον κωδικό του τραπεζιού.',404)
        with self.guard:
            room=self.data.get(code)
        if room is None:
            raise Rejected('Το τραπέζι δεν βρέθηκε.',404)
        return room
