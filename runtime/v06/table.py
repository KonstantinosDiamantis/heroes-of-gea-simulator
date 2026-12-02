"""Tabletop ledger for printed v04 cards. The only economy override is +2 on R2+."""
from __future__ import annotations
import re
import sys
import random
from pathlib import Path
from collections import Counter, defaultdict
from dataclasses import dataclass,field

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from audit_v03 import records

BOOK=HERE.parent/"v04/Cards V4.md"
CAT={c["name"]:c for c in records(BOOK)}
LANES="LCR"
LANDS=("Order","Magic","Tech")
STATS={}
for n,c in CAT.items():
    if "Stats" in c:
        STATS[n]=tuple(int(x) if x!="-" else 0 for x in re.fullmatch(r"Attack (\d+|-) / Health (\d+|-) / Core Damage (\d+)",c["Stats"]).groups())

@dataclass(eq=False)
class Unit:
    uid:int; name:str; seat:int; lane:str; pos:str; hp:int; maxhp:int; atk:int; core:int
    kind:str; roles:set; lands:set; faction:str; ranged:bool; flying:bool
    status:dict=field(default_factory=dict); temp:dict=field(default_factory=dict)

class Table:
    def __init__(self,lineups,towers,seed,first,trace=False):
        from faction import fx
        from champ_a import effects as a
        from champ_b import effects as b
        from roster.rosters import tower_bonus,tower_uncertainty
        self.fx=fx; self.handlers=(a.on,b.on);self.global_hooks=tuple(x.table_event for x in (a,b) if hasattr(x,"table_event"))
        self.tower_bonus=tower_bonus;self.tower_uncertainty=tower_uncertainty
        self.seed=seed; self.first=first; self.turn=0; self.active=first; self.win=None
        self.phase="setup"; self.log=[] if trace else None; self.names=tuple(towers)
        self.towers=[{"L":8,"K":15,"R":8} for _ in range(2)]
        self.lands=[Counter({CAT[n]["Starting Land"].split()[0]:1}) for n in towers]; self.force=[8,8]
        self.lists=[tuple(d) for d in lineups]; self.hand=[[],[]]; self.draw=[[],[]]; self.bin=[[],[]]
        self.rng=[random.Random(seed*37+911*i) for i in range(2)]
        self.units=[]; self.deaths=[]; self.seq=0; self.depth=0; self.fallen=[]; self.dropped=[]
        self.triggers=Counter(); self.flags=Counter(); self.plays=Counter(); self.casts=[]; self.core_log=[]
        self.examples={};self.first_play={}
        self.round_plays=[];self.round_count=0;self.first_side=None; self.history_deaths=[]
        self.phase_events=Counter()
        for i,deck in enumerate(lineups):
            assert len(deck)==10==len(set(deck)) and all(CAT[n]["kind"]!="tower" for n in deck)
            self.draw[i]=list(deck);self.rng[i].shuffle(self.draw[i])
            self.hand[i]=[self.draw[i].pop() for _ in range(5)]
        self.note("setup",names=self.names,first=first,seed=seed,hands=[x[:] for x in self.hand])
        self.valid()

    def card(self,n):return CAT.get(n,{})
    def board(self,i,lane=None):
        return [u for u in self.units if u.seat==i and u.hp>0 and (lane is None or u.lane==lane)]
    def note(self,ev,**k):
        if self.log is not None:self.log.append(dict(round=self.turn,phase=self.phase,event=ev,**k))
    def mark(self,i,name,field,detail):
        self.triggers[i,name,field]+=1
        self.examples.setdefault((i,name,field),(self.turn,self.phase,str(detail)))
        self.note("trigger",seat=i,card=name,field=field,detail=str(detail))
    def flag(self,i,name,detail):
        self.flags[i,name,str(detail)]+=1
        if self.flags[i,name,str(detail)]==1:self.note("ruling",seat=i,card=name,detail=str(detail))
    def gate(self,i,name,field="Ability"):
        t=self.card(name).get(field,"")
        for qty,land in re.findall(r"(\d+) (Order|Magic|Tech)",t.split(")*:",1)[0]):
            if self.lands[i][land]<int(qty):return False
        return True
    def valid(self):
        for i in (0,1):
            in_play=[u.name for u in self.units if u.seat==i and u.kind!="token" and not u.status.get("_generated")]
            assert Counter(self.lists[i])==Counter(self.hand[i]+self.draw[i]+self.bin[i]+in_play),(self.turn,self.phase,i,in_play,self.bin[i])
            assert 0<=self.force[i]<=10 and 1<=sum(self.lands[i].values())<=5
            assert len(self.hand[i])<=5 and all(v>=0 for v in self.towers[i].values())
        assert len({u.uid for u in self.units})==len(self.units)
        assert all(u.hp>0 and u.lane in LANES and u.pos in ("F","B") for u in self.units)
    def dispatch(self,event,**k):
        # Snapshot: new summons do not trigger the event which created them.
        self.depth+=1
        if self.depth>36:raise RuntimeError(f"unbounded trigger chain {event} {self.turn}")
        try:
            subjects=self.board(self.active)+self.board(1-self.active)
            if event=="death" and k["unit"] not in subjects:subjects.append(k["unit"])
            if event=="after_hit":
                for actor in (k.get("src"),k.get("dst")):
                    if actor is not None and actor not in subjects and actor in self.units:subjects.append(actor)
            for u in subjects:
                if u not in self.units and not (event=="death" and u is k["unit"]):continue
                if u.kind=="structure":
                    if k.get("basic") is not False:self.fx.apply_struct(self,u,event,**k)
                elif u.kind=="unit":
                    handler=self.handlers[0 if u.faction in ("Aegeon","Althyr","Culzaoun","Doryn","Drakonia","Elvenon","Evgar","Frostulf") else 1]
                    handler(u,event,self,**k)
                elif u.kind=="token":
                    for handler in self.handlers:handler(u,event,self,**k)
            for hook in self.global_hooks:hook(self,event,**k)
            if k.get("basic") is not False:self.fx.combat_event(self,event,**k)
        finally:self.depth-=1
    def move(self,u,lane,pos):
        if u not in self.units or (u.lane==lane and u.pos==pos):return False
        if u.temp.get("no_move") or u.temp.get("frozen") or u.temp.get("root") or u.status.get("root"):return False
        self.note("move",uid=u.uid,old=u.lane+u.pos,new=lane+pos);u.lane=lane;u.pos=pos;return True
    def token(self,i,lane,pos,name,atk,hp,core=0):
        self.seq+=1
        u=Unit(self.seq,name,i,lane,pos,hp,hp,atk,core,"token",set(),set(),"",False,False)
        self.units.append(u);self.note("summon",seat=i,uid=u.uid,card=name,lane=lane,pos=pos,atk=atk,hp=hp,core=core)
        return u
    def resurrect(self,u,hp=None):
        i=u.seat
        if u.kind=="token" or u in self.units or u.name not in self.bin[i]:return None
        self.bin[i].remove(u.name);self.seq+=1;u.uid=self.seq;u.temp={};u.status={"_entered":self.turn}
        u.hp=max(1,min(u.maxhp,u.maxhp if hp is None else int(hp)));self.units.append(u)
        self.note("return",uid=u.uid,seat=i,card=u.name,hp=u.hp);return u
    def heal(self,u,n):
        if u not in self.units or u.hp<=0 or u.temp.get("no_heal") or u.status.get("unhealable"):return 0
        h=u.hp;cap=min(u.maxhp,u.temp.get("heal_cap",u.maxhp))
        u.hp=min(cap,u.hp+max(0,n)) if u.hp<cap else u.hp
        self.note("heal",uid=u.uid,amount=u.hp-h);return u.hp-h
    def buffhp(self,u,n):
        if u not in self.units or u.hp<=0:return
        u.hp+=n;u.temp["_buffer"]=u.temp.get("_buffer",0)+n
        self.note("temporary_hp",uid=u.uid,n=n)
    def _damage(self,src,dst,n,why):
        n=max(0,n)
        if n and dst.kind=="structure" and dst.status.get("_entered")==self.turn and not dst.temp.get("_protection"):
            n-=1;dst.temp["_protection"]=1
        if dst.temp.get("shield") and n:
            dst.temp["shield"]=max(0,dst.temp["shield"]-1);n=0
        if dst.status.get("shield") and n:
            dst.status["shield"]=max(0,dst.status["shield"]-1);n=0
        dst.temp["_buffer"]=max(0,dst.temp.get("_buffer",0)-n)
        old=dst.hp;dst.hp=max(0,old-n)
        self.note("hit",src=getattr(src,"uid",None),dst=dst.uid,amount=n,hp=dst.hp,why=why)
        return min(old,n)
    def hit(self,src,dst,n,why):
        if dst not in self.units or dst.hp<=0:return 0
        p={"n":n,"dst":dst,"basic":False,"why":why}
        self.dispatch("before_hit",src=src,dst=dst,packet=p,basic=False,why=why)
        dst=p.get("dst",dst)
        if dst not in self.units or dst.hp<=0:return 0
        dealt=self._damage(src,dst,p["n"],why)
        if self.win is None:
            self.dispatch("after_hit",src=src,dst=dst,packet=p,basic=False,dealt=dealt,why=why)
        if dst.hp<=0:self.kill(dst,src,why)
        return dealt
    def kill(self,u,src=None,why="effect"):
        if u not in self.units:return
        u.hp=0;self.units.remove(u);self.deaths.append(u);self.history_deaths.append(u)
        u.status["_killer"]=getattr(src,"uid",None)
        if u.kind!="token" and not u.status.get("_generated"):self.bin[u.seat].append(u.name)
        self.note("death",uid=u.uid,card=u.name,seat=u.seat,why=why)
        self.fallen.append((u,src))
    def flush_deaths(self):
        count=0
        while self.fallen:
            u,src=self.fallen.pop(0);count+=1
            if count>80:raise RuntimeError("death trigger loop")
            self.dispatch("death",unit=u,src=src)
    def deploy(self,i,n,lane,pos):
        c=CAT[n];a,h,core=STATS[n]
        da,dh=self.tower_bonus(self.names[i],c)
        reason=self.tower_uncertainty(self.names[i],c)
        if reason:self.flag(i,self.names[i],str(reason))
        if da or dh:self.mark(i,self.names[i],"Faction Ability",f"{n}: +{da} ATK, +{dh} HP")
        self.seq+=1
        u=Unit(self.seq,n,i,lane,pos,h+dh,h+dh,a+da,core,c["kind"],set(c["Role"].split(" / ")),set(c["Land"].split(" / ")),c["Φατρία"],"Ranged" in c["Type"],"Flying" in c["Type"])
        u.status["_entered"]=self.turn;self.units.append(u);self.note("placement",uid=u.uid,card=n,seat=i,lane=lane,pos=pos)
        self.dispatch("enter",unit=u);return u
    def draw_one(self,i):
        if not self.draw[i] and self.bin[i]:
            self.draw[i],self.bin[i]=self.bin[i],[];self.rng[i].shuffle(self.draw[i]);self.note("recycle",seat=i,n=len(self.draw[i]))
        if self.draw[i]:
            n=self.draw[i].pop();self.hand[i].append(n);self.note("draw",seat=i,card=n)
    def affordable(self,i,n):return int(CAT[n]["Force"])<=self.force[i] and any(self.lands[i][l] for l in CAT[n]["Land"].split(" / "))
    def play(self,i,n,lane="L",pos="F",choice=None):
        assert n in self.hand[i] and self.affordable(i,n)
        assert (self.phase=="attack" and self.active==i) or (self.phase=="defend" and self.active!=i) or self.phase=="reaction"
        spell=CAT[n]["kind"]=="spell"
        if spell:
            assert self.gate(i,n) and choice in self.fx.spell_targets(self,i,n)
            assert self.phase=="attack" or "spell/interrupt" in CAT[n]["Interaction"]
        else: assert self.phase!="reaction" and lane in LANES and pos in ("F","B")
        self.hand[i].remove(n);self.force[i]-=int(CAT[n]["Force"]);self.plays[i,n]+=1;self.round_count+=1
        self.first_play.setdefault((i,n),self.turn)
        self.note("play",seat=i,card=n,force=self.force[i],lane=choice[0] if spell else lane,pos=None if spell else pos,
                  targets=[getattr(x,"uid",None) for x in choice[1:]] if spell else [])
        if spell:
            self.casts.append((i,n,choice[0]));self.fx.cast(self,i,n,choice);self.dispatch("spell",seat=i,name=n,choice=choice)
            self.bin[i].append(n)
        else:self.deploy(i,n,lane,pos)
        self.draw_one(i)
    def start(self,land_choices=None):
        assert self.win is None and not self.fallen
        self.turn+=1;self.active=(self.first+self.turn-1)%2;self.phase="resources"
        self.round_count=0;self.deaths=[];self.casts=[]
        for i in (0,1):
            if self.turn>1:
                self.force[i]=min(10,self.force[i]+2)
                # Only own hand is observed. Add missing colours before duplicating a cost.
                def score(l):
                    opened=sum(1 for n in self.hand[i] if l in CAT[n]["Land"].split(" / ") and not any(self.lands[i][t] for t in CAT[n]["Land"].split(" / ")))
                    effects=sum(1 for n in self.hand[i] for f in ("Ability","Synergy") if l in CAT[n][f].split(")*:")[0] and not self.gate(i,n,f))
                    return 8*opened+2*effects+3*(not self.lands[i][l])-.25*self.lands[i][l]
                add=(land_choices or {}).get(i,max(LANDS,key=score));old=None
                assert add in LANDS
                if sum(self.lands[i].values())==5:
                    old=max(self.lands[i],key=lambda l:(self.lands[i][l],-score(l)))
                    if self.lands[i][old]<=1 or (self.lands[i][add]>=self.lands[i][old]):old=add
                    if self.lands[i][old]:self.lands[i][old]-=1
                self.lands[i][add]+=1
                self.note("land",seat=i,add=add,remove=old)
            for u in self.board(i):
                u.temp.clear()
                if i==self.active and u.kind not in ("structure",) and not any(u.status.get(k) for k in ("wound","poison","burn","marked","scar","frozen")):
                    u.hp=u.maxhp
        self.note("start",active=self.active,force=self.force[:],lands=[dict(x) for x in self.lands])
        self.dispatch("round")

    @staticmethod
    def has(u,k):return u.temp.get(k) or u.status.get(k)
    def can_target(self,u,v):
        if v.hp<=0 or u.seat==v.seat or self.has(v,"hidden") or v.temp.get("_wall_reserved"):return False
        if v.flying and not (u.ranged or u.flying or self.has(u,"anti_air")):return False
        if self.has(v,"ignore_front") and u.pos=="F" and not self.has(u,"speed_counter"):return False
        return True
    def reach(self,u,v):
        if u.pos=="B" and not u.ranged and any(v.pos=="F" for v in self.board(u.seat,u.lane)) and not self.has(u,"reach"):return False
        return self.can_target(u,v)
    def target(self,u):
        foes=[v for v in self.board(1-u.seat,u.lane) if self.reach(u,v)]
        return min(foes,key=lambda v:(v.pos!="F",v.uid),default=None)
    def attacks(self):
        self.phase="combat";self.dispatch("start")
        for lane in LANES:
            for rank in ("F","B"):
                for quick in (True,False):
                    pending=[]
                    for i in (self.active,1-self.active):
                        for u in self.board(i,lane):
                            if u.pos!=rank or bool(self.has(u,"first_strike"))!=quick:continue
                            if self.has(u,"no_basic") or self.has(u,"spent_attack") or self.has(u,"stun"):continue
                            if u.name=="Veil Obelisk" and u.status.get("fx_claim"):continue
                            if u.atk<=0:continue
                            v=self.fx.attack_target(self,u,self.target(u))
                            if v and v.temp.get("_wall_reserved"):v=self.target(u)
                            if v is None:continue
                            ch={"dst":v}
                            self.dispatch("targeted",src=u,dst=v,choice=ch)
                            v=ch["dst"]
                            if not v or v.hp<=0 or u.hp<=0:continue
                            if self.has(u,"spent_attack") or self.has(u,"stun"):continue
                            n=max(0,u.atk+u.temp.get("atk",0)+u.status.get("atk",0))
                            if self.has(u,"frozen"):n=min(n,u.atk)
                            packet={"n":n,"basic":True,"dst":v}
                            self.dispatch("before_hit",src=u,dst=v,packet=packet,basic=True)
                            v=packet.get("dst",v)
                            if not v or v.hp<=0 or u.hp<=0:continue
                            pending.append((u,v,packet))
                            if v.status.get("fx_wall") and u.pos=="F":v.temp["_wall_reserved"]=True
                            u.temp["spent_attack"]=True;u.temp["attacked"]=True
                            u.temp.pop("hidden",None);u.status.pop("hidden",None)
                    done=[]
                    for u,v,packet in pending:
                        if v not in self.units:continue
                        n=self._damage(u,v,packet["n"],"basic")
                        done.append((u,v,packet,n))
                    for u,v,packet,n in done:
                        self.dispatch("after_hit",src=u,dst=v,packet=packet,dealt=n,basic=True)
                        if v.temp.get("_wall_reserved") and v in self.units and v.hp>0:
                            self.units.remove(v);self.note("retire_wall",uid=v.uid)
                    for u,v,*_ in done:
                        if v in self.units and v.hp<=0:self.kill(v,u,"basic")
                    for u in self.units[:]:
                        if u.hp<=0:self.kill(u,None,"trigger")
    def blocked(self,u,lane):
        for v in self.board(1-u.seat,lane):
            if self.has(u,"ignore_front") and v.pos=="F" and not self.has(v,"speed_counter"):continue
            if self.has(u,"ignore_back") and v.pos=="B":continue
            if (self.has(u,"bypass_ground") or u.flying) and not(v.ranged or v.flying or self.has(v,"anti_air")):continue
            if self.has(v,"hidden"):continue
            return True
        return False
    def contacts(self):
        self.phase="tower";i=self.active;j=1-i;fired=set()
        for lane in LANES:
            for u in self.board(i,lane):
                if u not in self.units or u.pos!="F" or u.kind=="structure" or self.has(u,"no_core") or self.has(u,"frozen") or self.blocked(u,lane):continue
                if u.kind=="token" and u.core==0:continue
                if lane=="C":
                    if not any(self.towers[j][s]==0 and not self.blocked(u,s) for s in "LR"):continue
                    dest="K"
                else:dest=lane if self.towers[j][lane]>0 else "K"
                packet={"n":max(0,u.core+u.temp.get("core",0)+u.status.get("core",0))}
                self.dispatch("core",unit=u,dest=dest,packet=packet)
                self.fx.combat_event(self,"before_core",src=u,packet=packet)
                if u not in self.units or u.hp<=0 or self.has(u,"no_core"):continue
                if self.has(u,"root") and "Pressure" in u.roles: packet["n"]=min(u.core,packet["n"])
                if self.has(u,"frozen"):continue
                n=max(0,packet["n"]);old=self.towers[j][dest]
                self.towers[j][dest]=max(0,old-n)
                shot=dest not in fired
                if shot:fired.add(dest)
                self.core_log.append((self.turn,i,u.name,dest,n));self.note("core",seat=i,card=u.name,uid=u.uid,dst=dest,n=n,old=old,hp=self.towers[j][dest],shot=shot)
                if self.towers[j]["K"]==0:self.win=i
                if shot:self.hit(None,u,1,"tower shot")
                if u in self.units and not self.has(u,"stay_after_core"):
                    self.units.remove(u)
                    if u.kind!="token" and not u.status.get("_generated"):self.bin[i].append(u.name)
                    self.note("live_exit",uid=u.uid,card=u.name)
                if not self.towers[j][dest] and dest!="K" and self.first_side is None:self.first_side=self.turn
                if self.win is not None:return
    def finish(self):
        if self.win is None:
            self.phase="death";self.flush_deaths()
            self.phase="end";self.dispatch("end");self.flush_deaths()
            for u in self.units[:]:
                if not u.hp: self.kill(u,None,"cleanup");continue
                if u.temp.get("_buffer",0):
                    u.hp=max(0,u.hp-u.temp["_buffer"]);u.temp["_buffer"]=0
                    if u.hp<=0:self.kill(u,None,"temporary health expired")
            self.flush_deaths()
            for i in (0,1):
                for lane in LANES:
                    own=self.board(i,lane)
                    if any(u.pos=="F" for u in own):continue
                    for u in own:
                        if u.kind!="structure" and self.target(u) is None:self.move(u,lane,"F")
        self.round_plays.append(self.round_count)
        self.note("end",force=self.force[:],towers=[p.copy() for p in self.towers],winner=self.win)
        self.valid()
